# When calls fail

Find the other side, give up in time, try again safely.

## First checks
- Find the call that hung or failed and read its timeout, retry count and what it does on timeout (stop the work or only the wait).
- After a timeout: `ps -ef --forest` / `docker ps` for children and containers that outlived their parent.
- Count attempts per request in the logs; more than the configured retries means two layers retry.
- Check whether the retried call has side effects (create, send, charge, push) and an idempotency key.

## Topics

### 9. Service Discovery
Video: [009-service-discovery.mp4](../../../009-service-discovery/009-service-discovery.mp4) · Card: [009-service-discovery.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/009-service-discovery.md)

**How it fails (symptom → cause)**
- **Ghost instances (stale entries):** a dead instance is not deregistered, so callers keep selecting it and their calls fail until it ages out (proof). The fix is TTL leases with heartbeats, or active health checks that remove it.
- **TTL too long vs too short:** a long TTL means dead instances linger; a very short one means a brief heartbeat hiccup deregisters a healthy instance and causes churn (097-dns.md: the same TTL trade-off).
- **Registration race / thundering register:** many instances register at once, or an instance serves traffic before it is registered (or keeps serving after deregister with no drain — 054-rolling-deployments.md).
- **Stale client cache:** the caller caches a resolved set and does not refresh, so it misses new instances and keeps dead ones (002-caching.md).
- **Registry is a SPOF or splits:** the registry itself goes down or partitions, and callers cannot resolve — or resolve inconsistent views (095-network-partitions.md). It must be replicated, and callers need a sane fallback (last-known-good).
- **Health check too shallow:** a TCP/ping check keeps an instance that accepts connections but returns errors (056-health-checks.md).

**What to look for in the code**
- Are dead instances removed promptly? Look for: deregistration relies only on clean shutdown, with no TTL lease/heartbeat or health check to evict a crashed instance.
- Do callers refresh resolved addresses? Look for: the set is cached with no TTL or refresh, so new instances are missed and dead ones retained.
- Is there a fallback when the registry is unavailable? Look for: a registry outage or partition leaves callers with no last-known-good set and no degraded path.
- Is a discovery system justified for this topology? Look for: the instances have stable, fixed addresses that static config or a hostname already covers — the registry adds a distributed dependency for no movement. · tripwire

### 10. Circuit Breakers
Video: [010-circuit-breakers.mp4](../../../010-circuit-breakers/010-circuit-breakers.mp4) · Card: [010-circuit-breakers.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/010-circuit-breakers.md)

**How it fails (symptom → cause)**
- **No breaker in front of a hung dependency:** every caller waits the full timeout → threads, connections and queue slots fill up, and the outage spreads to callers that never touch the dependency.
- **Breaker during a partial outage:** the dependency still serves half its calls, but the breaker keeps tripping → success drops below what plain calls would get.
- **Slow to close:** the dependency recovers, but the breaker stays open for its full window, or its trial call hits a leftover failure → good calls are rejected after recovery.
- **One breaker for many independent targets:** one bad shard, host or region trips the breaker for all of them.
- **Tripping on the caller's own errors:** validation errors, 4xx or "not found" count as failures → a few bad requests cut off a healthy dependency.
- **Silent state:** nobody sees that the breaker is open → it looks like an unexplained outage.

**What to look for in the code**
- Does a breaker protect something that needs it? Look for: the protected call is local, serial with one caller, or already behind a queue, and the diff gives no concurrency or cost reason for the breaker.
- Do only dependency failures trip it? Look for: client-side errors (validation, 4xx other than 429, not found) count toward tripping.
- Does the open state give the caller a deliberate answer? Look for: the open state raises a generic error and no caller handles it (no fallback, no "try later", no degraded result).
- Is there one breaker per independent target? Look for: a single breaker covers targets that fail independently.
- Is each state change visible? Look for: opening and closing are not logged or exposed as a metric or status field.
- Does a stated reset time win over the timer? Look for: the breaker ignores the stated time and probes on its own fixed timer.

