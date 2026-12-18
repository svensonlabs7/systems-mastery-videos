"""Rebuild references/*.md from the factory's topic cards and the video chapters.

Usage:
  python3 -I build_references.py <the-factory>/knowledge/systems <chapters.json> <out_dir>

Takes only each card's generic sections ("How it fails" and the checklist's
"Block if" conditions), never "In the factory", so the references stay portable.
"""
import json
import re
import sys
from pathlib import Path

# Chapters left out: "growing" (autoscaling, multi-region, cost) and Terraform/Helm.
# They tune capacity or tooling; they rarely explain a failure.
SKIP_CHAPTERS = {"growing", "infra-as-code"}  # 104 and 107 move to shipping
SKIP_TOPICS = {105, 106}
MOVE = {104: "shipping", 107: "shipping"}  # IaC and build caching debug like deploys

FIRST_CHECKS = {
    "front-door": [
        "Count status codes over time: `grep -oE '\" [0-9]{3} ' access.log | sort | uniq -c` (a wall of 429 or 503 is a limit, not a bug).",
        "Check whether one client or key is the whole load (group the access log by IP, token or API key).",
        "Read the queue depth and in-flight count at the moment it went bad, not now.",
        "For a proxy or gateway: compare its timeout and body-size limits with the app's, and check which upstream it routed to.",
    ],
    "fast-answers": [
        "Fetch the same URL twice and compare `Age`, `Cache-Control`, `ETag` and `CF-Cache-Status` headers (`curl -sI`).",
        "Ask what writes the data and what deletes the cached copy; a stale answer means the second step is missing or races the first.",
        "Measure p50 and p99 separately; a slow few with a normal median points at one slow dependency, GC, or a cold path.",
    ],
    "when-calls-fail": [
        "Find the call that hung or failed and read its timeout, retry count and what it does on timeout (stop the work or only the wait).",
        "After a timeout: `ps -ef --forest` / `docker ps` for children and containers that outlived their parent.",
        "Count attempts per request in the logs; more than the configured retries means two layers retry.",
        "Check whether the retried call has side effects (create, send, charge, push) and an idempotency key.",
    ],
    "background-work": [
        "List jobs by status and age; look for ones stuck in running, and for failures that vanished instead of landing somewhere visible.",
        "Check delivery semantics: can a message or webhook arrive twice, out of order, or after the thing it refers to changed?",
        "For cron: confirm the job ran (its own log line with a timestamp), in which timezone, and what happens if two runs overlap.",
    ],
    "live-connections": [
        "`dig +short <host>` from the failing machine and from yours; compare with what you expect, and check the TTL.",
        "For dropped live connections: look for an idle timeout on a proxy, tunnel or load balancer (often 60 or 100 s) and whether the client reconnects.",
        "`curl -v` shows TLS, HTTP version and where the connection stalls.",
    ],
    "databases": [
        "Log or count queries per request; the same query repeated N times is an N+1.",
        "`EXPLAIN` the slow query and look for a full scan on a filtered or sorted column.",
        "Compare open connections with the pool size and the server's max; waits at checkout mean pool exhaustion or a leaked connection.",
        "Reads that miss a just-written row point at a replica lag, not a bug in the write.",
    ],
    "one-truth": [
        "Ask: can two actors (threads, processes, jobs, a person and a bot) touch the same row, file, ref or counter in the same window?",
        "Look for read-then-write without a lock, version check or atomic operation, and for writes done in an order a reader can observe half-way.",
        "Look for shared global scratch: `FETCH_HEAD`, a temp file name, a lock file, a cache directory.",
        "If it fails only in CI or only under load, assume timing until proven otherwise; add a spy or a sleep to widen the window and reproduce.",
        "Compare clocks if logic compares timestamps across machines (`date -u` on each).",
    ],
    "running-app": [
        "Graph memory (RSS) over hours; steady growth that never drops is a leak, a sawtooth is normal GC.",
        "Look for module-level caches, lists or handlers that only grow, and unclosed files, sockets or subprocesses (`lsof -p <pid> | wc -l`).",
        "For serverless: check the first request after idle, and the platform's limits (duration, memory, payload, CPU time).",
    ],
    "shipping": [
        "Confirm what is actually running: the commit or version the live process reports, versus what was merged.",
        "Diff the environment where it works and where it fails: runtime and dependency versions, env vars, lockfile, base image.",
        "For a deploy step that fails right after another: check whether the previous step returns before its effect finishes (async stop, unload or drain).",
        "Check health and readiness probes: does a probe pass while the app cannot serve, or fail while it can?",
        "Stale build output: rebuild with the cache off and see if the failure changes.",
    ],
    "changing": [
        "Check whether old and new code run at the same time (during a deploy, a rollback, or in a client you don't control) and both read the same data.",
        "Look for a migration that is not backward compatible with the code still running.",
        "Resolve dependencies fresh and diff the versions against the lockfile; an unpinned tool or library may have changed underneath you.",
        "Search for code that matches on human-readable error text or output from another tool.",
    ],
    "seeing-inside": [
        "Can you answer when, which request, and which version from the logs alone? If not, fix that first: timestamps, a request or run id, the commit.",
        "Check that the failure shows up in a metric or alert at all; a dashboard that stayed green during the incident is a finding in itself.",
        "Follow one request end to end with its id across services or processes.",
    ],
    "keys-and-locks": [
        "For auth errors: decode the token (header and claims only) and check expiry, audience, issuer and key id against what the server expects.",
        "Check clock skew on the machine that rejects or issues the token.",
        "For TLS errors: `openssl s_client -connect host:443 -servername host` and read the chain, expiry and hostname.",
        "Check where each secret lives and whether the one in use is the one you rotated.",
    ],
    "attacks": [
        "Browser blocked a call: read the console's CORS message and compare the request's Origin with the response's Access-Control-* headers (the preflight `OPTIONS` too).",
        "Find every place user input reaches SQL, HTML, a shell, a URL fetch or a CI expression, and check it is parameterised or escaped there.",
        "Group suspicious traffic by IP, path and user agent before blocking anything.",
    ],
    "bad-days": [
        "Stabilise first: roll back or stop the bleeding, then diagnose. Write down the timeline as you go.",
        "Check when the last backup was taken and whether a restore has ever been tested.",
        "For failover: confirm which node is primary now and whether anything still writes to the old one.",
    ],
}

