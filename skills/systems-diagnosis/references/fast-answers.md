# Fast answers

Keep answers close, keep them fresh, and measure speed the way users feel it.

## First checks
- Fetch the same URL twice and compare `Age`, `Cache-Control`, `ETag` and `CF-Cache-Status` headers (`curl -sI`).
- Ask what writes the data and what deletes the cached copy; a stale answer means the second step is missing or races the first.
- Measure p50 and p99 separately; a slow few with a normal median points at one slow dependency, GC, or a cold path.

## Topics

### 2. Caching
Video: [002-caching.mp4](../../../002-caching/002-caching.mp4) · Card: [002-caching.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/002-caching.md)

**How it fails (symptom → cause)**
- **Cold cache as an outage trigger:** a deploy or flush empties the cache, and the backend sees several times its normal load at once (proof A: about twice as many backend calls in the first 1,000 requests).
- **Stampede:** a popular key expires and 50 concurrent requests each call the backend (proof B).
- **No negative caching:** a failing or missing resource is re-fetched on every request, amplifying the failure.
- **Hard expiry on refresh failure:** the cached value is discarded when the refresh errors, so a brief source outage blanks data that was fine a minute ago (proof C).
- **Stale forever:** an entry treated as immutable changes (035-eventual-consistency.md).
- **Unbounded growth:** a cache with no size limit or eviction is a memory leak (041-memory-leaks.md).
- **Private data in a shared cache:** a per-user response without `Cache-Control: private` or `no-store` is stored by a CDN or proxy and served to others.

**What to look for in the code**
- Is staleness bounded and acceptable? Look for: there is no TTL or invalidation, or the stated staleness exceeds what readers of the data can tolerate.
- Can concurrent misses stampede the source? Look for: concurrent misses for the same key each call the source, at a concurrency the source cannot absorb, with no coalescing or locking.
- Does the system survive a cold cache? Look for: an empty cache (deploy, restart, flush) would send more load than the source can take, with no warm-up, throttling or coalescing.
- Are failures handled deliberately? Look for: errors are cached as successes, or failures are retried on every request with no negative caching or backoff, on a path called frequently.
- Is the cache bounded? Look for: it has no maximum size or eviction and its keys grow with traffic or data.
- Are per-user or private responses kept out of shared caches? Look for: the response has no `Cache-Control: private` or `no-store`, and a cache rule could store it.

### 48. CDN
Video: [048-cdn.mp4](../../../048-cdn/048-cdn.mp4) · Card: [048-cdn.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/048-cdn.md)

**How it fails (symptom → cause)**
- **Private content cached:** a per-user or authenticated response without `private` or `no-store` is cached at the edge and served to others, often after someone adds a "cache everything" rule.
- **Web cache deception:** the origin serves a private page for `/page/anything.css`, and the CDN caches it under the static-looking path.
- **Long-tail misses:** many distinct objects, each rarely requested per POP → a low hit ratio and little offload (proof B), unless tiered caching or a longer TTL is used.
- **Stale after deploy:** long TTLs on unversioned asset names (`app.js`) keep the old version at the edge, and purges are missed or slow. Use content-hashed file names.
- **Cache key too broad or too narrow:** ignoring a header or query parameter the response varies on serves the wrong variant; including noise such as tracking parameters destroys the hit ratio.
- **Origin exposed:** the origin is reachable directly, bypassing the CDN's WAF and access control.

**What to look for in the code**
- Are authenticated and per-user responses uncacheable at the edge? Look for: the response lacks `Cache-Control: private` or `no-store`, or a cache rule could store it.
- Can a static-looking path return dynamic or private content? Look for: a request like `/private/x.css` returns the private page with a 200, instead of a 404 or a content type that matches the extension.
- Are cached assets versioned? Look for: file names are not content-hashed and there is no purge on deploy.
- Does the cache key match what the response varies on? Look for: a varying input is missing from the key (or from `Vary`), or noise inputs are in it.
- Is the origin reachable only through the CDN? Look for: the origin also accepts direct traffic that skips the CDN's TLS, WAF or access control.

### 49. Edge Caching
Video: [049-edge-caching.mp4](../../../049-edge-caching/049-edge-caching.mp4) · Card: [049-edge-caching.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/049-edge-caching.md)

