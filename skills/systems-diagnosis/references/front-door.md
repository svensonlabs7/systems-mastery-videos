# The front door

Who gets in, how fast, and which copy answers.

## First checks
- Count status codes over time: `grep -oE '" [0-9]{3} ' access.log | sort | uniq -c` (a wall of 429 or 503 is a limit, not a bug).
- Check whether one client or key is the whole load (group the access log by IP, token or API key).
- Read the queue depth and in-flight count at the moment it went bad, not now.
- For a proxy or gateway: compare its timeout and body-size limits with the app's, and check which upstream it routed to.

## Topics

### 1. Rate Limiting
Video: [001-rate-limiting.mp4](../../../001-rate-limiting/001-rate-limiting.mp4) · Card: [001-rate-limiting.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/001-rate-limiting.md)

**How it fails (symptom → cause)**
- **No cap on expensive work:** a buggy or hostile client sends 100 triggers → 100 builds queued, the plan budget is gone, and real work waits behind them.
- **Fixed-window edge burst:** 10 requests at 0.99 s and 10 at 1.01 s all pass a "10 per second" fixed window → twice the intended load in 20 ms.
- **Counting before authenticating:** unsigned requests use up the quota → a stranger locks out the legitimate client.
- **Limiter as a single point of failure:** the limit store (Redis) is down and the limiter fails closed → every request is refused. Stripe fails open for this reason.
- **Limit set at exactly the expected rate:** a client sending exactly at the limit gets occasional false rejections from timing jitter and boundary rounding.
- **Rejections that cost too much:** logging or answering every rejected request in full during a flood → the limiter itself exhausts disk or CPU.
- **A 429 with no `Retry-After`:** clients guess when to come back (see 013-exponential-backoff.md).

**What to look for in the code**
- Is expensive or externally reachable work capped? Look for: nothing limits how many such requests one caller can start, in flight or per period.
- Does authentication come before counting? Look for: unauthenticated requests count toward an authenticated caller's limit.
- Does the window allow edge bursts the cost cannot absorb? Look for: it uses a fixed window where a burst of twice the limit across the edge would exceed a hard cost or capacity bound.
- Does a limiter failure fail open, and is that a deliberate choice? Look for: a store outage refuses all traffic without a deliberate decision recorded in the code.
- Are rejections cheap? Look for: per-rejection writes have no size or rate bound.

### 3. Load Balancing
Video: [003-load-balancing.mp4](../../../003-load-balancing/003-load-balancing.mp4) · Card: [003-load-balancing.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/003-load-balancing.md)

**How it fails (symptom → cause)**
- **Blind policy on skewed load:** round-robin keeps sending requests to a backend stuck on an expensive request, so they queue behind it while other backends idle → tail latency multiplies (proof: round-robin p99 ~4× least-connections at the same load).
- **Dead backend still in rotation:** no health check, or one that only pings TCP, so a backend that accepts connections but returns errors keeps getting traffic (056-health-checks.md, 057-liveness-readiness-probes.md).
- **Lost session affinity:** a stateful backend is balanced per-request with no affinity, so a user's requests hit backends that do not have their session (046-horizontal-scaling.md: keep state out of the process instead).
- **No connection draining:** a backend is removed mid-request (deploy, scale-in), killing in-flight work (054-rolling-deployments.md).
- **Thundering retry on one backend:** a backend flaps, its load shifts to the rest, pushing them over and cascading (010-circuit-breakers.md).
- **Balancer is a SPOF:** the single balancer has no redundancy, so its failure takes everything down (085-failover.md).

**What to look for in the code**
- Does the dispatch policy match the request-cost distribution? Look for: it uses round-robin (or a static hash) while request costs are heavy-tailed or backends are heterogeneous, so a busy backend keeps receiving work — use least-connections/least-load or P2C.
- Are unhealthy backends removed by a meaningful health check? Look for: there is no health check, or it checks only TCP/port liveness while the backend can still return errors.
- Is in-flight work drained before a backend leaves the pool? Look for: removal terminates in-flight requests with no drain.
- Is load balancing justified here at all? Look for: there is a single backend and the real need is admission control / shedding, not distribution. · tripwire

### 4. Reverse Proxies
Video: [004-reverse-proxies.mp4](../../../004-reverse-proxies/004-reverse-proxies.mp4) · Card: [004-reverse-proxies.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/004-reverse-proxies.md)