### 11. Timeouts
Video: [011-timeouts.mp4](../../../011-timeouts/011-timeouts.mp4) · Card: [011-timeouts.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/011-timeouts.md)

**How it fails (symptom → cause)**
- **No timeout:** a dependency accepts the connection and never answers → the caller waits forever, and on a serial queue every later run waits too.
- **Stops the waiter, not the work:** `Popen.wait(timeout=)`, `communicate(timeout=)` and `future.result(timeout=)` only raise; the child, thread or container keeps running and keeps spending.
- **Kills only the direct child:** `subprocess.run(timeout=)` SIGKILLs the child it started; a grandchild (`uv` → `python` → Docker container) survives as an orphan.
- **Measures the wrong thing:** urllib's `timeout` limits each socket operation, so a server that drips a byte every half second never trips it. `acp_prompt_timeout` is an idle timeout, so a busy agent never trips it.
- **Inner limit longer than outer:** the outer deadline fires first, so the inner cleanup never runs.
- **Too short:** normal slow cases fail, and with retries a small slowdown turns into a flood of repeated work.

**What to look for in the code**
- Does every new outbound call have a timeout? Look for: the call can block with no timeout and no enclosing deadline that also stops it.
- Does the timeout stop the work, not only the wait? Look for: on timeout the code only stops waiting, or kills only the direct child of something that can spawn its own children or containers.
- Is each inner limit shorter than the deadline around it? Look for: the inner timeout is greater than or equal to the enclosing one.
- Is a timeout reported as a timeout? Look for: the timeout is swallowed, retried with no limit, or reported without naming the operation and the limit that expired.
- Does the code know what its timeout measures? Look for: code or a comment treats a connect, per-read or idle timeout as a total deadline.
- Does a long-running CI job set `timeout-minutes`? Look for: that job has no `timeout-minutes`.

### 12. Retries
Video: [012-retries.mp4](../../../012-retries/012-retries.mp4) · Card: [012-retries.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/012-retries.md)

**How it fails (symptom → cause)**
- **Retrying permanent errors:** a 400 or "branch already exists" is retried three times → the same failure, three times slower, three times the load.
- **Retry amplification:** each layer of a call stack retries independently → a dead dependency sees attempts multiplied per layer (3 layers × 3 attempts = 27×).
- **Unbounded retries:** a retry loop with no attempt limit or deadline → the caller never finishes, and the dependency never gets room to recover.
- **Duplicate side effects:** a non-idempotent call times out after it actually succeeded → the retry charges, creates or sends a second time.
- **Wrong kind of retry:** an infrastructure failure is treated as a work failure → the system redoes the work (or asks a person or agent to fix it) when it should only repeat the call.
- **Retrying in lockstep:** many callers retry at the same instant after an outage → a synchronized spike (see 013-exponential-backoff.md).

**What to look for in the code**
- Is every retry bounded? Look for: there is no maximum attempt count and no deadline.
- Does it retry only temporary errors? Look for: it retries on every exception, or on errors that cannot succeed later (4xx other than 408/429, validation, auth, not found).
- Is the retried operation safe to repeat? Look for: a repeat could apply the effect twice and there is no idempotency key or check (see 014-idempotency.md).
- Is there one retrying layer? Look for: two or more layers retry the same failure.
- Does a failure that is not the work's fault avoid redoing the work? Look for: an infrastructure or tooling failure (crash, quota, timeout, no verdict) is handled the same way as a real negative result.

### 13. Exponential Backoff
Video: [013-exponential-backoff.mp4](../../../013-exponential-backoff/013-exponential-backoff.mp4) · Card: [013-exponential-backoff.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/013-exponential-backoff.md)

**How it fails (symptom → cause)**
- **No backoff:** immediate retries hammer a dependency that is already failing → it cannot recover, and in contention nobody makes progress.
- **Backoff without jitter:** clients that started together double their waits in lockstep → they collide again on every attempt, in bursts with idle gaps between.
- **No cap:** the doubling keeps growing → a client that failed ten times waits minutes or hours for no reason.
- **Ignoring the server's answer:** a client backs off by formula while the server said `Retry-After: 60` or gave a reset time → too early it is rejected again (and risks a ban), too late it wastes time.
- **A server that never says when:** it answers 429 or 503 without `Retry-After` → every client guesses, and the guesses arrive together.