**How it fails (symptom → cause)**
- **Expiry stalls clients:** with `max-age` only, the first request after each expiry waits for the full origin round trip, and under load many wait at once (proof A).
- **Origin outage passes straight through:** without `stale-if-error`, a 503 from the origin reaches users even though a perfectly good cached copy exists (proof B).
- **Wrong variant served:** the response varies by a header (language, device, auth) that the cache key ignores → users get someone else's variant (proof C).
- **Directive conflicts:** `s-maxage` with `stale-while-revalidate`, or `must-revalidate` with `stale-if-error`, quietly disables stale serving on some CDNs.
- **Stale forever by mistake:** a large `stale-if-error` hides a dead origin for days, and nobody notices because users still get pages.
- **Edge and browser TTL mixed up:** `max-age` meant for the edge also pins content in browsers, where it cannot be purged.

**What to look for in the code**
- Is the response safe to share at the edge? Look for: the response can differ per user or per authentication state and is not marked `private` or `no-store`.
- Does the cache key cover every input the response varies on? Look for: the cache key (or a `Vary` the CDN honours) does not include that input.
- Is behaviour at expiry and on origin failure chosen? Look for: there is no `stale-while-revalidate` or `stale-if-error` decision, so expiry stalls clients or an origin 5xx is passed straight through.
- Do the directives work together on this CDN? Look for: a combination disables another on the target CDN (for example `s-maxage` with stale serving on Cloudflare).
- Is stale serving bounded and visible? Look for: the stale window is unbounded or long, with nothing alerting that the origin is failing.

### 50. Cache Invalidation
Video: [050-cache-invalidation.mp4](../../../050-cache-invalidation/050-cache-invalidation.mp4) · Card: [050-cache-invalidation.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/050-cache-invalidation.md)

**How it fails (symptom → cause)**
- **Stale set race:** read old value, the write and invalidation happen, then the old value is filled into the cache → stale until the TTL, or forever with no TTL. It happens with update-then-set and with update-then-delete alike (proof A).
- **Invalidating before writing:** the cache is deleted, a reader refills the old value, then the database is updated → stale.
- **Invalidation lost:** the delete message is dropped or the invalidating process crashes → stale with no bound. TTLs are the safety net.
- **Keys missed:** a write changes data feeding several cached views (lists, counts, derived pages), but only one key is invalidated.
- **Writer does not invalidate its own change:** the process that made the change keeps serving its own cached pre-change value until the TTL (proof C).
- **Invalidation storms:** a hot key invalidated on every write sends every reader to the source (thundering herd).

**What to look for in the code**
- Can a concurrent fill write back a value older than the latest write? Look for: a fill can land after a newer write's invalidation, with no lease, version check or compare-and-set, and no TTL short enough for readers to tolerate the result.
- Does every write invalidate every view it affects? Look for: some cached key or derived view that depends on the changed data is neither invalidated nor bounded by a TTL readers can accept.
- Is the order write-then-invalidate? Look for: the cache is invalidated before the source is updated, or updated in place where a delete would be idempotent.
- Is there a TTL backstop? Look for: entries have no expiry, so one lost invalidation leaves them stale forever.
- Does the writer invalidate its own reads? Look for: the change does not invalidate the process's own cached entry, and readers act on the freshness of that view.

### 91. Latency
Video: [091-latency.mp4](../../../091-latency/091-latency.mp4) · Card: [091-latency.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/091-latency.md)

**How it fails (symptom → cause)**
- **Average hides the problem:** a mean of 120 ms hides a long tail, or "improves" to 85 ms when 30% of requests fail in 2 ms (proof B).
- **Errors excluded from latency:** only successful requests are timed → slow timeouts, the worst user experience, are invisible.
- **Serial round trips:** a request makes N sequential network calls → latency is N times the round trip, and the fix is batching or parallelism, not faster code (027-n-plus-one-queries.md).
- **New connection per call:** every call pays DNS, TCP and TLS → about twice the round trip (proof A; 028-connection-pooling.md).
- **Wrong layer optimized:** the in-process work is tuned while one remote call is 99% of the time.
- **No budget:** nobody knows which hop may spend what, so every team assumes it is someone else's.

**What to look for in the code**
- Is latency measured per route and per outcome? Look for: a new service ships with no latency measurement, or the new path is left out of the existing distribution (histogram or percentiles, failures included and labelled).
- Does a request path make serial remote calls that could be batched or parallel? Look for: independent calls run one after another in a path where their sum is user-visible.
- Is the optimization aimed at the largest share? Look for: no measurement shows that the optimized step is a significant share of the path's latency.
- Does the dependency call have a latency bound? Look for: there is no timeout below the caller's own deadline (011-timeouts.md).

### 92. Throughput
Video: [092-throughput.mp4](../../../092-throughput/092-throughput.mp4) · Card: [092-throughput.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/092-throughput.md)

