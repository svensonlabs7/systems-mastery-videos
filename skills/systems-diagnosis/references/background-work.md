# Background work

Queues, events and jobs that run when nobody is watching.

## First checks
- List jobs by status and age; look for ones stuck in running, and for failures that vanished instead of landing somewhere visible.
- Check delivery semantics: can a message or webhook arrive twice, out of order, or after the thing it refers to changed?
- For cron: confirm the job ran (its own log line with a timestamp), in which timezone, and what happens if two runs overlap.

## Topics

### 15. Message Queues
Video: [015-message-queues.mp4](../../../015-message-queues/015-message-queues.mp4) · Card: [015-message-queues.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/015-message-queues.md)

**How it fails (symptom → cause)**
- **Acknowledged on delivery:** the message is removed before it is processed → a consumer crash loses it (at-most-once by accident).
- **In-memory only:** the queue lives in process memory → a restart, crash or deploy drops everything waiting.
- **Visibility timeout shorter than the work:** a slow consumer's message reappears and a second consumer processes it too → duplicate side effects.
- **Non-idempotent consumer on an at-least-once queue:** a redelivery charges twice, sends twice, opens two PRs.
- **Poison message:** one message that always fails is redelivered forever and blocks or burns the consumer, unless a DLQ catches it.
- **Unbounded queue:** producers outrun consumers with no backpressure → latency grows without limit and memory fills (044-backpressure.md).

**What to look for in the code**
- Is a message removed only after it is processed? Look for: the message or job is deleted, marked done or acknowledged before its processing has finished.
- Does waiting work survive a restart? Look for: work acknowledged to the producer lives only in memory, or the recovery it adds or changes discards accepted work that never started.
- Is redelivery safe? Look for: processing the same message twice repeats a side effect (a payment, a push, a PR) with no idempotency key or check.
- Is processing time bounded below the redelivery timeout? Look for: the work can outlast the timeout with no heartbeat or extension.
- Does a failing message stop circulating? Look for: there is no maximum receive count or DLQ.
- Is a broker justified? Look for: one process produces and consumes, and a durable record plus an in-process worker would do.

### 16. Pub/Sub
Video: [016-pub-sub.mp4](../../../016-pub-sub/016-pub-sub.mp4) · Card: [016-pub-sub.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/016-pub-sub.md)

**How it fails (symptom → cause)**
- **Fire-and-forget for data that matters:** a subscriber disconnected during a deploy or a blip misses events → its view is wrong until something else corrects it.
- **Edge-triggered state with no reconciliation:** a missed "completed" event leaves the watcher on "pending" forever.
- **Duplicates on catch-up:** durable delivery is at-least-once → a subscriber that is not idempotent applies an event twice.
- **Subscription created late:** events published before the subscription existed are not delivered.
- **Slow subscriber:** with push fan-out, one slow consumer backs up or drops. With a durable log, its lag grows until retention expires and it loses data anyway.
- **Hidden coupling:** "decoupled" consumers depend on an event's shape with no contract (082-schema-versioning.md).

**What to look for in the code**
- Can a subscriber miss an event that matters? Look for: delivery is at-most-once (fire-and-forget, a webhook without redelivery) for an event whose loss leaves state wrong, and there is no durable log or reconciliation.
- Is state rebuilt from current truth, not only from events? Look for: a missed or out-of-order event leaves the state wrong, with no periodic poll or reconcile against the source.
- Are subscribers idempotent? Look for: a redelivered event repeats a side effect.
- Is the event's shape a contract? Look for: it renames or retypes a field consumers read (see 102-api-versioning.md).
- Is push justified over polling? Look for: there are few readers, polling latency is acceptable, and the change adds a public endpoint or broker without a reconciliation path.

### 17. Event-Driven Architecture
Video: [017-event-driven-architecture.mp4](../../../017-event-driven-architecture/017-event-driven-architecture.mp4) · Card: [017-event-driven-architecture.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/017-event-driven-architecture.md)

**How it fails (symptom → cause)**
- **Invisible, broken flow:** in a choreography, one subscription is misspelled, removed or never deployed → the process silently stops halfway, and no component reports an error.
- **Dual write:** state is committed but its event is not (or the reverse) → downstream views disagree with the source of truth.
- **Event treated as truth when it is best-effort:** a reader builds decisions on an audit log that is allowed to drop entries.
- **Event storms and cycles:** components react to each other's events in a loop.
- **Replay breaks:** in event sourcing, old events no longer fit the code that replays them, or their effects depended on external calls that cannot be repeated.
- **Duplicated state drifts:** copies carried by events diverge when an event is missed (016-pub-sub.md).