**What to look for in the code**
- Does each retry wait before trying again? Look for: it retries immediately in a loop with no delay.
- Is the backoff capped and jittered? Look for: the wait has no cap, or many clients use the same deterministic delays with no jitter.
- Does it honor the server's own wait? Look for: that value is ignored in favor of a formula.
- Does our own 429 or 503 say when to retry? Look for: it has no `Retry-After` and the server knows, or can estimate, when capacity returns.
- Does polling stay on a fixed, documented interval? Look for: the loop polls with no delay, or ignores a poll interval the API sends.

### 14. Idempotency
Video: [014-idempotency.mp4](../../../014-idempotency/014-idempotency.mp4) · Card: [014-idempotency.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/014-idempotency.md)

**How it fails (symptom → cause)**
- **Lost response, duplicate effect:** the server creates the thing, the response is lost, and the client retries → two runs, two PRs, two charges.
- **Replay protection mistaken for idempotency:** a repeat is rejected as a replay or "already exists" → the client cannot tell whether its own request succeeded, or what it created.
- **Check-then-write race:** two copies of a request both see "key not found" before either records it → both act.
- **Key without parameters:** a client reuses a key for a different request → the server silently returns the old result for a new intent.
- **Non-convergent restart:** a crash leaves half-done state (a running process, a directory, a lock) → the next start fails on it, or leaves it running unsupervised.

**What to look for in the code**
- Can a repeat of this create, send or charge happen twice? Look for: a repeat performs the effect again and there is no idempotency key, natural unique key, or existence check.
- Does a repeat get the original answer? Look for: a repeat gets an error ("already exists", "replayed") instead of the first request's result.
- Is the key recorded atomically with the action? Look for: it checks for the key, then writes it in a separate step that a concurrent request can slip between.
- Is a reused key with different parameters rejected? Look for: the stored parameters are not compared, so a different request silently gets the old result.
- Does startup converge after a crash at any point? Look for: running it twice fails, or a crash leaves state that the next start neither cleans up nor adopts.

### 95. Network Partitions
Video: [095-network-partitions.mp4](../../../095-network-partitions/095-network-partitions.mp4) · Card: [095-network-partitions.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/095-network-partitions.md)

**How it fails (symptom → cause)**
- **Ambiguous write treated as failed:** the request succeeded but the reply was lost → the caller reports an error and forgets a resource that exists (an orphaned PR, a charged card), or retries and creates a duplicate.
- **Ambiguous write retried blindly:** a non-idempotent `POST` is resent → a duplicate, or a conflict error that the caller takes for a new failure.
- **No timeout:** a black-holed connection is never answered or reset → the caller waits forever.
- **Asymmetric partition:** heartbeats flow one way → failure detectors disagree, and a dead or isolated node stays leader, or two leaders appear.
- **Split brain on failover:** both sides accept writes during the partition → divergent data that must be reconciled by hand (GitHub, 2018).
- **Partition read as death:** a watcher cut off from a healthy node declares it dead and acts, restarting or failing over, on a false signal.

**What to look for in the code**
- Can every remote write's outcome be determined after a lost reply? Look for: on a timeout or connection error the code neither retries with an idempotency key nor looks the resource up by a natural key before reporting failure or retrying.
- Does every remote call time out? Look for: there is no connect and read timeout (or an overall deadline), so a black-holed peer hangs the caller.
- Is the behaviour during a partition chosen? Look for: it is unstated whether the path fails fast, degrades or queues while that service is unreachable.
- Can a partition create two writers? Look for: there is no quorum or fencing token preventing both sides from acting at once (038-distributed-locks.md).
- Are partition-tolerance mechanisms justified? Look for: there is one stateful node, and timeouts plus idempotent writes cover its remote calls.
