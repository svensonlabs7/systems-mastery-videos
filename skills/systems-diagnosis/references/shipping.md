# Shipping safely

From a change on a laptop to every user, with a way back.

## First checks
- Confirm what is actually running: the commit or version the live process reports, versus what was merged.
- Diff the environment where it works and where it fails: runtime and dependency versions, env vars, lockfile, base image.
- For a deploy step that fails right after another: check whether the previous step returns before its effect finishes (async stop, unload or drain).
- Check health and readiness probes: does a probe pass while the app cannot serve, or fail while it can?
- Stale build output: rebuild with the cache off and see if the failure changes.

## Topics

### 6. CI/CD
Video: [006-ci-cd.mp4](../../../006-ci-cd/006-ci-cd.mp4) · Card: [006-ci-cd.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/006-ci-cd.md)

**How it fails (symptom → cause)**
- **Semantic conflict on a stale green:** two PRs each pass against an old base and merge with no textual conflict. Main is now broken, and no check ever ran on that combination.
- **CI is not a clone of production:** CI installs whatever versions are newest that day, on a different Python. Production runs other versions → green CI proves nothing about the code that serves traffic.
- **Unpinned build:** the same commit builds differently on different days → a dependency release breaks CI or production with no code change, and nobody can reproduce the last good build.
- **Merged but not deployed:** CD stops at the merge, and someone must remember to restart → production silently runs old code.
- **Slow or flaky build:** people batch changes, rerun until green, or bypass the gate.
- **Gate editable by the PR:** a PR changes the workflow or the skill that reviews it → it approves itself.

**What to look for in the code**
- Is the change tested on top of the current mainline? Look for: it turns off "require branches to be up to date" (or a merge queue) and puts nothing in its place.
- Does CI run the versions production runs? Look for: the dependency or version it adds or changes is unpinned, or is pinned in CI but not in production (or the reverse).
- Is every new check required, and does it fail closed? Look for: the job is not a required check, or a skipped, crashed or timed-out run can count as passing.
- Can the PR change the gate that reviews it? Look for: the reviewing job runs the PR's own copy of them with access to secrets.
- Does the deploy reach the running process? Look for: the PR does not say how the change is applied to the running service and how to check it took effect.

### 7. Docker
Video: [007-docker.mp4](../../../007-docker/007-docker.mp4) · Card: [007-docker.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/007-docker.md)

**How it fails (symptom → cause)**
- **Cache-busting layer order:** copying fast-changing source *before* the slow dependency-install layer makes every source change rebuild the dependencies from scratch (proof: 2.3 s vs 0.1 s). The fix is to copy the dependency manifest and install first, then copy source.
- **Mutable tags drift:** depending on a tag like `:latest` means the image silently changes under you; two builds get different code. Pin by digest (108-dependency-hell.md).
- **Fat images:** build tools, caches and secrets left in layers bloat the image and leak data — a deleted file in a later layer still exists in the earlier one. Multi-stage builds and `.dockerignore` fix it.
- **Ephemeral writable layer mistaken for storage:** data written inside the container is lost on removal because it was not on a volume.
- **Host/arch assumptions:** an image built for one architecture will not run on another without the right `platform`; mounts and networking differ between Docker Desktop, a VM and native Linux.
- **Treating a container as a security sandbox:** running untrusted code in a plain container trusts the shared kernel; a kernel escape reaches the host (080-ssrf.md: the factory adds a VM and network lockdown precisely because a container alone is not enough).

**What to look for in the code**
- Is the Dockerfile ordered cheapest-stable-first? Look for: fast-changing files are copied before the dependency install, so ordinary changes bust the install cache.
- Are base images and dependencies pinned immutably? Look for: it depends on a mutable tag (`:latest` or a floating tag) where a digest or locked version is needed for reproducibility.
- Is persistent data on a volume, not the container layer? Look for: the data is written to the container's writable layer with no volume/bind mount.
- Is a container relied on as a security boundary for untrusted code? Look for: isolation rests on the container alone, with no stronger boundary (VM, locked-down network, dropped capabilities) for the threat.

