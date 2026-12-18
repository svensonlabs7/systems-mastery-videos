---
name: systems-diagnosis
description: Diagnose a backend, infra, deploy or integration failure by mapping its symptom to the systems topic that explains it (timeouts, retries, races, caching, deploys, auth and more). Use when something hangs, flakes, fails only in CI or prod, leaks, or breaks after a deploy.
---

# Systems diagnosis

Use this when something is already broken or flaky. For reviewing a change before it breaks, use [`systems-review`](https://github.com/svensonlabs7/the-factory/blob/main/.claude/skills/systems-review/SKILL.md) in the-factory instead.

## Method

1. **Write the symptom in one line, with facts only:** what happened, where (local, CI, prod), since when, and how often. Leave out guesses.
2. **Match it to rows in the table below.** Pick at most two chapters. If nothing matches, debug normally and skip the rest of this skill.
3. **Read only those chapter files** in `references/`. Run their "First checks" before forming a theory.
4. **Name the failure mode** from the chapter's "How it fails" list that fits the evidence, and say which evidence rules the others out.
5. **Prove it before fixing it.** Reproduce the failure (a test, a spy, a widened timing window, a fake that behaves like the real thing), then fix, then show the reproduction now passes.
6. **Report:** the symptom, the failure mode with its topic number, the evidence, the fix, and the video to watch (each topic in the chapter file links its video).

## Symptom → chapter

| You see | Read |
|---|---|
| A call or job hangs forever, or a timeout fires but the work keeps running (child process, container, thread still alive) | `when-calls-fail.md` |
| Retries make it worse, the same request runs several times, duplicate charges, PRs or emails | `when-calls-fail.md`, then `background-work.md` |
| Passes locally, fails only in CI, or fails one run in N; result depends on timing or order | `one-truth.md` |
| Two processes, jobs or people step on each other: lost update, stale or half-written file, wrong commit picked up | `one-truth.md` |
| A deploy or restart step fails right after the previous step, or works on the second try | `shipping.md` |
| Merged but not live, works on one machine and not another, broke after a dependency or image update | `shipping.md`, then `changing.md` |
| Old and new versions disagree: a rollback crashes, a migration breaks running code, a client breaks on an API change | `changing.md` |
| Matching on another tool's error text or output broke after that tool updated | `changing.md` |
| Lots of 429 or 503, one client swamps the rest, queue grows without bound, proxy or gateway returns errors the app never logged | `front-door.md` |
| Stale data after a write, cache serves old content, slow p99 with a normal median | `fast-answers.md` |
| Jobs stuck in running, messages or webhooks lost, processed twice or out of order, a cron did not run | `background-work.md` |
| A live connection drops after a fixed idle time, DNS resolves wrong or stale, TLS or HTTP/2 handshake errors | `live-connections.md` |
| Slow queries, N+1, pool exhausted, a just-written row missing on read | `databases.md` |
| Memory grows until the process dies, file handles or subprocesses pile up, first request after idle is slow, a serverless limit hit | `running-app.md` |
| You cannot tell when or why it failed: no timestamps, no request id, a dashboard stayed green during the outage | `seeing-inside.md` |
| 401 or 403 that should pass, token expired or rejected, TLS certificate errors, a rotated secret still in use somewhere | `keys-and-locks.md` |
| Browser blocks a call (CORS), suspicious input in logs, a fetch reaches an internal address | `attacks.md` |
| Outage in progress, data lost, failover or restore needed, writing the postmortem | `bad-days.md` |

## Rules

- Evidence beats pattern match. A row in the table is a place to look, not a diagnosis.
- Check the boring causes first: wrong version running, wrong env var, expired credential, full disk.
- A fix for a timing bug needs a test that fails on the old code. "It passed three times" is not proof.
- Don't add scale machinery (sharding, circuit breakers, multi-region) to fix a single-host bug. Each topic says when its technique is worth it.

## Updating the references

The chapter files are generated from [the-factory's topic cards](https://github.com/svensonlabs7/the-factory/tree/main/knowledge/systems) and this repo's `web/chapters.json`:

```
python3 -I scripts/build_references.py <the-factory>/knowledge/systems <chapters.json> references
```

Only the edit to `FIRST_CHECKS` in that script is hand-written.