CARD_URL = "https://github.com/svensonlabs7/the-factory/blob/main/knowledge/systems/"
TITLE = re.compile(r"^# (\d+)\. (.+)$", re.M)
BLOCK = re.compile(r"^- \[ \] \*\*(.+?)\*\*.*?Block if: (.+)$", re.M)


def section(text: str, name: str) -> str:
    m = re.search(rf"^## {name}\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else ""


def topic_block(card: Path) -> str:
    text = card.read_text()
    num, title = TITLE.search(text).groups()
    fails = section(text, "How it fails")
    checks = "\n".join(
        f"- {q} Look for: {b}" for q, b in BLOCK.findall(section(text, "Review checklist"))
    )
    slug = card.stem
    return (
        f"### {int(num)}. {title}\n"
        f"Video: [{slug}.mp4](../../../{slug}/{slug}.mp4) · Card: [{card.name}]({CARD_URL}{card.name})\n\n"
        f"**How it fails (symptom → cause)**\n{fails}\n\n"
        f"**What to look for in the code**\n{checks}\n"
    )


def main(cards_dir: str, chapters_json: str, out_dir: str) -> None:
    cards = {int(p.name[:3]): p for p in Path(cards_dir).glob("[0-9][0-9][0-9]-*.md")}
    chapters = json.loads(Path(chapters_json).read_text())["chapters"]
    topics = {c["id"]: [v for v in c["videos"] if v not in SKIP_TOPICS and v not in MOVE] for c in chapters}
    for num, target in MOVE.items():
        topics[target].append(num)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for c in chapters:
        if c["id"] in SKIP_CHAPTERS:
            continue
        checks = "\n".join(f"- {line}" for line in FIRST_CHECKS[c["id"]])
        body = "\n".join(topic_block(cards[n]) for n in topics[c["id"]])
        (out / f"{c['id']}.md").write_text(
            f"# {c['title']}\n\n{c['blurb']}\n\n## First checks\n{checks}\n\n## Topics\n\n{body}"
        )


if __name__ == "__main__":
    main(*sys.argv[1:4])
