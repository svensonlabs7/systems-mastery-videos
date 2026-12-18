# Agreeing on one truth

Many copies, many requests, one right answer.

## First checks
- Ask: can two actors (threads, processes, jobs, a person and a bot) touch the same row, file, ref or counter in the same window?
- Look for read-then-write without a lock, version check or atomic operation, and for writes done in an order a reader can observe half-way.
- Look for shared global scratch: `FETCH_HEAD`, a temp file name, a lock file, a cache directory.
- If it fails only in CI or only under load, assume timing until proven otherwise; add a spy or a sleep to widen the window and reproduce.
- Compare clocks if logic compares timestamps across machines (`date -u` on each).

## Topics

### 33. Leader Election
Video: [033-leader-election.mp4](../../../033-leader-election/033-leader-election.mp4) · Card: [033-leader-election.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/033-leader-election.md)

**How it fails (symptom → cause)**
- **Endless split votes:** identical election timeouts → every node becomes a candidate together, and no term ever gets a majority (proof A).
- **Two leaders:** a paused or partitioned leader resumes and acts on an expired lease → duplicate work or conflicting writes, unless fencing tokens reject it.
- **Leader flapping:** timeouts shorter than ordinary pauses (GC, load) → constant re-elections, each one a brief outage.
- **No leader for too long:** a timeout set too long after a crash → work stalls while everyone waits.
- **Leadership without exclusivity on the resource:** the leader "owns" the work, but the store accepts writes from anyone → an old leader's writes still land.
- **Hand-rolled election:** subtle races in "check, then claim" logic, the same bug as 039-race-conditions.md.

**What to look for in the code**
- Is there exactly one actor for work that must not run twice? Look for: nothing guarantees a single instance (election, lease, OS lock, single-replica deployment), and two copies would conflict.
- Can a stale leader still act? Look for: the leader does not recheck leadership right before side effects, and the resource does not reject old terms or tokens.
- Are election timeouts randomized and longer than normal pauses? Look for: timeouts are identical across nodes, or shorter than routine GC and network pauses.
- Is the work safe if leadership briefly doubles or lapses? Look for: a duplicate run, or a gap of one timeout, corrupts state instead of being absorbed by idempotency.
- Is a proven implementation used? Look for: it is hand-rolled instead of using the platform's lease, an OS lock, or a coordination service.

### 34. CAP Theorem
Video: [034-cap-theorem.mp4](../../../034-cap-theorem/034-cap-theorem.mp4) · Card: [034-cap-theorem.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/034-cap-theorem.md)

**How it fails (symptom → cause)**
- **AP by accident for an operation that needed C:** both sides accept writes, and on heal last-write-wins silently drops one side's writes (proof A). Orders, balances or merges are lost with no error.
- **CP by accident for an operation that could be A:** a read-only dashboard or a health page fails whenever a dependency is unreachable, hiding the very information needed during the incident.
- **No partition mode:** the system neither refuses nor marks answers as degraded, so callers cannot tell a fresh answer from a stale one.
- **No recovery plan:** after the heal, divergent replicas are reconciled by whoever writes last, or by hand.
- **"Retry forever" as a design:** an operation that waits indefinitely has chosen C, without anyone saying so.
- **CAP used to justify skipping consistency when no partition exists:** the trade-off only binds during partitions; otherwise latency is the real trade (PACELC).

**What to look for in the code**
- Is each operation's partition behaviour chosen? Look for: it is unstated, and not evident from the code, whether the operation refuses or answers from local or stale state when the remote is unreachable.
- Do operations that need consistency refuse rather than guess? Look for: on a timeout or unreachable remote it proceeds on cached, default or partial data.
- Do read-only views stay available and say so? Look for: one unreachable source fails the whole view, or stale or missing parts are shown as if fresh.
- Is reconciliation after a partition defined? Look for: concurrent writes are merged by implicit last-write-wins on data where losing a write matters.
- Is a consensus store justified? Look for: a single writer, or a per-operation refuse-or-degrade choice, meets the need.

### 35. Eventual Consistency
Video: [035-eventual-consistency.mp4](../../../035-eventual-consistency/035-eventual-consistency.mp4) · Card: [035-eventual-consistency.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/035-eventual-consistency.md)

**How it fails (symptom → cause)**
- **Read misses a just-completed write:** with W + R ≤ N, a read 10 ms after a write sees it only about a third of the time (proof A) → the user's change "disappears".
- **Converged but wrong:** concurrent increments or edits are merged by last-write-wins → the replicas agree, and half the updates are gone (proof B).
- **Unbounded staleness:** an entry cached "forever" because its value "cannot change", and then it does → the stale value never heals (proof C).
- **Invariant enforced on stale data:** "is the username free?" or "is the balance enough?" answered from a lagging replica → duplicates or overdrafts.
- **No convergence:** replicas without anti-entropy or repair diverge permanently after a missed message.
- **Clock-based ordering:** last-write-wins by wall clock across machines → skew decides which write survives (096-clock-skew.md).

