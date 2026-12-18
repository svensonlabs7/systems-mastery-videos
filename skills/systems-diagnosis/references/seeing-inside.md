# Seeing inside

Monitoring, logs, traces, and promises you can measure.

## First checks
- Can you answer when, which request, and which version from the logs alone? If not, fix that first: timestamps, a request or run id, the commit.
- Check that the failure shows up in a metric or alert at all; a dashboard that stayed green during the incident is a finding in itself.
- Follow one request end to end with its id across services or processes.

## Topics

### 58. Monitoring
Video: [058-monitoring.mp4](../../../058-monitoring/058-monitoring.mp4) · Card: [058-monitoring.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/058-monitoring.md)

**How it fails (symptom → cause)**
- **Nobody watching:** a dashboard exists, but only shows a problem when someone opens it → outages last until a user complains.
- **Probe answered by the wrong layer:** a CDN, auth gateway or cache answers the probe without touching the origin → the probe stays green while the origin is dead.
- **White-box only:** the process stamps "alive" while the tunnel, DNS or certificate in front of it is broken → users fail and nothing notices.
- **Black-box only:** the probe sees an outage but nothing explains it.
- **Monitoring that never fires:** a rule or probe was misconfigured from day one, and nobody tested it.
- **The watcher has no path:** the signal exists but is not reachable from where the watcher runs.

**What to look for in the code**
- Does a new service have both a black-box probe and a white-box signal, read by something that alerts? Look for: its health is visible only on a dashboard or in local files that nothing polls. A route added to an already-watched service needs no new probe.
- Does the probe reach the origin? Look for: the probe can be answered by the edge or auth layer without touching the origin (it must authenticate, or check a response only the origin produces).
- Can the watcher reach the signal? Look for: the tunnel, proxy or firewall does not route it to where the watcher runs.
- Has the monitoring been seen to fire? Look for: there is no test or recorded drill showing it fires on the failure it targets.

### 59. Logging
Video: [059-logging.mp4](../../../059-logging/059-logging.mp4) · Card: [059-logging.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/059-logging.md)

**How it fails (symptom → cause)**
- **No timestamps:** "when did this request arrive?" cannot be answered → no incident timeline, and no way to correlate with other systems.
- **No correlation ID:** events of one request or run are interleaved with others → no way to follow a single failure.
- **Log injection:** a newline in an untrusted field writes a forged entry ("Run … completed") into a plain-text log.
- **Secrets in logs:** a token in a debug line or exception message → anyone with log access has it.
- **Unbounded growth:** no rotation → the disk fills and the service fails. Or a hard cap that stops writing → the newest, most relevant events are the ones dropped.
- **Logging what you should not keep:** IPs, emails or payloads kept forever, with no use and a retention liability.

**What to look for in the code**
- Does every new log line carry a timestamp and an ID for its unit of work? Look for: lines have no timestamp, or events about a request or run do not include its ID.
- Is untrusted data logged in a structured or encoded form? Look for: untrusted text goes into a plain-text log line without encoding newlines and delimiters.
- Are secrets kept out of logs? Look for: a token, password, signature, session ID or full `Authorization` header can be written.
- Is log size bounded without losing the newest events? Look for: there is no rotation or retention, or the bound drops new entries instead of old ones.

### 60. Distributed Tracing
Video: [060-distributed-tracing.mp4](../../../060-distributed-tracing/060-distributed-tracing.mp4) · Card: [060-distributed-tracing.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/060-distributed-tracing.md)

**How it fails (symptom → cause)**
- **No shared ID:** logs from the API, the worker and CI cannot be joined → every investigation is guesswork by timestamp.
- **Context dropped at one hop:** one component does not forward the ID or header → the trace breaks into unconnected pieces.
- **One giant span:** the slowest stage is a single opaque span → you know where the time went, but not why.
- **Clocks disagree:** spans from different machines are compared on skewed clocks → children appear to start before their parents (see 096-clock-skew.md).
- **Tracing everything at full volume:** cost and noise explode, so sample.
- **Tracing as a substitute for logs and metrics:** traces show one path. Rates and outliers still need metrics.

