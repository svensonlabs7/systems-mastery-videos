# Inside a running app

Memory, threads, and what happens when an app wakes up.

## First checks
- Graph memory (RSS) over hours; steady growth that never drops is a leak, a sawtooth is normal GC.
- Look for module-level caches, lists or handlers that only grow, and unclosed files, sockets or subprocesses (`lsof -p <pid> | wc -l`).
- For serverless: check the first request after idle, and the platform's limits (duration, memory, payload, CPU time).

## Topics

### 41. Memory Leaks
Video: [041-memory-leaks.mp4](../../../041-memory-leaks/041-memory-leaks.mp4) · Card: [041-memory-leaks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/041-memory-leaks.md)

**How it fails (symptom → cause)**
- **Unbounded cache:** keyed by request, user, URL or run ID with no eviction → grows with traffic forever.
- **Append-only registries:** listeners, callbacks or subscriptions added per request and never removed.
- **Keeping per-request data in module globals:** history lists, "last N" kept without trimming.
- **Reference cycles holding big objects,** together with `__del__` or C extensions, so they are freed late or not at all.
- **Misreading RSS:** compressed or swapped pages make memory look like it "grows" on first touch and "shrinks" at idle, so a leak is judged on the plateau under repeated identical load, not on one number.

**What to look for in the code**
- Does every long-lived container have a bound? Look for: it can grow with traffic, runs or time and has no max size, TTL or removal.
- Is per-request or per-run data released when the work ends? Look for: nothing removes the entry when that request, run or connection finishes.
- Are registrations paired with removals? Look for: there is no matching unregister or cancel.
- Has a long-running path been checked for a plateau? Look for: there is no evidence (a `tracemalloc` diff, or RSS across repeated identical load) that memory levels off.

### 42. Garbage Collection
Video: [042-garbage-collection.mp4](../../../042-garbage-collection/042-garbage-collection.mp4) · Card: [042-garbage-collection.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/042-garbage-collection.md)

**How it fails (symptom → cause)**
- **Cycles on a hot path:** each request builds a parent ↔ child cycle holding a large buffer → memory is freed only when the collector runs, so peaks are much higher than the live data.
- **Collector disabled "for speed":** `gc.disable()` without a matching manual collection → every cycle leaks until the process dies.
- **Resources released by GC:** files, sockets or locks closed only in `__del__` or by being dropped inside a cycle → they stay open until a collection that may come much later.
- **Huge long-lived heap:** millions of tracked containers → each full collection is a stop-the-world pause that shows up in the latency tail.
- **Tuning blind:** thresholds changed or the collector frozen without measuring GC time → no gain, new leaks.

**What to look for in the code**
- Are resources released explicitly, not by GC? Look for: release depends on the object being collected (`__del__`, dropping the last reference) instead of `with`, `close()` or `try/finally`.
- Does a per-request or per-run structure avoid cycles that hold large data? Look for: the cycle holds large buffers and is created per request or run, with no `weakref` or explicit unlink.
- Is GC tuning backed by a measurement? Look for: there is no measurement of GC time or pause, or the collector is disabled without a guaranteed re-enable or manual collection.

### 43. Thread Safety
Video: [043-thread-safety.mp4](../../../043-thread-safety/043-thread-safety.mp4) · Card: [043-thread-safety.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/043-thread-safety.md)

**How it fails (symptom → cause)**
- **Read-modify-write without a lock:** counters, totals or lists lose updates under load, silently.
- **"The GIL protects me":** code is correct only by interpreter accident → it breaks on a version change, on a call added in the middle, or on free-threaded Python.
- **Check-then-act on a cache:** many threads miss together and all do the expensive work (a stampede). That is usually only waste, but a disaster if the work has side effects.
- **Blocking the event loop:** a sync call or lock wait inside `async def` stalls every request on that loop (see 057-liveness-readiness-probes.md).
- **Mutable module globals touched from handlers that run in a threadpool (`def`)** with no thought for concurrency.