### 8. Kubernetes
Video: [008-kubernetes.mp4](../../../008-kubernetes/008-kubernetes.mp4) · Card: [008-kubernetes.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/008-kubernetes.md)

**How it fails (symptom → cause)**
- **Resource limits wrong:** a container with no memory limit (or a too-low one) is OOMKilled or starves neighbours; requests set wrong wreck scheduling and bin-packing.
- **Probes misconfigured:** a liveness probe shorter than real startup kills pods in a crash loop; a readiness probe that never passes takes a service out of rotation (057-liveness-readiness-probes.md).
- **Reconciliation fights manual changes:** someone edits a resource `kubectl edit` or by hand; the controller reverts it to the declared state, so out-of-band fixes vanish (104-infrastructure-as-code.md: drift).
- **etcd/control-plane problems:** etcd is the cluster's source of truth; losing or corrupting it, or losing quorum, breaks the whole cluster (033-leader-election.md, 032-replication.md).
- **Networking and config complexity:** misconfigured Services, Ingress, NetworkPolicies or DNS silently blackhole traffic; the surface area makes misconfiguration the common failure.
- **Cost and cognitive load:** the cluster itself consumes resources and expertise disproportionate to a small workload.

**What to look for in the code**
- Do containers declare resource requests and limits? Look for: a container has no memory limit/request where contention or OOM is possible, so it can be OOMKilled or starve the node.
- Do probes allow for real startup and mean what they check? Look for: the liveness probe is shorter than measured startup (crash loop), or readiness passes before the service can actually serve (057-liveness-readiness-probes.md).
- Is declared state the only source of truth? Look for: the change is expected to be made by hand on the live cluster, where reconciliation will revert it.
- Is Kubernetes proportionate to this workload? Look for: a single host or few containers are involved and a restart policy / Compose / launchd would manage them, so the cluster is complexity without a fleet to justify it. · tripwire

### 51. Feature Flags
Video: [051-feature-flags.mp4](../../../051-feature-flags/051-feature-flags.mp4) · Card: [051-feature-flags.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/051-feature-flags.md)

**How it fails (symptom → cause)**
- **Repurposed flag:** a new feature reuses an old flag name whose old code is still present. Any server that missed the deploy runs the old meaning. This is Knight Capital: seven of eight servers got the new code, the flag woke dead code on the eighth, and 212 orders became over 4 million executions and a $460M loss in 45 minutes.
- **Dead flag never removed:** the switch and its stale branch stay forever → untested paths that someone can still turn on.
- **Untested combination:** only the "on" state was tested, and the off path (the rollback) is broken.
- **Unsafe default:** a missing or unreadable flag value defaults to "on", or to the risky path.
- **Flag sprawl:** dozens of long-lived flags make behaviour hard to predict or reproduce.
- **Flag checks scattered through the code:** the same flag is tested in many places → changing it means editing all of them, and some get missed.

**What to look for in the code**
- Is the flag new, never reused? Look for: it gives an existing flag name a new meaning, or old code that the name used to enable is still present.
- Is the off state tested and safe? Look for: tests do not cover both states that will run, or a missing, empty or malformed value selects the riskier path.
- Does the flag have an owner and a way out? Look for: there is no stated removal condition, such as an issue, a date, or a written removal step.
- Is the dead branch deleted with the flag? Look for: the code path the flag used to select is left behind.
- Is a flag needed at all? Look for: the switch changes no faster than a deploy and a restart, so a constant or an environment variable would do.

### 52. Blue-Green Deployment
Video: [052-blue-green-deployment.mp4](../../../052-blue-green-deployment/052-blue-green-deployment.mp4) · Card: [052-blue-green-deployment.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/052-blue-green-deployment.md)

**How it fails (symptom → cause)**
- **Shared state, singleton assumptions:** green starts, and its startup code treats blue's live work as abandoned (recovers it, deletes it, re-runs it). Both colours then run the background workers.
- **Schema not compatible both ways:** green migrates the shared database, and blue (still live, or the rollback target) breaks on the new schema.
- **Switch is not instant:** DNS TTLs and cached clients keep sending traffic to blue after the switch → a long tail of old-version requests, and rollback is just as slow.
- **In-flight work cut at the switch:** blue is stopped as soon as traffic moves → its long requests and jobs are lost. Blue must drain first.
- **Green never really tested:** smoke tests against green are skipped, so the switch is the test.
- **Idle side drifts:** the old environment's config or dependencies change between releases, so "switch back" lands on something nobody tested.