**How it fails (symptom → cause)**
- **Trusting a client-supplied forwarded header:** the app reads `X-Forwarded-For` (or `CF-Connecting-IP`) as the client IP, but a request that did not pass the real proxy — or a proxy that forwards the client's own header untouched — lets the client set any IP, bypassing IP allowlists/rate limits or poisoning logs (proof).
- **Buffering / partial relay:** the proxy forwards a response before the upstream has finished, or cuts it off, so the client gets a truncated body (the factory's egress proxy hit exactly this; fixed by reading until the upstream closes — 066-observability.md era).
- **Timeout and retry mismatch:** proxy and backend disagree on timeouts, so the proxy retries or 504s a request the backend is still processing, duplicating non-idempotent work (011-timeouts.md, 014-idempotency.md).
- **Header/host confusion:** the proxy passes an attacker-controlled `Host` or forwarded header that the backend uses to build URLs or cache keys (web-cache poisoning, open redirect — 048-cdn.md).
- **Origin reachable directly:** the backend also accepts traffic that skips the proxy, so the proxy's TLS, auth and WAF are bypassed (080-ssrf.md).
- **Single point of failure:** the one front door goes down and everything behind it is unreachable, if it has no redundancy (085-failover.md).

**What to look for in the code**
- Is a forwarded client identity trusted only from a known proxy? Look for: the value is trusted without confirming the request actually came through the trusted proxy (by network path, a validated proxy token/JWT, or the rightmost trusted hop), so a client or non-proxy caller can forge it.
- Can the backend be reached without going through the proxy? Look for: the backend also accepts direct traffic that skips the proxy's TLS, auth or WAF.
- Do proxy and backend agree on timeouts and retries? Look for: the proxy can time out and retry a request the backend is still running, with no idempotency key.
- Is an added reverse proxy justified? Look for: there is one backend on a private/loopback link and nothing cross-cutting (TLS, auth, rate limit, routing) for the proxy to enforce.

### 5. API Gateways
Video: [005-api-gateways.mp4](../../../005-api-gateways/005-api-gateways.mp4) · Card: [005-api-gateways.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/005-api-gateways.md)

**How it fails (symptom → cause)**
- **Backend reachable without the gateway:** a service also listens on a route that skips the gateway, so its auth, limits and validation are bypassed (004-reverse-proxies.md, 080-ssrf.md).
- **Validation only at the gateway, trust blind behind it:** the gateway validates, but a second path (internal call, a new route) reaches the backend unvalidated, and the backend assumed the gateway checked.
- **Auth at the gateway, authorization forgotten:** the gateway proves *who* the caller is but not *what* they may do; a backend that trusts "the gateway let it through" skips per-resource authorization (068-iam.md defers here).
- **One gateway, one blast radius:** all traffic funnels through it, so its outage or a bad config change is a total outage, and it is a prime DDoS target (075-ddos-protection.md, 085-failover.md).
- **Inconsistent limits:** rate limits set per-route at the gateway but state kept per-instance, so scaling the gateway multiplies the real limit (001-rate-limiting.md, 046-horizontal-scaling.md).
- **Leaky errors:** the gateway passes backend stack traces or internal hostnames straight to clients.

**What to look for in the code**
- Is every backend route reachable only through the gateway? Look for: the backend also accepts traffic that bypasses the gateway's auth, validation or limits.
- Is request validation enforced before the backend acts? Look for: input constraints that protect an invariant (allowed values, formats, sizes) are not checked at the entry boundary, so the backend trusts unvalidated input.
- Does "authenticated" imply "authorized" incorrectly? Look for: the backend treats passing the gateway as permission to act on any resource, with no per-action authorization.
- Is a heavyweight gateway justified for this surface? Look for: there is one service whose framework already enforces auth, validation and limits, and the gateway adds a hop without a concern it uniquely handles.

### 44. Backpressure
Video: [044-backpressure.mp4](../../../044-backpressure/044-backpressure.mp4) · Card: [044-backpressure.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/044-backpressure.md)

**How it fails (symptom → cause)**
- **Unbounded queue:** producers outpace the consumer → the queue grows without limit, every item waits longer than the last, and memory or disk runs out.
- **Backlog outlives the spike:** the overload ends but the queue stays deep → latency stays high long after, and stale work runs first.
- **Hidden overload:** only errors are monitored and the queue never errors → nobody sees the growing backlog until items are hours old.
- **Pipe deadlock:** a parent starts a child with `stdout=PIPE` and waits for it to exit without reading → the child fills the pipe buffer and blocks forever, and so does the parent.
- **Unbounded fan-out per request:** each request starts its own threads or tasks with no global cap → concurrency multiplies with load (Little's Law: in flight = arrival rate × latency).

**What to look for in the code**
- Is every new queue or buffer bounded? Look for: nothing limits its size.
- Is there a deliberate choice at the bound? Look for: a full queue silently drops work, or the choice between blocking and refusing is not explicit and reported (a 429 or 503, an error, a counter).
- Is the backlog visible? Look for: neither its depth nor the age of its oldest item is exposed (status, metric, heartbeat).
- Is a child process's output drained? Look for: the code waits for the process to exit (`wait()`) without reading its pipes. Use `communicate()`, `run(capture_output=True)`, or send the output to a file.
- Is fan-out capped across requests? Look for: the per-request count has no global ceiling and the endpoint is reachable by more than one trusted caller.
