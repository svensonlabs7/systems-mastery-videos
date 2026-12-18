# Systems Mastery Videos

Short narrated explainers on 111 systems-engineering topics, from rate limiting to postmortems, for builders without
a systems background. Each is about a minute, drawn in the Conceptual Sketch style (graphite on paper, grey marker,
one orange accent, ballpoint notes), and rendered from pure code (Skia + Kokoro TTS + FFmpeg).

Also included: [the-factory-explained/](the-factory-explained/), a 4-part companion series on how an autonomous
software factory (the project these topics were learned from) turns a feature request into a reviewed PR.

| # | Skill | Video | Story |
|---|---|---|---|
| 1 | Rate Limiting | [001-rate-limiting.mp4](001-rate-limiting/001-rate-limiting.mp4) | A runaway script runs up a $4,800 AI bill overnight; a token bucket at the door. |
| 2 | Caching | [002-caching.mp4](002-caching/002-caching.mp4) | A slow recipe page; the answer kept on a sticky note, fresh for a minute. |
| 3 | Load Balancing | [003-load-balancing.mp4](003-load-balancing/003-load-balancing.mp4) | Launch day: taking turns feeds the copy stuck on a huge job; least-busy and health checks. |
| 4 | Reverse Proxies | [004-reverse-proxies.mp4](004-reverse-proxies/004-reverse-proxies.mp4) | A stranger writes "from the office" on their own note; the desk writes who really knocked, and the back door is locked. |
| 5 | API Gateways | [005-api-gateways.mp4](005-api-gateways/005-api-gateways.mp4) | The newest part forgot the login check; one gate with one checklist in front of every part. |
| 6 | CI/CD | [006-ci-cd.mp4](006-ci-cd/006-ci-cd.mp4) | Two changes pass alone and break the app together; a belt tests each on today's app and ships by script. |
| 7 | Docker | [007-docker.mp4](007-docker/007-docker.mp4) | Works on the laptop, crashes on the server; one sealed, layered box runs the same everywhere. |
| 8 | Kubernetes | [008-kubernetes.mp4](008-kubernetes/008-kubernetes.mp4) | Three copies started once all crash by Monday; a manager counts against "want: 3" and keeps it true. |
| 9 | Service Discovery | [009-service-discovery.mp4](009-service-discovery/009-service-discovery.mp4) | A typed-in address dies overnight; a phone book by name, and copies that stop checking in are erased. |
| 10 | Circuit Breakers | [010-circuit-breakers.mp4](010-circuit-breakers/010-circuit-breakers.mp4) | A hung weather service freezes the app; a switch opens after five failures, then lets one test call through. |
| 11 | Timeouts | [011-timeouts.mp4](011-timeouts/011-timeouts.mp4) | One call never answers and six hours of orders wait; a timer on every call, and stop the work too. |
| 12 | Retries | [012-retries.mp4](012-retries/012-retries.mp4) | One save in five lost to blips; up to three tries for blips only, in one layer (or 27 calls). |
| 13 | Exponential Backoff | [013-exponential-backoff.mp4](013-exponential-backoff/013-exponential-backoff.mp4) | Fifty clients retry in waves; doubling waits plus a random extra spread them under the line. |
| 14 | Idempotency | [014-idempotency.mp4](014-idempotency/014-idempotency.mp4) | A lost reply and a second tap charge twice; a ticket per payment, and a repeat gets the first result. |
| 15 | Message Queues | [015-message-queues.mp4](015-message-queues/015-message-queues.mp4) | Uploads jam the page and a restart loses the waiting work; a ticket rail on disk, taken down only when done. |
| 16 | Pub/Sub | [016-pub-sub.mp4](016-pub-sub/016-pub-sub.mp4) | A restarting helper misses loudspeaker announcements; a board that keeps them and a bookmark per helper. |
| 17 | Event-Driven Architecture | [017-event-driven-architecture.mp4](017-event-driven-architecture/017-event-driven-architecture.mp4) | A domino chain stops silently at a lost listener; a conductor fails loudly, and the outbox saves event and change together. |
| 18 | Distributed Transactions | [018-distributed-transactions.mp4](018-distributed-transactions/018-distributed-transactions.mp4) | A crash between two saves loses $100; a coordinator's vote can lock everyone; one database, one save. |
| 19 | Saga Pattern | [019-saga-pattern.mp4](019-saga-pattern/019-saga-pattern.mp4) | A declined card leaves a flight and hotel held; an undo per step, run backwards, a saga log, and "pending". |
| 20 | Dead Letter Queues | [020-dead-letter-queues.mp4](020-dead-letter-queues/020-dead-letter-queues.mp4) | One broken order blocks the line forever; three strikes, set aside, alert, and send it back after the fix. |
| 21 | Cron Jobs | [021-cron-jobs.mp4](021-cron-jobs/021-cron-jobs.mp4) | A 12-minute job every 5 minutes piles up three deep and loses points; a lock, UTC, and a missing-run alert. |
| 22 | WebSockets | [022-websockets.mp4](022-websockets/022-websockets.mp4) | A stranger's site reads private chat over an open line; check the origin, and hang up on silence. |
| 23 | Long Polling | [023-long-polling.mp4](023-long-polling/023-long-polling.mp4) | "Driver arrived" shows 15 s late; hold the question open until there's news, without tying up workers. |
| 24 | Server-Sent Events | [024-server-sent-events.mp4](024-server-sent-events/024-server-sent-events.mp4) | A blip drops a goal from the live stream; number every update and resume from the last one seen. |
| 25 | Database Indexing | [025-database-indexing.mp4](025-database-indexing/025-database-indexing.mp4) | A lookup reads a million rows; a sorted index halves its way to the row in about twenty steps. |
| 26 | Query Optimization | [026-query-optimization.mp4](026-query-optimization/026-query-optimization.mp4) | Page 50,000 reads and throws away a million orders; read the plan, and jump with a bookmark. |
| 27 | N+1 Queries | [027-n-plus-one-queries.mp4](027-n-plus-one-queries/027-n-plus-one-queries.mp4) | A dashboard makes 101 trips to the database; fetch every order's items in one ask. |
| 28 | Connection Pooling | [028-connection-pooling.mp4](028-connection-pooling/028-connection-pooling.mp4) | Every page pays a fresh handshake; a small pool lends connections back and forth, and leaks drain it. |
| 29 | Read Replicas | [029-read-replicas.mp4](029-read-replicas/029-read-replicas.mp4) | A like count runs backwards across lagging copies; one copy per visitor, fresh reads from the main one. |
| 30 | Sharding | [030-sharding.mp4](030-sharding/030-sharding.mp4) | Split by date, every new order hits one machine; a hashed key spreads them, and a ring keeps growth cheap. |
| 31 | Partitioning | [031-partitioning.mp4](031-partitioning/031-partitioning.mp4) | One ever-growing table scans the year for "this month"; a drawer per month, retired whole, and no size cap. |
| 32 | Replication | [032-replication.mp4](032-replication/032-replication.mp4) | Failover loses orders already told "saved"; wait for the copy when it matters; a copy is not a backup. |
| 33 | Leader Election | [033-leader-election.mp4](033-leader-election/033-leader-election.mp4) | Three copies each send the newsletter; one elected leader, random waits so the vote can't split. |
| 34 | CAP Theorem | [034-cap-theorem.mp4](034-cap-theorem/034-cap-theorem.mp4) | A broken link sells the last ticket twice; per action, refuse on the smaller side or answer marked stale. |
| 35 | Eventual Consistency | [035-eventual-consistency.mp4](035-eventual-consistency/035-eventual-consistency.mp4) | Two regions' five votes sync to five; add tallies instead of replacing totals, and read enough copies. |
| 36 | Optimistic Locking | [036-optimistic-locking.mp4](036-optimistic-locking/036-optimistic-locking.mp4) | Bob's save erases Alice's paragraph; "only if still version 1" refuses it, and he adds on top. |
| 37 | Pessimistic Locking | [037-pessimistic-locking.mp4](037-pessimistic-locking/037-pessimistic-locking.mp4) | A lock over every seat, held through the card charge, makes one line; lock one seat briefly, with a timeout. |
| 38 | Distributed Locks | [038-distributed-locks.mp4](038-distributed-locks/038-distributed-locks.mp4) | A frozen server's expired lock lets a stale report win; numbered grants let storage refuse it. |
| 39 | Race Conditions | [039-race-conditions.mp4](039-race-conditions/039-race-conditions.mp4) | Two requests slip through the check-then-act gap and 101 get a gift; claim in one step, or lock. |
| 40 | Deadlocks | [040-deadlocks.mp4](040-deadlocks/040-deadlocks.mp4) | Two transfers each hold one account and wait for the other; lock lowest number first, with timeouts. |
| 41 | Memory Leaks | [041-memory-leaks.mp4](041-memory-leaks/041-memory-leaks.mp4) | A note per visitor, never thrown away, crashes the app weekly; cap it, and check memory levels off. |
| 42 | Garbage Collection | [042-garbage-collection.mp4](042-garbage-collection/042-garbage-collection.mp4) | With cleanup off, loops pile up to 190 MB; one sweep frees them; pauses grow with the live heap. |
| 43 | Thread Safety | [043-thread-safety.mp4](043-thread-safety/043-thread-safety.mp4) | A tidy-up into a helper loses 3 in 4 sales from a shared total; lock the update, or give each worker its own tally. |
| 44 | Backpressure | [044-backpressure.mp4](044-backpressure/044-backpressure.mp4) | An endless line grows quietly and outlasts the rush; cap it at 20 and answer "busy, try again". |
| 45 | Autoscaling | [045-autoscaling.mp4](045-autoscaling/045-autoscaling.mp4) | The server count chases every wobble, 56 changes in 20 minutes; ignore small changes, wait to scale down, set a maximum. |
| 46 | Horizontal Scaling | [046-horizontal-scaling.mp4](046-horizontal-scaling/046-horizontal-scaling.mp4) | Two copies each count 15 failed logins and the alarm at 20 stays silent; keep nothing private, watch shared locks. |
| 47 | Vertical Scaling | [047-vertical-scaling.mp4](047-vertical-scaling/047-vertical-scaling.mp4) | Four times the cores, 2.4x faster: serial work and a 2-core container; find the bottleneck, let the app see it. |
| 48 | CDN | [048-cdn.mp4](048-cdn/048-cdn.mp4) | Sydney's requests cross the ocean to Virginia; an edge copy nearby, and private pages passed straight through. |
| 49 | Edge Caching | [049-edge-caching.mp4](049-edge-caching/049-edge-caching.mp4) | A restart turns an expired edge copy into error pages; serve stale while refreshing, and on error. |
| 50 | Cache Invalidation | [050-cache-invalidation.mp4](050-cache-invalidation/050-cache-invalidation.mp4) | A late reader refills the cache with the old price after you clear it; cancelled tickets refuse the refill. |
| 51 | Feature Flags | [051-feature-flags.mp4](051-feature-flags/051-feature-flags.mp4) | Knight Capital: a reused flag wakes dead code on the one server that missed the update; fresh names, delete when done. |
| 52 | Blue-Green Deployment | [052-blue-green-deployment.mp4](052-blue-green-deployment/052-blue-green-deployment.mp4) | The new copy's startup marks the old copy's live order as crashed; one switch, a way back, both safe side by side. |
| 53 | Canary Releases | [053-canary-releases.mp4](053-canary-releases/053-canary-releases.mp4) | A bug shipped to everyone fails ~1,200 requests; 5% first, compared side by side, catches it at 8. |
| 54 | Rolling Deployments | [054-rolling-deployments.mp4](054-rolling-deployments/054-rolling-deployments.mp4) | Restarts error every release; replace one server at a time, back only when ready (44, 22, 0 failures). |
| 55 | Rollbacks | [055-rollbacks.mp4](055-rollbacks/055-rollbacks.mp4) | The safe old version crashes on records the new one wrote; ship format changes in two steps. |
| 56 | Health Checks | [056-health-checks.mp4](056-health-checks/056-health-checks.mp4) | "All healthy" while every order fails on an expired login; check what the job needs, alert on deep checks. |
| 57 | Liveness & Readiness Probes | [057-liveness-readiness-probes.mp4](057-liveness-readiness-probes/057-liveness-readiness-probes.mp4) | A check at 30 s kills a 90 s start eleven times; startup, liveness and readiness probes each do one job. |
| 58 | Monitoring | [058-monitoring.mp4](058-monitoring/058-monitoring.mp4) | Down all Saturday until a customer emails; a check that reaches the real app, and a tested alert to a phone. |
| 59 | Logging | [059-logging.mp4](059-logging/059-logging.mp4) | 5,874 lines, no timestamps, and a forged "refunded" line from a customer's name; one JSON line per event. |
| 60 | Distributed Tracing | [060-distributed-tracing.mp4](060-distributed-tracing/060-distributed-tracing.mp4) | Checkout takes 8 s across four services; one ID carried along every hop draws the waterfall. |
| 61 | Metrics | [061-metrics.mp4](061-metrics/061-metrics.mp4) | A log search counts a usage-limit hit three times when it happened once; count at the source, four signals. |
| 62 | Alerts | [062-alerts.mp4](062-alerts/062-alerts.mp4) | Eighteen false pages, a muted phone, then a dead app that pages nothing; three in a row, plus a heartbeat rule. |
| 63 | SLOs | [063-slos.mp4](063-slos/063-slos.mp4) | A 99.9% promise over 60 orders a month breaks in week one; a target users need, over enough events. |
| 64 | SLIs | [064-slis.mp4](064-slis/064-slis.mp4) | The app says 6 of 8 builds finished; users got 7 of 8, and not the same ones. Measure from the user's side. |
| 65 | Error Budgets | [065-error-budgets.mp4](065-error-budgets/065-error-budgets.mp4) | Features vs fixes, argued weekly; a budget of allowed failure, spent by misses, with rules agreed in advance. |
| 66 | Observability | [066-observability.mp4](066-observability/066-observability.mp4) | "Which order costs the most?" and no chart can say; one wide record per job turns new questions into a filter. |
| 67 | Secrets Management | [067-secrets-management.mp4](067-secrets-management/067-secrets-management.mp4) | A key in a debug file is pushed to a public repo and abused; scan before the push, least keys, cancel first. |
| 68 | IAM | [068-iam.mp4](068-iam/068-iam.mp4) | A photo helper holding the admin key opens all seven doors when hacked; one narrow key per job opens one. |
| 69 | OAuth | [069-oauth.mp4](069-oauth/069-oauth.mp4) | A stolen one-time sign-in code is redeemed first; PKCE ties the code to your app's secret, exact return addresses. |
| 70 | JWT Rotation | [070-jwt-rotation.mp4](070-jwt-rotation/070-jwt-rotation.mp4) | A forged "admin, no signature" pass gets in; strict checks, and signing keys rotated with an overlap. |
| 71 | TLS | [071-tls.mp4](071-tls/071-tls.mp4) | Certificate checking switched off, and a fake server on café wifi gets a password; never stop checking. |
| 72 | Encryption at Rest | [072-encryption-at-rest.mp4](072-encryption-at-rest/072-encryption-at-rest.mp4) | A stolen laptop's drive reads as plain bytes; disk encryption turns it to noise, but not on a running machine. |
| 73 | Encryption in Transit | [073-encryption-in-transit.mp4](073-encryption-in-transit/073-encryption-in-transit.mp4) | Plain text between "internal" services lets a hacked neighbor copy tokens; TLS on every hop. |
| 74 | WAF | [074-waf.mp4](074-waf/074-waf.mp4) | A pattern filter blocks a real customer and misses a reworded attack; a helpful layer, never the fix. |
| 75 | DDoS Protection | [075-ddos-protection.mp4](075-ddos-protection/075-ddos-protection.mp4) | Slow connections hold all twenty slots and customers get 6%; a buffering edge in front, server address hidden. |
| 76 | CORS | [076-cors.mp4](076-cors/076-cors.mp4) | A setting that echoes any origin lets a stranger's page read a user's data; blocked is the safe default. |
| 77 | CSRF | [077-csrf.mp4](077-csrf/077-csrf.mp4) | A hidden form on a forum moves a logged-in user's money; a token only your forms have, same-site cookies. |
| 78 | SQL Injection | [078-sql-injection.mp4](078-sql-injection/078-sql-injection.mp4) | A typed "' OR '1'='1" logs in as admin; pass input as a value, never pasted into the query. |
| 79 | XSS | [079-xss.mp4](079-xss/079-xss.mp4) | A review with hidden code runs in every visitor's browser; show user text as text, plus a CSP. |
| 80 | SSRF | [080-ssrf.mp4](080-ssrf/080-ssrf.mp4) | A picture-from-URL feature fetches the server's own cloud keys; allow-list, refuse internal, block at the network. |
| 81 | Database Migrations | [081-database-migrations.mp4](081-database-migrations/081-database-migrations.mp4) | Renaming a column breaks the old version still running; expand, write both and copy in batches, then contract. |
| 82 | Schema Versioning | [082-schema-versioning.mp4](082-schema-versioning/082-schema-versioning.mp4) | started_at changed from text to a number and old orders show NaN; new names, version stamps, convert on read. |
| 83 | Disaster Recovery | [083-disaster-recovery.mp4](083-disaster-recovery/083-disaster-recovery.mp4) | The machine dies and the rebuild stalls on keys that lived only on its disk; targets, runbook, off-machine inputs, a drill. |
| 84 | Backups | [084-backups.mp4](084-backups/084-backups.mp4) | A year of "success" and a backup that won't open; 3-2-1, and an automatic test restore. |
| 85 | Failover | [085-failover.mp4](085-failover/085-failover.mp4) | A cable blip promotes the standby while the main is alive; a lease means takeover only once the old main can't act. |
| 86 | Multi-Region Deployment | [086-multi-region-deployment.mp4](086-multi-region-deployment/086-multi-region-deployment.mp4) | Virginia fails and orders in transit are lost; the copy delay is your data loss, and merge two-region edits. |
| 87 | Chaos Engineering | [087-chaos-engineering.mp4](087-chaos-engineering/087-chaos-engineering.mp4) | An untried fallback takes the whole shop down on Black Friday; break it on purpose, on 5%, with an off switch. |
| 88 | Cost Optimization | [088-cost-optimization.mp4](088-cost-optimization/088-cost-optimization.mp4) | A doubled bill with no detail; tag every cost by step, cut work that produces nothing (31% of reviews). |
| 89 | Cold Starts | [089-cold-starts.mp4](089-cold-starts/089-cold-starts.mp4) | The first visitor waits nine seconds while a sleeping app loads everything; wake up light, or stay warm. |
| 90 | Serverless Limits | [090-serverless-limits.mp4](090-serverless-limits/090-serverless-limits.mp4) | A 20-minute export cut at 15, again and again; split into checkpointed steps that pick up where they left off. |
| 91 | Latency | [091-latency.mp4](091-latency/091-latency.mp4) | An outage makes the average look faster because errors are quick; split good from bad, cut the slowest trip. |
| 92 | Throughput | [092-throughput.mp4](092-throughput/092-throughput.mp4) | At 1.5x capacity the server is 100% busy and 5% useful; turn extras away at the door. |
| 93 | P99 Latency | [093-p99-latency.mp4](093-p99-latency/093-p99-latency.mp4) | A wait-your-turn load test says 1 ms while users wait 900 ms in a freeze; measure like users arrive. |
| 94 | Tail Latency | [094-tail-latency.mp4](094-tail-latency/094-tail-latency.mp4) | A page waiting on 100 services is slow most of the time; a backup copy of late requests cuts the tail. |
| 95 | Network Partitions | [095-network-partitions.mp4](095-network-partitions/095-network-partitions.mp4) | The reply is lost, the order marked failed, the parcel ships anyway; on silence, look it up before retrying. |
| 96 | Clock Skew | [096-clock-skew.mp4](096-clock-skew/096-clock-skew.mp4) | A clock correction makes a 20-minute wait time out instantly; time waits with a steady clock. |
| 97 | DNS | [097-dns.mp4](097-dns/097-dns.mp4) | An early "not found" is cached for 30 minutes after the record exists; lower the timer before any change. |
| 98 | TCP vs UDP | [098-tcp-vs-udp.mp4](098-tcp-vs-udp/098-tcp-vs-udp.mp4) | Three TCP messages arrive glued together and UDP loses some; frame the stream, use datagrams only where loss is fine. |
| 99 | HTTP/2 & HTTP/3 | [099-http2-http3.mp4](099-http2-http3/099-http2-http3.mp4) | One lost piece freezes three photos on one HTTP/2 pipe; HTTP/3 gives each its own lane. |
| 100 | gRPC | [100-grpc.mp4](100-grpc/100-grpc.mp4) | A reused field number makes old clients show garbage names; add new numbers, reserve retired ones. |
| 101 | Webhooks | [101-webhooks.mp4](101-webhooks/101-webhooks.mp4) | A stranger posts "order paid" to a public webhook; check genuine, fresh and new, reply fast, work after. |
| 102 | API Versioning | [102-api-versioning.mp4](102-api-versioning/102-api-versioning.mp4) | Renaming price to amount breaks four clients at once; add instead, v2 for breaking changes, announce retirement. |
| 103 | Semantic Versioning | [103-semantic-versioning.mp4](103-semantic-versioning/103-semantic-versioning.mp4) | A fresh install jumps a library from 0.47 to 1.9 and the app won't start; major.minor.patch, and a lock file. |
| 104 | Infrastructure as Code | [104-infrastructure-as-code.mp4](104-infrastructure-as-code/104-infrastructure-as-code.mp4) | A hand-built server nobody can rebuild, a script that duplicates on rerun; describe the end state instead. |
| 105 | Terraform | [105-terraform.mp4](105-terraform/105-terraform.mp4) | Two simultaneous applies and the state forgets the firewall; lock the state, read the plan. |
| 106 | Helm Charts | [106-helm-charts.mp4](106-helm-charts/106-helm-charts.mp4) | Two spaces of indentation drop the labels and traffic stops; render and lint before installing. |
| 107 | Build Caching | [107-build-caching.mp4](107-build-caching/107-build-caching.mp4) | A date-keyed cache reuses last week's build and the bug survives; key on a fingerprint of the contents. |
| 108 | Dependency Hell | [108-dependency-hell.mp4](108-dependency-hell/108-dependency-hell.mp4) | Two libraries need different versions of one package and nothing installs; lock the whole tree, separate environments. |
| 109 | Production Incidents | [109-production-incidents.mp4](109-production-incidents/109-production-incidents.mp4) | The same bug costs 245, 67 or 7 minutes; detect fast, stop the harm first, then find the cause. |
| 110 | On-Call | [110-on-call.mp4](110-on-call/110-on-call.mp4) | Eight false pages a night and the real one waits 29 minutes; page only what users feel, escalate, runbooks. |
| 111 | Postmortems | [111-postmortems.mp4](111-postmortems/111-postmortems.mp4) | The same outage three times after "be more careful"; blameless reviews with owned, finished fixes. |