**What to look for in the code**
- Does anything assume it is the only running instance? Look for: a second instance on the same state would take over, delete or re-run the first one's work, and there is no lock or per-instance ownership.
- Is the shared state compatible with both colours? Look for: the old colour, which is the rollback target, cannot read what the new one writes (see 055-rollbacks.md).
- Does the old colour drain before it stops? Look for: blue is stopped while it still has in-flight requests or jobs.
- Is green verified before the switch? Look for: traffic moves to green with no health or smoke check against green itself.
- Is a second environment justified? Look for: a restart in place plus rollback meets the need, or the service's state is exclusive to one process.

### 53. Canary Releases
Video: [053-canary-releases.mp4](../../../053-canary-releases/053-canary-releases.mp4) · Card: [053-canary-releases.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/053-canary-releases.md)

**How it fails (symptom → cause)**
- **Before/after comparison:** the canary is judged against yesterday's or this morning's numbers → load and time of day trigger false rollbacks, or hide real regressions.
- **Canary too small or too short:** too few requests to separate a regression from noise → a bad version passes and rolls out.
- **Wrong metrics:** CPU or host-level noise, or client errors (4xx) counted as failures → noise decides.
- **Not representative:** the canary gets only off-peak traffic, internal users or one request type → bugs that appear under load or with real inputs are missed.
- **Mixed versions incompatible:** the canary writes state that the control cannot read (see 055-rollbacks.md).
- **Changes that cannot be canaried treated as if they were:** config pushed globally, or a schema change → everyone gets it at once, whatever the rollout tool shows.

**What to look for in the code**
- Is the canary compared with a concurrent control? Look for: promotion compares the canary with a before-deploy baseline instead of the control serving at the same time.
- Are the canary's size and duration enough for its metrics? Look for: at the expected traffic, the canary cannot collect enough requests in its window to detect the regression it is meant to catch.
- Do the metrics reflect users and the change? Look for: they are host-level noise only, or they count client errors (4xx) as canary failures.
- Does a global change still get a staged check? Look for: the PR shows no trial against the real system (a trial run, a shadow or advisory phase), and the change cannot be undone by a restart.
- Is a canary justified at this volume? Look for: traffic is too low for the canary to reach a verdict before a manual trial would.

### 54. Rolling Deployments
Video: [054-rolling-deployments.mp4](../../../054-rolling-deployments/054-rolling-deployments.mp4) · Card: [054-rolling-deployments.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/054-rolling-deployments.md)

**How it fails (symptom → cause)**
- **No readiness gate:** the new instance is put back when its process starts, before it listens → requests to it fail during every step.
- **No drain:** an instance is killed with requests or jobs in flight → those are cut off mid-way.
- **Too much at once:** `maxUnavailable` too high, or batches too big → the remaining capacity is overloaded during the deploy.
- **Mixed versions incompatible:** old and new instances disagree on a format or protocol while both serve → errors that last exactly as long as the rollout.
- **Stalled rollout nobody sees:** new instances never become ready. Kubernetes only reports `ProgressDeadlineExceeded` and does not roll back on its own.
- **Single instance with long jobs:** the "deploy" is a restart that kills every running job.

**What to look for in the code**
- Does a new instance take traffic only after it is ready? Look for: traffic can reach the instance before its readiness check passes, or the check does not cover what requests need.
- Is in-flight work drained or resumable? Look for: a deploy kills that work and it is neither drained first nor resumed after.
- Can old and new versions run side by side? Look for: an instance on the old version would fail on what the new version writes or sends.
- Is enough capacity kept during the deploy? Look for: the instances left serving cannot carry peak load.
- Is a second instance justified? Look for: callers already retry across a restart gap of seconds and nothing requires zero dropped requests.

