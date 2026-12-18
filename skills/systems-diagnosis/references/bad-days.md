# When things go wrong

Backups, failover, drills, and learning from the outage.

## First checks
- Stabilise first: roll back or stop the bleeding, then diagnose. Write down the timeline as you go.
- Check when the last backup was taken and whether a restore has ever been tested.
- For failover: confirm which node is primary now and whether anything still writes to the old one.

## Topics

### 83. Disaster Recovery
Video: [083-disaster-recovery.mp4](../../../083-disaster-recovery/083-disaster-recovery.mp4) · Card: [083-disaster-recovery.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/083-disaster-recovery.md)

**How it fails (symptom → cause)**
- **Untested plan, unknown RTO:** a step needs an input (a secret, a key, a credential) that was never backed up or documented, so recovery stalls on improvisation (proof: the factory's rebuild is runbooked except for the un-backed-up secrets).
- **RPO/RTO unmet by the chosen strategy:** backups are too old (RPO miss) or restoring the volume takes far longer than the outage budget (RTO miss).
- **Backups present but unrestorable:** the DR copy cannot actually be restored (084-backups.md).
- **Dependencies forgotten:** the data is recovered but a credential, DNS record, certificate or external integration needed to bring the service up is not (097-dns.md, 071-tls.md).
- **DR environment drifts:** a standby that was never kept in sync with production fails over into a stale or incompatible state (104-infrastructure-as-code.md).
- **Plan exists only in one person's head:** the one who knows how to recover is unavailable during the disaster.

**What to look for in the code**
- Is every input the rebuild needs recoverable from somewhere off the lost machine? Look for: a required secret, key, credential or state exists only on the machine that the disaster destroys, with no off-machine copy.
- Is the recovery procedure written down and runnable by someone else? Look for: the rebuild steps live only in memory or are out of date, so RTO depends on improvisation.
- Does the DR strategy meet the stated RPO/RTO? Look for: backup frequency or restore speed cannot meet the data-loss and downtime targets the system actually requires.
- Is the DR tier proportionate to the stakes? Look for: it builds warm standby / multi-site for a system that tolerates a slow rebuild (over-engineering), or leaves a business-critical system with only an untested backup (under-engineering).

### 84. Backups
Video: [084-backups.mp4](../../../084-backups/084-backups.mp4) · Card: [084-backups.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/084-backups.md)

**How it fails (symptom → cause)**
- **Never restore-tested:** the backup job succeeds for months, and the archive turns out unrestorable exactly when it is needed (proof: "file exists" passes, the test-restore fails).
- **No off-site / single copy:** the backup is on the same disk or machine as the data, so the failure that loses the data loses the backup too (not 3-2-1).
- **Corruption backed up silently:** a slow data corruption is captured into every backup, and short retention means every good copy has aged out before the corruption is noticed.
- **RPO too loose:** backups are too infrequent, so a loss discards more recent work than the business can tolerate.
- **RTO not met:** the backup exists but restoring it takes far longer than the outage budget (a huge cold archive, a manual process).
- **Secrets/keys not recoverable:** data is backed up but the key to decrypt it, or a credential needed to stand the service back up, is not — so the restore cannot complete (067-secrets-management.md).

**What to look for in the code**
- Is the restore tested, not just the backup? Look for: success is judged by the backup job completing or the archive existing, with no periodic test-restore comparing against the source.
- Is there an off-site / independent copy of irreplaceable data? Look for: the only copy (or the only backup) shares the failure domain of the data (same disk, host, account).
- Do backup frequency and restore speed meet stated RPO/RTO? Look for: the interval loses more than the acceptable data, or restoring it would exceed the outage budget.
- Is effort matched to what actually needs backing up? Look for: it backs up data already durable elsewhere or trivially regenerable (over-engineering), or omits the one irreplaceable thing because the system is small (under-engineering).

### 85. Failover
Video: [085-failover.mp4](../../../085-failover/085-failover.mp4) · Card: [085-failover.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/085-failover.md)

**How it fails (symptom → cause)**
- **Split-brain on a partition:** the standby promotes because it cannot reach a primary that is actually alive, so two primaries diverge (proof: naive failover split-brains on a partition; fencing does not).
- **No fencing / weak quorum:** promotion has no mechanism to guarantee the old primary stepped down, so even a brief blip can double-promote.
- **Flapping:** an over-sensitive health check fails over and back repeatedly on transient blips, each switch disrupting service (057-liveness-readiness-probes.md: tune thresholds).
- **Stale or lagging standby:** the standby is promoted but was behind on replication, losing recent writes (RPO miss — 032-replication.md, 084-backups.md).
- **Failover never drilled:** the standby or the promotion path is broken and nobody knows until the real failure (083: untested recovery has unknown behaviour).
- **Clients don't follow the switch:** DNS TTLs or cached connections keep sending traffic to the dead primary after promotion (097-dns.md: lower TTL before a planned switch).

**What to look for in the code**
- Is promotion fenced against split-brain? Look for: a standby can promote on unreachability alone, with no lease, quorum or fencing guaranteeing the old primary has stepped down.
- Is the health check tuned against flapping? Look for: a single transient failure triggers promotion, or there is no hysteresis/cooldown, so the system can flap.
- Is the standby fresh enough to meet RPO on promotion? Look for: replication lag can exceed the acceptable data loss and promotion proceeds anyway.
- Is failover justified over recovery-in-place? Look for: there is no standby to switch to, or a restart/re-provision meets the downtime budget — adding a second node plus fencing where a restart would do is complexity (and new split-brain risk) for little gain. · tripwire

### 87. Chaos Engineering
Video: [087-chaos-engineering.mp4](../../../087-chaos-engineering/087-chaos-engineering.mp4) · Card: [087-chaos-engineering.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/087-chaos-engineering.md)

**How it fails (symptom → cause)**
- **Chaos without a hypothesis:** faults are injected with no defined steady state to measure against, so the run proves nothing — it is just breakage.
- **No blast-radius limit:** the experiment runs against all traffic with no abort, so a found weakness becomes a real, full-scale incident (the thing it was meant to prevent).
- **Testing resilience that was never built:** injecting faults when there is no fallback/retry to exercise just confirms the obvious outage; chaos verifies safeguards, it does not substitute for them.
- **Unmonitored experiment:** without the metrics to see the steady state, you cannot tell whether the hypothesis held, and cannot abort in time (058-monitoring.md).
- **Run in an environment unlike production:** faults injected only in a toy environment miss the real interactions, giving false confidence.
- **No follow-through:** a weakness is found and not fixed (turned into a tracked action item — 111-postmortems.md).

**What to look for in the code**
- Does a fault-injection test assert a defined steady state? Look for: it injects the fault but asserts no measurable healthy-state hypothesis, so a pass proves nothing.
- Is the blast radius bounded and abortable? Look for: it can affect all traffic with no slice limit, no monitoring of the steady state, and no abort — so the experiment can become the incident.
- Does the safeguard being tested actually exist? Look for: there is no fallback/retry/failover for that mode to exercise — build the resilience before testing it.
- Is a chaos platform proportionate here? Look for: the system's failure modes are small and enumerable by reading the code, where a single hand-run hypothesis-plus-fault test would give the same assurance without the platform.

### 109. Production Incidents
Video: [109-production-incidents.mp4](../../../109-production-incidents/109-production-incidents.mp4) · Card: [109-production-incidents.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/109-production-incidents.md)

**How it fails (symptom → cause)**
- **No detection:** nothing alerts, so the incident runs until a human notices by accident — the same bug becomes a far longer incident (proof: 245 min undetected vs 67 detected).
- **Diagnose-first:** the responder chases root cause while users keep suffering, instead of rolling back or failing over to stop impact immediately (proof: 67 min vs 7 min).
- **No clear owner:** several people act without coordination, repeating or undoing each other's changes; no one decides.
- **Severity misjudged:** a real emergency is treated as routine (slow response) or every blip pages everyone (alert fatigue — 062-alerts.md, 110-on-call.md).
- **Mitigation that loses data or masks the cause:** a "fix" that destroys evidence or data, or silences the alert without stopping the harm.
- **No handoff to learning:** the incident is resolved and forgotten, so it recurs (111-postmortems.md, 065-error-budgets.md).

**What to look for in the code**
- Is there automatic detection for this failure mode? Look for: the only way the failure becomes known is a human noticing, with no alert on the signal that would show it (062-alerts.md, 058-monitoring.md).
- Is there a fast mitigation separate from the fix? Look for: the only recovery is a forward fix (diagnose + patch + deploy), with no quick rollback, feature flag, or failover to stop user impact first (055-rollbacks.md, 051-feature-flags.md).
- Does mitigation preserve data and evidence? Look for: the mitigation can destroy data or erase the signals a postmortem would need.
- Is the incident process proportionate? Look for: it imposes formal IC roles, severity taxonomies or a status page on a single-operator/no-external-user system, where automatic detection and a mitigation path are the parts that actually pay off.

### 110. On-Call
Video: [110-on-call.mp4](../../../110-on-call/110-on-call.mp4) · Card: [110-on-call.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/110-on-call.md)

**How it fails (symptom → cause)**
- **Alert fatigue / cry-wolf:** noisy, low-precision paging trains the responder to ignore pages, so the real one is slow or missed, and the volume burns the person out (proof: 2% precision, 9 pages/shift, ~29 min to ack the real page vs 2 min when tuned).
- **Unsustainable load:** too many pages per shift (or too few people in the rotation) means no time to handle each properly, and cascading fatigue (058-monitoring.md, 062-alerts.md).
- **No escalation path:** the primary misses a page and nothing re-routes it, so a real incident sits unacknowledged.
- **Non-actionable pages:** alerts that need no human action (a transient blip, an informational event) page anyway, diluting signal.
- **No runbook or authority:** the responder is paged but lacks the documented steps or the access to mitigate, so time is lost figuring out what to do (109: mitigate-first needs a known lever).
- **Paging on causes, not symptoms:** alerting on every internal cause produces many pages for one user-visible problem; page on the symptom (SLO/user impact) instead.

**What to look for in the code**
- Is a new alert actionable and symptom-level? Look for: a human cannot act on it immediately, or it fires on an internal cause rather than user-visible impact — it belongs in a ticket or dashboard, not the pager (062-alerts.md).
- Could this change raise page volume past a sustainable rate? Look for: a single underlying problem can emit many pages (no grouping/dedup/rate-limit), risking fatigue.
- Is there an escalation path if the page is unacknowledged? Look for: a missed page has no secondary/timeout escalation, so a real incident can sit unanswered.
- Is an on-call rotation proportionate here? Look for: it builds a rotation and escalation tiers for a single-operator or no-external-user system, where actionable-alert hygiene is the part that pays off.

### 111. Postmortems
Video: [111-postmortems.mp4](../../../111-postmortems/111-postmortems.mp4) · Card: [111-postmortems.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/111-postmortems.md)

**How it fails (symptom → cause)**
- **No action items, or untracked ones:** the incident is analysed and written up, but nothing changes, so the same fault recurs (proof: 40 vs 8 cumulative incidents when causes are left in place vs removed).
- **Blame instead of cause:** a person is named as the cause, the systemic gap is left, and — because blame makes people hide causes — fewer real faults are removed (proof: the ~30% "blame culture" case keeps most faults live, 32 vs 8).
- **Root cause stops too shallow:** the immediate trigger is fixed but the contributing factors (why the trigger was possible, why it was not caught) are not, so a sibling failure happens next.
- **Action items without owners or deadlines:** everyone agrees they are good; none are done.
- **No criteria for when to write one:** postmortems happen only for the most dramatic incidents, so smaller recurring faults are never addressed.
- **Written for blame-avoidance, not learning:** the document is defensive and vague, so the real timeline and decisions are lost.

**What to look for in the code**
- Does the fix address the root cause, not just the trigger? Look for: it patches the immediate symptom while the contributing factor that allowed it remains (010-circuit-breakers.md-style band-aids over a systemic gap).
- Is there a tracked, owned action item, not just an explanation? Look for: the outcome is a write-up with no concrete, owned change recorded somewhere it will be done.
- Is a recurring or near-miss failure captured for follow-up? Look for: the workaround ships with nothing recording the underlying fault to fix, so it silently recurs.
- Is the postmortem process proportionate? Look for: it imposes heavyweight ceremony on a single-operator system where a recorded failure-and-fix list already captures the learning.