**What to look for in the code**
- Does the operation's ID reach every record it produces? Look for: the new component's logs, events or outputs cannot be joined back to the operation's ID.
- Is the ID propagated across process and network boundaries? Look for: the call carries no trace or correlation ID (header, argument, commit or PR metadata) when one exists upstream.
- Is a dominant stage broken into spans when its time needs explaining? Look for: it is optimised without any timing of its sub-steps.
- Is new tracing infrastructure justified by the number of services? Look for: the operation crosses only a few components that a correlation ID already joins.

### 61. Metrics
Video: [061-metrics.mp4](../../../061-metrics/061-metrics.mp4) · Card: [061-metrics.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/061-metrics.md)

**How it fails (symptom → cause)**
- **Measuring the wrong resource:** CPU and memory are graphed while the real limit (an API quota, a plan's usage cap, a queue's slots) is invisible.
- **Inferring counts from text:** a metric computed by grepping logs counts every mention, including tests, prompts and documentation, so the number is wrong without anyone noticing.
- **Averages only:** a mean latency hides the slow tail that users feel (see 093-p99-latency.md).
- **No zero:** a series that appears only after its first event breaks dashboards and alerts that expect it.
- **Cardinality explosion:** a label per user, URL or run ID creates millions of series and takes the metrics system down.
- **Errors without a denominator:** "12 failures" means nothing without "out of how many".

**What to look for in the code**
- Does the new unit of work emit its golden signals? Look for: nothing records its count, its failures (with the total) and its duration. A read-only route on an already-instrumented service does not need its own signals.
- Is the binding resource measured? Look for: hitting or waiting on that limit emits no event, counter or gauge.
- Is the metric emitted where the event happens? Look for: it is derived by text search over free-form logs instead of a structured event or counter.
- Is label cardinality bounded? Look for: a label takes unbounded values (user ID, run ID, URL, free text).

### 62. Alerts
Video: [062-alerts.mp4](../../../062-alerts/062-alerts.mp4) · Card: [062-alerts.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/062-alerts.md)

**How it fails (symptom → cause)**
- **Alert on every failure:** routine failures page constantly → people learn to ignore pages, and miss the real one.
- **Rate rules at low traffic:** too few events → false pages from one bad run, or a day before a real incident is confirmed.
- **Only event-based rules:** the service dies, emits no events, and nothing fires.
- **Cause-based pages:** CPU or disk thresholds page when users are fine, and stay silent when users are not.
- **Alert with nowhere to go:** the condition is detected and written to a file or a dashboard no one has open.
- **Slow reset:** the alert keeps firing after recovery, so people stop trusting it.

**What to look for in the code**
- Is there a staleness alert for the service being down? Look for: only failure events can alert, so a dead or hung process produces no alert.
- Does the alert reach a person? Look for: it only writes a file, sets a status field, or changes a dashboard, with no notification channel.
- Does the rule fit the traffic? Look for: expected events per window are too few for the threshold to separate an incident from normal failures (for example, a percentage over one hour at a few events a day).
- Is it a symptom, and actionable? Look for: it pages on a cause with no user impact, or has no action a responder could take.

### 63. SLOs
Video: [063-slos.mp4](../../../063-slos/063-slos.mp4) · Card: [063-slos.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/063-slos.md)

**How it fails (symptom → cause)**
- **Aiming for 100%:** any failure breaches it → it is ignored, or all effort goes to reliability users cannot perceive.
- **Copying current performance:** today's lucky number becomes a commitment the design cannot keep.
- **Too few events in the window:** a monthly SLO over a few dozen events flips between "met" and "missed" by chance → decisions are made on noise.
- **Nines with no denominator:** "99.9%" over 60 events a month allows 0.06 failures, so one bad run breaks it and the target means nothing.
- **Too many SLOs:** none of them changes a decision.
- **SLO without an SLI:** a target for a number nobody records.