### 55. Rollbacks
Video: [055-rollbacks.mp4](../../../055-rollbacks/055-rollbacks.mp4) · Card: [055-rollbacks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/055-rollbacks.md)

**How it fails (symptom → cause)**
- **One-way format change:** new code writes state the old code cannot parse → after the rollback, the old version crashes on startup or on every read.
- **Old code drops what it does not know:** the old version rewrites records without the new fields, or ignores a new status → data loss, or work stuck in a state nobody handles.
- **Rollback path runs through the broken thing:** the revert must pass a pipeline, gate or tool that the bad change broke → no way back without bypassing controls.
- **No known-good version:** unpinned dependencies or mutable images mean "the previous version" no longer builds the same (see 006-ci-cd.md).
- **Irreversible side effects:** migrations that drop columns, sent emails, external API calls → code can roll back, but the world cannot.
- **Rollback never practised:** the steps are found during the incident.

**What to look for in the code**
- Can the previous version read everything this version writes? Look for: the old version would fail to parse it, or would drop or mishandle new fields or values, and there is no Prepare step already deployed.
- Do readers tolerate unknown fields and values? Look for: it rejects unknown fields, drops them on rewrite, or crashes on an enum value it does not know.
- Does one bad record stop the whole service? Look for: a single unparseable record crashes startup instead of being skipped and reported.
- Is the change reversible, or is the irreversible part separated? Look for: the destructive step ships in the same deploy as the code that stops needing the data.
- Is the way back known? Look for: it removes or invalidates the documented way back (a restart command, a pinned previous version, a break-glass step) without replacing it.

### 56. Health Checks
Video: [056-health-checks.mp4](../../../056-health-checks/056-health-checks.mp4) · Card: [056-health-checks.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/056-health-checks.md)

**How it fails (symptom → cause)**
- **Liveness only:** the process answers "ok" while it cannot do its job (logged out of GitHub, Docker stopped, disk full) → every request is accepted and fails later, after spending time and money.
- **Deep check wired to automation:** a shared dependency blips, every instance fails its check at once, and the balancer pulls them all → 100% outage, including requests that never needed the dependency.
- **Health check behind the work queue:** the check is served by the same busy worker → under load it times out, healthy servers are removed, and the overload gets worse.
- **Zombie:** a server running old code answers its check → it serves with a stale schema or stale config.
- **Silent checker:** the background thread that refreshes health dies → the last result stays frozen.
- **Expensive check:** each probe queries every dependency → the probes themselves become load.

**What to look for in the code**
- Does a new long-running service have a liveness check that something watches? Look for: there is no endpoint or heartbeat a supervisor or monitor actually polls.
- Can the service tell "up" from "able to deliver"? Look for: its failure would surface only after expensive work (a build, an LLM call) and nothing checks it first.
- Do automated actions use only shallow or local checks? Look for: a check that includes a shared dependency can remove or restart every instance at once.
- Is the check answered off the work path? Look for: it is served by the same worker or queue that does the real work, or it runs expensive dependency calls on every probe.
- Does the check report the running version? Look for: there is no way to tell which commit is running.

### 57. Liveness & Readiness Probes
Video: [057-liveness-readiness-probes.mp4](../../../057-liveness-readiness-probes/057-liveness-readiness-probes.mp4) · Card: [057-liveness-readiness-probes.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/057-liveness-readiness-probes.md)

**How it fails (symptom → cause)**
- **Liveness checks a dependency:** a shared database or API blips → every instance fails liveness and restarts at once, which fixes nothing, drops in-flight work, and adds startup load.
- **Initial delay shorter than startup:** the probe kills the app before it finishes starting → a crash loop that never serves.
- **Readiness on a shared dependency with tight timeouts:** every instance turns unready together → zero instances in rotation.
- **Probing the wrong thing:** the probe hits a side thread or a separate status server that answers while the serving path is stuck → a zombie that looks alive.
- **Tight timeouts under load:** slow-but-working instances are restarted → their load shifts to the rest, which then fail too (a restart cascade).
- **Restart kills work:** a supervisor restarts a process mid-job → the job is lost or marked failed.