**What to look for in the code**
- Is the flow owned and visible? Look for: no component owns the end-to-end flow, and a missing or misnamed subscription would stop it silently, with no timeout, monitor or orchestrator noticing.
- Are state and its event written atomically? Look for: they are two independent writes, and a crash between them leaves consumers acting on a state that did not happen (or missing one that did), with no outbox or reconciliation.
- Do readers rely only on what is guaranteed? Look for: the stream is best-effort (writes may fail silently) and the decision does not fall back to the source of truth.
- Can event reactions loop? Look for: its output can trigger itself directly or through another handler, with no stop condition.
- Is event sourcing or CQRS justified? Look for: a state record plus an append-only audit log meets the need.

### 18. Distributed Transactions
Video: [018-distributed-transactions.mp4](../../../018-distributed-transactions/018-distributed-transactions.mp4) · Card: [018-distributed-transactions.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/018-distributed-transactions.md)

**How it fails (symptom → cause)**
- **Two independent commits:** the first commits, and the process dies before the second → a debit without the credit, or a record without its side effect (proof A).
- **Coordinator dies after prepare:** participants hold locks with no decision → writes to those rows block or time out until recovery (proof C).
- **Heuristic decisions:** an operator or timeout forces one participant to commit and another to roll back → the atomicity the protocol promised is broken anyway.
- **External side effects inside the "transaction":** an email or API call made before the commit cannot be rolled back.
- **Ambiguous outcome of the last step:** the commit is sent and the reply lost → the caller does not know which state it is in (095-network-partitions.md).
- **Long transactions spanning remote calls:** locks are held across network latency → contention and deadlocks.

**What to look for in the code**
- Can a crash between two writes to different stores leave a broken invariant? Look for: a crash after the first write and before the last leaves a state that nothing detects and repairs (no single transaction, outbox, saga compensation or reconciliation).
- Are external side effects ordered after the local commit? Look for: the side effect happens before the local commit and cannot be undone if the commit fails.
- Is every prepared or in-doubt state resolved by something? Look for: nothing (a transaction manager, a recovery job, a timeout with a defined decision) resolves participants left prepared by a dead coordinator.
- Are locks held across remote calls? Look for: the call's latency or failure keeps rows locked, with no timeout.
- Is a distributed transaction needed at all? Look for: the invariant can live in one store, or be kept by a saga, outbox or idempotent reconciliation.

### 19. Saga Pattern
Video: [019-saga-pattern.mp4](../../../019-saga-pattern/019-saga-pattern.mp4) · Card: [019-saga-pattern.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/019-saga-pattern.md)

**How it fails (symptom → cause)**
- **No durable saga log:** the coordinator crashes mid-saga → completed steps are orphaned (reservations held, cards charged), and recovery cannot know what to compensate (proof B).
- **Compensation not retried, or not idempotent:** a transient failure in the undo leaves a half-compensated state, or a retried undo refunds twice.
- **Dirty reads of intermediate state:** another process sees a step's result as final and acts on it (emails a confirmation) before it is compensated (proof C).
- **Irreversible step in the middle:** a step that cannot be compensated runs before a step that can fail → the saga cannot roll back.
- **Compensation that restores old values:** "set seats back to 5" instead of "release one seat" overwrites other transactions' changes made in between.
- **Choreography sprawl:** with many steps reacting to events, nobody can see where a saga is stuck.

**What to look for in the code**
- Does every step that can be followed by a failure have a compensation? Look for: a step that can be followed by a failing step has no compensating action, and is not explicitly left for human or forward recovery.
- Is saga progress durable before the next step runs? Look for: completed steps are recorded only in memory, so a crash loses what needs compensating or resuming.
- Are compensations retried and idempotent? Look for: a transient failure aborts the compensation, or running it twice repeats the effect (a double refund).
- Can others act on a step's result before the saga finishes? Look for: the state looks final (`CONFIRMED`) during the saga, with no semantic lock or pending status.
- Are irreversible steps last? Look for: a step that cannot be undone (an email, a payout, a merge, a publish) runs before steps that can still fail.

### 20. Dead Letter Queues
Video: [020-dead-letter-queues.mp4](../../../020-dead-letter-queues/020-dead-letter-queues.mp4) · Card: [020-dead-letter-queues.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/020-dead-letter-queues.md)