**What to look for in the code**
- Is the staleness bound stated for each eventually consistent read? Look for: there is no TTL, version check or documented window, and the reader cannot tolerate unbounded staleness.
- Is "never expires" true? Look for: the source can still change it (a reopenable state, an editable record, a mutable tag).
- Do concurrent writes merge without losing data? Look for: they are merged by last-write-wins (or wall-clock order) on data where every write counts (counters, sets, logs, money).
- Are invariants checked against strongly consistent state? Look for: the check reads an eventually consistent source.
- Is eventual consistency acceptable here at all? Look for: the read feeds a decision or display that users rely on being current, with no fallback.

### 36. Optimistic Locking
Video: [036-optimistic-locking.mp4](../../../036-optimistic-locking/036-optimistic-locking.mp4) · Card: [036-optimistic-locking.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/036-optimistic-locking.md)

**How it fails (symptom → cause)**
- **No version check:** two editors read version 1 and both save → the second silently erases the first (lost update).
- **A check without atomicity:** read the version, compare in code, then write in a separate step → a concurrent write slips between them (see 039-race-conditions.md).
- **Force by default:** `git push --force`, or "last write wins", is used to get past a rejection → the other actor's work is erased.
- **Refusal without a path forward:** the 412 or rejected push is shown as a generic failure, so users retry blindly or give up.
- **High contention:** many actors fight over one hot record → most writes are refused and retries thrash, so a queue or lock is needed instead.

**What to look for in the code**
- Does an update to a shared record check the version it read? Look for: it writes unconditionally (no version, ETag or expected-value check).
- Is the check and the write one atomic operation? Look for: the comparison happens in application code before a separate write, instead of in the write itself (`WHERE version = ?`, `If-Match`, compare-and-swap).
- Are force pushes and overwrite modes kept out of automation? Look for: it uses `--force` (or an overwrite flag) where `--force-with-lease` with an expected value, or a plain push, would do.
- Does a refused write lead somewhere sensible? Look for: the conflict is swallowed, retried blindly without re-reading, or reported without saying it was a conflict.

### 37. Pessimistic Locking
Video: [037-pessimistic-locking.mp4](../../../037-pessimistic-locking/037-pessimistic-locking.mp4) · Card: [037-pessimistic-locking.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/037-pessimistic-locking.md)

**How it fails (symptom → cause)**
- **Lock held across slow work:** a request holds a row or file lock during a network call → every other request waits, and latency becomes the slowest holder's duration.
- **No wait timeout:** a stuck holder means everyone else hangs forever, which is indistinguishable from an outage.
- **Lock taken too broadly:** a table lock where a row lock would do, or one global mutex for unrelated data → concurrency collapses.
- **Stale lock after a crash:** a lock file or held row outlives its owner → nobody can proceed until someone clears it by hand.
- **Lock scope narrower than the sharing:** an in-process mutex protects data that a second process also writes → no protection at all.
- **Deadlock from multiple locks:** see 040-deadlocks.md.

**What to look for in the code**
- Is the lock held only for the critical section? Look for: network calls, subprocesses, sleeps or user interaction happen while it is held.
- Does the wait have a timeout or a skip option? Look for: the wait is unbounded with no `NOWAIT`, `lock_timeout`, `acquire(timeout=)` or `SKIP LOCKED`.
- Does the lock's scope match who shares the data? Look for: it uses an in-process lock (`threading.Lock`) for data shared across processes.
- Can the lock outlive its owner? Look for: a crashed owner leaves it held, with no expiry or stale-owner check.

### 38. Distributed Locks
Video: [038-distributed-locks.mp4](../../../038-distributed-locks/038-distributed-locks.mp4) · Card: [038-distributed-locks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/038-distributed-locks.md)

**How it fails (symptom → cause)**
- **Lease expires mid-work:** the holder pauses, its lease expires, another client takes the lock, and both write → the stale write overwrites the new one.
- **No fencing at the resource:** the lock service is correct, but the storage does not check tokens, so mutual exclusion is only advisory.
- **Releasing someone else's lock:** an unconditional `DEL` after your lease expired deletes the next holder's lock.
- **Replication lag in the lock store:** the lock is written to a primary that fails over before replicating, so two clients hold it.
- **Clock jumps:** TTLs measured on wall clocks shrink or grow when clocks are adjusted (see 096-clock-skew.md).
- **Using a correctness lock where an efficiency lock was enough:** a five-node Redlock cluster to prevent duplicate emails is complexity without benefit.