**What to look for in the code**
- Does liveness check only the process itself? Look for: it fails when an external dependency fails.
- Does the probe exercise the path it vouches for? Look for: it is produced by a side thread, timer or separate server that keeps answering while the request path is stuck, and something acts on it as proof of serving.
- Can the app finish starting before liveness acts? Look for: the probe's initial delay or startup allowance is shorter than the slowest observed startup.
- Does an automatic restart account for work in progress? Look for: a restart kills in-flight work with no shutdown grace and no record that the work was interrupted.
- Are probe timeouts and thresholds forgiving? Look for: a single slow response, or a timeout below normal peak latency, triggers the action.

### 104. Infrastructure as Code
Video: [104-infrastructure-as-code.mp4](../../../104-infrastructure-as-code/104-infrastructure-as-code.mp4) · Card: [104-infrastructure-as-code.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/104-infrastructure-as-code.md)

**How it fails (symptom → cause)**
- **Imperative, non-idempotent setup:** a create-script that is not safe to re-run duplicates resources or errors on the second run, so partial failures cannot be retried cleanly (proof A).
- **Config committed but applied by hand:** the files exist in git but must be manually copied into place, so the live copy silently drifts from the repo and editing the repo changes nothing until someone re-copies it (the factory's case — gap below).
- **Untracked drift:** someone fixes something directly in the console; the next apply either reverts the fix or, with no reconcile, the console and the files disagree forever.
- **State file mishandled:** the tool's state (what it thinks exists) is lost, shared without locking, or holds secrets in plaintext — corrupting it can orphan or destroy real resources (105-terraform.md).
- **Secrets in the code:** credentials committed alongside the infra definition (067-secrets-management.md).
- **No plan/review before apply:** applying without previewing the diff lets a one-line change destroy and recreate a stateful resource unseen.

**What to look for in the code**
- Is the setup idempotent and re-runnable? Look for: re-running it duplicates resources, errors on existing state, or otherwise is unsafe to apply twice.
- Is the committed definition the thing that is actually applied? Look for: the file must be manually copied to a live location with nothing verifying the live copy matches the repo, so drift is undetectable.
- Is there a reviewable plan before a destructive apply? Look for: the change is applied with no previewed diff, so a destroy-and-recreate can happen unseen.
- Is heavyweight IaC tooling proportionate here? Look for: a single never-rebuilt host is involved and committed config plus a scripted apply would do — but do not accept "clicked in a dashboard" as the alternative.

### 107. Build Caching
Video: [107-build-caching.mp4](../../../107-build-caching/107-build-caching.mp4) · Card: [107-build-caching.md](https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/107-build-caching.md)

**How it fails (symptom → cause)**
- **Incomplete key:** the key misses an input (tool version, platform, a file that changed without its timestamp changing) → a stale artifact is served as a hit, and the build "passes" with the wrong code.
- **Timestamp keys:** mtime-based invalidation misses changes that keep size and mtime (restored, copied or generated files) → old output runs.
- **Cache poisoning:** an untrusted job can write an entry that a trusted job restores and executes → code execution in the privileged context.
- **Secrets in cache paths:** a token lands in a cached directory → anyone who can read the cache, including PRs and forks, reads it.
- **Over-broad restore keys:** a partial match restores a cache built from different inputs → the result depends on whatever was cached last.
- **Cache as correctness crutch:** the build only works with a warm cache → a cold run (new runner, eviction after 7 days) fails.

**What to look for in the code**
- Does the cache key cover every input that affects the output? Look for: the key omits the lock file's hash, the tool or runtime version, or the platform the output depends on.
- Can an untrusted run write what a trusted run restores? Look for: it sets `cache-mode: write` (or `write-only`) for such a trigger, or a privileged job executes cached files that a PR could have produced.
- Is anything secret in a cached path? Look for: the path can contain credentials, tokens or `.env` files.
- Does the build still pass cold? Look for: a run with an empty cache fails, instead of only being slower.
- Is the cache worth it? Look for: the cached step takes only a few seconds of a job dominated by other work, or no timing shows the saving.