**How it fails (symptom → cause)**
- **Goodput collapse:** offered load passes capacity, the queue grows, latency passes the clients' timeout, and the server spends all its time on abandoned requests. Throughput stays at 100% while useful work falls to a few percent (proof A).
- **Retries amplify overload:** timed-out clients resend, so offered load grows exactly when capacity is gone (012-retries.md).
- **Scaling the wrong resource:** more web workers in front of a saturated database, or more threads on a single lock → no gain, sometimes a loss.
- **Contention past saturation:** more concurrency than the resource can use adds queueing and context switching, and throughput falls (proof B).
- **Unbounded queues:** they hide the overload until memory or latency runs out (044-backpressure.md).
- **Unknown capacity:** nobody has measured the saturation point, so the first sign is an outage.

**What to look for in the code**
- Is excess load rejected before it is worked on? Look for: work is accepted without bound and processed after callers may have given up, with no admission limit, queue bound or deadline check.
- Is the change aimed at the bottleneck? Look for: no measurement shows that the resource being scaled is the bottleneck at the expected load.
- Is work discarded once its deadline has passed? Look for: a worker starts or continues a request whose caller has already timed out.
- Is saturation known? Look for: there is no load test or measurement showing throughput and latency at and beyond the expected peak.
- Is more throughput needed? Look for: measured utilization at the expected peak is low.

### 93. P99 Latency
Video: [093-p99-latency.mp4](../../../093-p99-latency/093-p99-latency.mp4) · Card: [093-p99-latency.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/093-p99-latency.md)

**How it fails (symptom → cause)**
- **Averaged percentiles:** a dashboard averages per-host p99s, or per-minute p99s over an hour → a number that is neither the fleet's nor the hour's p99. It can be too high or too low (proof A).
- **Coordinated omission:** a closed-loop benchmark reports p99 = 1 ms for a service that makes 10% of its users wait up to a second (proof B).
- **Coarse buckets:** buckets at 100, 200, 300 and 450 ms report a 320 ms spike as about 443 ms, or hide a change entirely.
- **Too few samples:** the p99 of 50 requests ranges from 44 to 250 ms between identical repeats (proof C), so a "regression" can be noise.
- **Percentile of the wrong population:** errors excluded, or only one endpoint's p99 reported for a mixed page.
- **Timeouts set from the average:** a timeout at twice the mean cuts off the normal tail → spurious failures and retries.

**What to look for in the code**
- Are latency percentiles computed from mergeable distributions? Look for: it averages or sums precomputed percentiles across hosts or windows, instead of merging histograms (or raw samples) and computing the percentile once.
- Does the load test avoid coordinated omission? Look for: it waits for each response before sending the next and measures from the actual send time, instead of scheduling requests open-loop and measuring from the intended send time.
- Is there enough data for the percentile claimed? Look for: the window holds too few samples for that percentile to be stable (rule of thumb: at least 100/(100−p) × 10, so 1,000 for p99), with no minimum-count guard.
- Are timeouts set from the observed tail? Look for: it is set from a mean, or below the observed maximum, with no margin above the tail.

### 94. Tail Latency
Video: [094-tail-latency.mp4](../../../094-tail-latency/094-tail-latency.mp4) · Card: [094-tail-latency.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/094-tail-latency.md)

**How it fails (symptom → cause)**
- **Fan-out amplification ignored:** each backend's p99 looks fine, but a page that waits for 100 of them is slow most of the time (proof A).
- **Hedging non-idempotent or expensive work:** the duplicate charges twice, sends twice, or doubles the cost of a scarce resource.
- **Hedging too early:** a hedge threshold below the typical latency duplicates most requests, doubles load, and makes the tail worse under pressure.
- **No cancellation:** losing copies keep running → wasted capacity that lengthens everyone's queue.
- **Synchronized background work:** GC, compaction or cron jobs on many machines at random times → some server is always slow, so the fan-out always waits.
- **Critical path ignored:** optimizing jobs that are not the slowest leaves the end-to-end latency unchanged.

**What to look for in the code**
- Does a request wait on many parallel sub-requests? Look for: there is no per-sub-request timeout or partial-result path, so the slowest member sets the latency without bound.
- Is hedging limited to safe, cheap work? Look for: the hedged operation is not idempotent, is expensive or quota-bound, is not cancelled when the first answer arrives, or is hedged before roughly its p95 latency.
- Is the latency work aimed at the critical path? Look for: that branch is not the slowest one on the measured critical path.
- Is the tail measured where users experience it? Look for: only per-backend latency is measured, not the end-to-end latency of the combined request.