Also included: [skills/systems-diagnosis/](skills/systems-diagnosis/), a Claude skill that turns these topics into a
debugging aid. Describe a symptom ("fails only in CI", "the timeout fired but the container kept running") and it points
to the chapter that explains it, with first checks, the known failure modes, and the video to watch. Copy the folder into
`~/.claude/skills/` (or a project's `.claude/skills/`) to use it.

## On the web

[samsonschirmer.com/works/mastering-systems](https://samsonschirmer.com/works/mastering-systems) plays every video
with a table of contents in 16 chapters and an agent that answers questions from the narrations. Its data lives in
[`web/`](web/):

- `web/chapters.json`: which video goes in which chapter (every video exactly once).
- `web/catalog.json`: built by `python3 web/build_catalog.py` from the READMEs and every `script.json`: titles,
  stories, closing takeaways, lengths and full narrations. Run `git lfs pull` first so the lengths can be read.
- `web/posters/`: each video's closing frame, from `python3 web/build_catalog.py --posters`.

The site streams the videos from this repo's Git LFS copies, so heavy traffic counts against the account's
LFS bandwidth.

## Layout

- `engine/sketch.py`: the shared engine (style, props, narration, mixing, encoding). `engine/fonts/`, `engine/sfx/`.
- `NNN-slug/script.json`: the narration (phrases are cues), sound effects, and the closing line.
- `NNN-slug/video.py`: that video's board, drawn as a function of time.
- `NNN-slug/voice/`: the narration clips, cached by text (local Kokoro, voice `af_heart`).
- `NNN-slug/NNN-slug.mp4`: the render.

## Render

```bash
~/.cache/hf-tts/bin/python 002-caching/video.py
```

`--stills 5,22` writes review frames and a contact sheet to `NNN-slug/stills/` instead. The interpreter at
`~/.cache/hf-tts` has skia-python, numpy, kokoro-onnx and soundfile; FFmpeg comes from Homebrew.