**How it fails (symptom → cause)**
- **No DLQ, infinite redelivery:** a poison message is redelivered forever → in a FIFO queue nothing behind it is processed, and in any queue it burns capacity.
- **Crash-loop on restart:** a job that crashes the worker is requeued on restart → the worker crashes again, forever.
- **Silent DLQ:** messages land in the DLQ and no one is told → the work is lost in practice, though not on disk.
- **Alarm overwritten:** the failure signal is a "latest status" field → the next success overwrites it, and the failure is never seen.
- **Threshold of 1:** one transient blip sends good work to the DLQ.
- **DLQ retention shorter than the source:** dead messages expire before anyone looks.
- **Redrive without a fix:** the same messages fail again and return to the DLQ, taking capacity again on the way.

**What to look for in the code**
- Does automatic retry of queued work end somewhere? Look for: there is no attempt limit after which the item is parked with its error.
- Is a parked item kept with enough to act on? Look for: the item's input, failure reason and attempt count are not all kept, at least as long as the original work is.
- Does a dead item raise a signal that the next success cannot erase? Look for: the only signal is a "latest status" field that a later success overwrites, with no count of unresolved dead items and no alert.
- Can a restart requeue the job that crashed it? Look for: in-flight work is requeued automatically with no attempt count, so a crashing job crash-loops the service.
- Is there a way to redrive? Look for: the only way to retry a dead item is to rebuild it by hand from logs.

### 21. Cron Jobs
Video: [021-cron-jobs.mp4](../../../021-cron-jobs/021-cron-jobs.mp4) · Card: [021-cron-jobs.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/021-cron-jobs.md)

**How it fails (symptom → cause)**
- **Overlapping runs:** a job takes longer than its interval → two copies race on the same data, losing updates or doing the work twice.
- **Silent non-run:** the scheduler, host or job is down, or the job exits early → nothing alerts, because only failures were monitored.
- **Local-time schedule across daylight saving:** a 02:30 job meets a day with no 02:30, and a 01:30 job meets a day with two → it runs late, never, or twice.
- **Thundering herd at :00:** many jobs (or many hosts) fire at the same minute → load spikes.
- **Not idempotent:** the scheduler's occasional duplicate, or a manual re-run, repeats a side effect.
- **Unbounded run:** a stuck job holds its lock forever, and every later run skips.

**What to look for in the code**
- Can two runs of the job overlap? Look for: a run can outlast the interval and there is no lock, skip-if-running policy (`Forbid`) or single-runner guarantee.
- Is the job idempotent and bounded? Look for: a duplicate or repeated run repeats a side effect, or the run has no timeout.
- Is the schedule in UTC? Look for: it is in a local zone that observes daylight saving, at a time inside the transition window, with no explicit time zone.
- Would a missed run be noticed? Look for: nothing alerts when it has not succeeded within its expected interval.
- Is a schedule the right trigger? Look for: an existing event (a run finishing, a startup, a request) already marks when the work is needed, and polling on a timer only adds delay and load.

### 101. Webhooks
Video: [101-webhooks.mp4](../../../101-webhooks/101-webhooks.mp4) · Card: [101-webhooks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/101-webhooks.md)

**How it fails (symptom → cause)**
- **Unsigned or wrongly verified:** no signature, a signature over a re-serialized body instead of the raw bytes, or a `==` comparison → forged requests start work, or timing leaks the signature.
- **No freshness:** a captured request is replayed days later → the work runs again.
- **No delivery id:** the sender retries after a timeout → the event is processed twice (see 014-idempotency.md).
- **Slow response:** the receiver does the work before answering → the sender times out and retries, and duplicates pile up.
- **Unbounded payload:** a huge body is accepted → memory spikes, or it fails later somewhere the error is confusing (argv limits, database column sizes).
- **Rotation outage:** changing the secret breaks every in-flight sender, because the receiver accepts only one secret.

**What to look for in the code**
- Is every inbound webhook verified? Look for: it acts before checking an HMAC (or asymmetric) signature over the raw body with a constant-time compare.
- Is it fresh and new? Look for: there is no signed-timestamp tolerance, or no memory of seen deliveries for at least that tolerance.
- Does a retry of the same event act once? Look for: a sender retry (same event, new attempt) can start the work twice (see 014-idempotency.md).
- Does it answer fast and work in the background? Look for: slow work (builds, external calls, LLM calls) runs before the 2xx is returned.
- Is the payload bounded at the door? Look for: body size or field lengths are unbounded, so oversized input is accepted and fails later.
- Can the secret rotate without an outage? Look for: only one secret can be valid at a time.