**What to look for in the code**
- Is every mutable shared object either confined to one thread or locked? Look for: two threads can perform a compound update (read-modify-write, check-then-act) on it with no lock.
- Does correctness rely on the GIL? Look for: the argument for safety is "it is atomic in CPython" for anything beyond a single built-in operation.
- Do `async def` handlers avoid blocking calls? Look for: it does slow blocking I/O (network, subprocess, sleep, a long lock wait) on the event loop instead of awaiting it or using a plain `def` (threadpool).
- Is a cache stampede harmless? Look for: concurrent misses would repeat work with side effects, or work expensive enough to overload a dependency at the expected concurrency.

### 89. Cold Starts
Video: [089-cold-starts.mp4](../../../089-cold-starts/089-cold-starts.mp4) · Card: [089-cold-starts.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/089-cold-starts.md)

**How it fails (symptom → cause)**
- **Users pay for initialization:** the first request after scale-up or idle waits seconds for runtime start and imports → tail latency is dominated by cold starts on spiky or low-traffic services.
- **Heavy imports:** a large SDK imported in full adds seconds to every start, even when one small part is used.
- **Cold caches after a start:** the instance is up, but its caches and connection pools are empty, so the first requests are slow and hammer dependencies (002-caching.md).
- **Initialization that does work it should not:** network calls or migrations at import time make starts slow, and make them fail when a dependency is down (055-rollbacks.md: `_recover` at import).
- **Warm-instance costs ignored:** minimum instances or provisioned concurrency are billed around the clock for a latency gain nobody needed.
- **Timeouts shorter than the cold path:** a health check or client timeout tuned on warm instances kills or abandons cold ones.

**What to look for in the code**
- Is the cold path measured? Look for: there is no measurement of time-to-first-response from a cold start, and that path is user-facing.
- Does start-up avoid needless work? Look for: it does network calls, heavy computation, or loads large dependencies that most requests do not need, on a path where start-up latency matters.
- Do timeouts and probes allow for a cold start? Look for: they are shorter than the measured cold-start time, so new instances are killed or abandoned before they finish starting.
- Is warm capacity justified by measured cold-start impact? Look for: no measurement shows cold starts hurting a user-facing latency target.

### 90. Serverless Limits
Video: [090-serverless-limits.mp4](../../../090-serverless-limits/090-serverless-limits.mp4) · Card: [090-serverless-limits.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/090-serverless-limits.md)

**How it fails (symptom → cause)**
- **Killed at the timeout:** a job that sometimes outlasts the limit is ended mid-way, its in-memory progress lost, and a blind retry repeats the same fate (proof A).
- **Payload over the limit:** a response or event that grows past the payload cap starts failing in production on the largest inputs.
- **Hidden state between invocations:** code relies on `/tmp` or globals surviving, which works while the instance stays warm and breaks when it is recycled.
- **Concurrency limits and throttling:** a burst exceeds the account's concurrency, and invocations are throttled or queued.
- **Wrong runtime assumptions:** the workload needs a Docker daemon, a GPU, long-lived sockets or background threads that the platform does not provide.
- **Cost surprises:** a long or busy workload costs more per unit of work than a small always-on host.

**What to look for in the code**
- Does the longest realistic run fit the platform's timeout with margin? Look for: the observed or allowed maximum duration is near or above the platform's limit, and the work is not split into checkpointed steps.
- Is long work checkpointed and safe to re-invoke? Look for: progress lives only in memory, so a kill loses it, or re-invoking repeats completed side effects.
- Do payloads, memory and disk stay inside the limits at the largest input? Look for: the largest expected payload, memory or `/tmp` use is not checked against the platform's limits.
- Does the code rely only on state that survives invocations? Look for: correctness, not only speed, depends on that data persisting between invocations.
- Does the workload fit serverless at all? Look for: it needs a daemon (Docker), long-lived connections, runs longer than the limit, or holds state across requests. · tripwire