**What to look for in the code**
- Is the target below 100% and tied to user need? Look for: the target is 100%, or is justified only by current performance.
- Does the window hold enough events for the target? Look for: the expected number of failures allowed per window (events × (1 − target)) is below about 1, or the window's sampling noise is wider than the gap between target and expected performance.
- Does the SLO rest on a recorded SLI? Look for: the SLI it targets is not computed from recorded events (see 064-slis.md).
- Is there a small number of SLOs, each tied to a decision? Look for: an SLO has no stated action when it is missed.

### 64. SLIs
Video: [064-slis.mp4](../../../064-slis/064-slis.mp4) · Card: [064-slis.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/064-slis.md)

**How it fails (symptom → cause)**
- **Measuring what is easy:** "the job exited 0" or "the endpoint returned 200" is counted good while the user got a broken or unshipped result.
- **Measuring at the server:** requests that never arrived, and results nobody used, are invisible.
- **"Valid" undefined:** retries, test traffic, rejected input and human-finished work are counted inconsistently, so the number moves for reasons that are not about reliability.
- **Too many SLIs:** nobody knows which one matters.
- **An SLI no one can compute:** the outcome it needs (merged, reverted, used) is never recorded.

**What to look for in the code**
- Does a new user-facing flow or pipeline have an outcome SLI? Look for: there is no stated good ÷ valid ratio for whether users got the result they asked for.
- Is the SLI measured at the user's outcome, not the server's exit code? Look for: "good" is the service's own success flag while a user-visible outcome (delivered, merged, rendered, used) is available.
- Are valid and good events defined explicitly? Look for: it does not say which events are excluded (tests, rejected input, human takeover) and why.
- Is the data the SLI needs recorded? Look for: the good or valid events are not written anywhere the SLI can be computed from.

### 65. Error Budgets
Video: [065-error-budgets.mp4](../../../065-error-budgets/065-error-budgets.mp4) · Card: [065-error-budgets.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/065-error-budgets.md)

**How it fails (symptom → cause)**
- **No policy:** the budget is spent and nothing changes → the SLO is decoration.
- **Policy written after the breach:** every overrun becomes a negotiation.
- **Budget on an unmeasurable SLO:** a 99% target over a few dozen events makes one failure 1,000%+ of the budget → permanent freeze, so the policy is ignored.
- **Not attributing the spend:** the budget is used up but nobody knows by what → the fix is aimed at the wrong cause.
- **Treated as punishment:** people hide incidents or argue about counting.

**What to look for in the code**
- Does a new SLO come with a written budget policy? Look for: there is no agreed action for when the budget is spent.
- Is the budget large enough to spend? Look for: the budget per window is under about one event, so a single miss exhausts it.
- Are misses attributed to causes? Look for: a miss is recorded without a cause category that lets the spend be grouped.
- When the budget is spent, are features paused for reliability work? Look for: it is not a P0, security or reliability fix, unless the operator has explicitly overridden the policy.

### 66. Observability
Video: [066-observability.mp4](../../../066-observability/066-observability.mp4) · Card: [066-observability.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/066-observability.md)

**How it fails (symptom → cause)**
- **Data types without answers:** logs, metrics and a dashboard exist, but the question in front of you needs a field that was never recorded.
- **Narrow events:** each record carries a message but not the context (run, task, commit, attempt), so nothing can be sliced or joined.
- **The binding resource is invisible:** cost, quota or capacity consumption is not emitted, so there is no warning before the limit hits.
- **Lifecycle not recorded:** resources created per unit of work (containers, temp files, branches) have no start and stop events, so leaks are found only by inspecting the live system.
- **Placeholders that look like data:** a field that is always 0 or "—" passes for a measurement.

**What to look for in the code**
- Can the operators' likely questions be answered from existing telemetry? Look for: a basic question about it (did it succeed, how long, why not, what did it cost) cannot be answered without new code.
- Is the binding resource's consumption emitted per unit of work? Look for: the amount consumed by each unit is not recorded, or is recorded as a constant placeholder.
- Do per-unit resources record their lifecycle? Look for: their creation and cleanup are not recorded against the unit's ID.
- Do events carry the unit's context? Look for: an event lacks the identifiers (run, attempt, commit) needed to join it to the rest.