**What to look for in the code**
- Is a distributed lock needed at all? Look for: the coordinating actors run on one machine, or the shared store can enforce the rule itself (a conditional write, a unique constraint, a compare-and-swap). · tripwire
- For correctness locks, does the resource check a fencing token? Look for: writes to the protected resource do not carry and check an increasing token or version.
- Is release conditional on ownership? Look for: release deletes the key unconditionally instead of only when the stored token is still this holder's.
- Is work bounded by the lease? Look for: the work can outlast the lease with no renewal or fencing, and nothing stops a stale holder from writing.

### 39. Race Conditions
Video: [039-race-conditions.mp4](../../../039-race-conditions/039-race-conditions.mp4) · Card: [039-race-conditions.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/039-race-conditions.md)

**How it fails (symptom → cause)**
- **Lost update:** two threads read 5, both write 6 → one increment, a payment or a status change is lost.
- **Torn read:** a writer truncates and rewrites a file in place → a concurrent reader gets empty or partial content and crashes or acts on garbage.
- **TOCTOU:** "if the slot is free, take it", where another actor takes it in between → two owners, or a limit exceeded.
- **Shared scratch name:** two writers use the same temp file or ref name → they overwrite each other's intermediate state.
- **Shared global file in a tool:** `FETCH_HEAD`, a lock file or a cache in a repository or directory that another process also uses → you read the other process's result.

**What to look for in the code**
- Is every new piece of shared state either single-writer or protected? Look for: two actors can write it with no lock, atomic operation or ownership rule.
- Are file writes that others read atomic? Look for: it truncates and rewrites in place instead of writing a temp file and renaming it.
- Is check-then-act made atomic? Look for: another actor can change the condition between the check and the act.
- Does the code read its own result, not a shared slot? Look for: it reads that shared slot when it could name its own output (a dedicated ref, a unique temp path).

### 40. Deadlocks
Video: [040-deadlocks.mp4](../../../040-deadlocks/040-deadlocks.mp4) · Card: [040-deadlocks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/040-deadlocks.md)

**How it fails (symptom → cause)**
- **Opposite lock order:** thread A holds X and wants Y, thread B holds Y and wants X → both wait forever, and the service hangs with no error.
- **Re-entering a non-reentrant lock:** a function that holds a lock calls a helper that takes the same lock → it waits on itself.
- **Pool starvation:** a task in a pool of N waits on a task submitted to the same pool, and with N tasks doing this no slot is free (with N = 1, immediately).
- **Waiting on a pipe or child while holding the reader:** the parent waits for the child to exit, and the child waits for the parent to read.
- **Callbacks under a lock:** code under the lock calls user code or logging that, directly or not, needs the same lock.
- **No timeout:** the deadlock is indistinguishable from slowness until someone notices.

**What to look for in the code**
- Do multiple locks follow one documented order? Look for: the acquisition order is not the same everywhere, or not written down.
- Is the critical section free of re-entry and callbacks? Look for: it calls a function that can take the same non-reentrant lock, or calls user callbacks, network or subprocesses while holding it.
- Does any task wait on work in its own bounded pool? Look for: it then waits on the result while the pool's size can be exhausted (always true for one worker).
- Do waits that could deadlock have timeouts? Look for: the wait has no timeout and no proof that a cycle is impossible.

### 96. Clock Skew
Video: [096-clock-skew.mp4](../../../096-clock-skew/096-clock-skew.mp4) · Card: [096-clock-skew.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/096-clock-skew.md)

**How it fails (symptom → cause)**
- **Freshness window narrower than real skew:** a sender whose clock is 5 minutes off has every signed request rejected as stale, or every token treated as expired or not yet valid.
- **Deadline on the wall clock:** an NTP step or a wake from sleep jumps the clock → a timeout fires instantly, or never fires (proof B).
- **Negative or huge durations:** `end - start` on wall time across a step → bogus metrics or crashes (Cloudflare 2017).
- **Ordering by timestamps across machines:** a reply appears before its request in merged logs, or last-write-wins keeps the older write (proof C).
- **Leases trusted across machines:** a lock holder thinks its lease is valid while the lock service's clock says it expired → two holders (038-distributed-locks.md).
- **Local time in timestamps:** daylight-saving changes and zones scramble ordering (021-cron-jobs.md).

**What to look for in the code**
- Are durations, timeouts and deadlines measured on a monotonic clock? Look for: that code subtracts or compares `time.time()` (or another wall clock) instead of `time.monotonic()`. Untouched existing uses are tracked in the card, not blocked.
- Does a cross-machine freshness or expiry check allow for skew? Look for: the window has no allowance for skew, or the allowance is smaller than the hosts' realistic offset.
- Is cross-machine ordering logical, not physical? Look for: it relies on wall-clock timestamps where reordering would change correctness (last-write-wins, causal logs), with no logical clock or single sequencer.
- Are timestamps stored in UTC? Look for: it stores local time, or a format without a zone.
- Are synchronized clocks a stated dependency? Look for: nothing ensures NTP on those hosts, and nothing alerts on large offset.
