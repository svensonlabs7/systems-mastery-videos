"""Skill 61 · Metrics — "Three times, or once?". A count made by searching logs for an error message also matches
tests and notes that mention it, and the charts show processor and memory but not the limit that runs out; count at
the source, and track traffic, errors out of total, latency and the tightest limit. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LOGS = (160, 320, 640, 420)
HITS = (("run 1e8e: USAGE LIMIT REACHED", True), ("test: expect 'USAGE LIMIT REACHED'", False),
        ("note: handle USAGE LIMIT REACHED", False))
DASH = (1000, 300, 760, 520)
TILES = (("TRAFFIC", "8 RUNS"), ("ERRORS", "2 OF 8"), ("TIME TAKEN", "11 MIN"), ("TIGHTEST LIMIT", "AI USAGE 1"))


class Metrics(Video):
    start_cam = (1380, 560, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2") + 1.0, 1.0)
        self.src = S("how-1") + 1.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        dx, dy, dw, dh = DASH

        # the dashboard
        sh.board(dx, dy, dw, dh, -2, "DASHBOARD")
        phase2 = t >= S("how-2")
        if not phase2:
            n = 1 if t >= self.src and t >= S("how-1") else 3
            sh.text([(f"USAGE LIMIT HIT: {n}", ACCENT if n == 3 else PEN)], dx + dw / 2, dy + 130, 40, "middle",
                    alpha=1.0, bold=1.4)
            if t < S("how-1"):
                sh.note("THIS WEEK", dx + dw / 2, dy + 170, -2, 24, "middle")
            for i, (name, v) in enumerate((("PROCESSOR", 0.3), ("MEMORY", 0.45))):
                yy = dy + 260 + i * 80
                sh.label(name, dx + 140, yy + 8, S("cause-2") + 0.4 + i * 0.3, 24)
                sh.ink(rect(dx + 260, yy - 14, 420, 30, 4), GRAPHITE, 3, S("cause-2") + 0.4, 0.3, double=False)
                sh.fill(rect(dx + 262, yy - 12, 416 * v, 26, 3), MK2, S("cause-2") + 0.6 + i * 0.3)
            sh.note("THE LIMIT THAT RAN OUT ISN'T HERE", dx + dw / 2, dy + dh - 50, S("cause-2") + 2.4, 24,
                    "middle", sh.hide(S("name-1")))
        else:
            for i, (name, val) in enumerate(TILES):
                tx, ty = dx + 40 + (i % 2) * 350, dy + 90 + (i // 2) * 200
                at = S("how-2") + 0.4 + i * 1.0
                sh.ink(rect(tx, ty, 320, 170, 10), GRAPHITE, 3, at, 0.3, double=False)
                sh.label(name, tx + 160, ty + 46, at + 0.1, 22)
                sh.text([(val, PEN)], tx + 160, ty + 116, 36, "middle", at=at + 0.3, bold=1.2)
        sh.stamp("BUY A BIGGER PLAN?", dx + dw / 2, dy - 50, S("hook-1") + 3.4, ACCENT, 24,
                 alpha=sh.hide(S("hook-2") + 1.0))

        # the log search behind the number
        lx, ly, lw, lh = LOGS
        at = S("cause-1") + 0.2
        early = sh.hide(S("how-1") + 1.0)
        sh.board(lx, ly, lw, lh, at, "SEARCH: \"USAGE LIMIT\"", early)
        for i, (line, real) in enumerate(HITS):
            yy = ly + 110 + i * 70
            sh.text([(line, GRAPHITE)], lx + 24, yy, 22, at=at + 0.6 + i * 0.5, alpha=early, bold=0.5)
            (sh.check if real else sh.cross)(lx + lw - 40, yy - 8, S("cause-1") + 3.0 + i * 0.6,
                                             PEN if real else ACCENT, 0.7, early)
        sh.note("ONLY ONE IS REAL", lx + lw / 2, ly + lh - 40, S("cause-1") + 4.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Metrics")

        # naming it; count at the source
        sh.title("METRICS", S("name-1") + 0.15)
        at = S("how-1") + 0.6
        mid = sh.hide(S("how-2"))
        sh.ink(rect(lx, ly + 60, lw, 220, 10), PEN, 4, at, 0.4, mid, double=False)
        sh.text([("if usage_limit_reached:", GRAPHITE)], lx + 30, ly + 130, 26, at=at + 0.3, alpha=mid, bold=0.6)
        sh.text([("    count(\"usage_limit\")", PEN)], lx + 30, ly + 180, 26, at=at + 0.6, alpha=mid, bold=0.8)
        sh.note("COUNTED IN THE CODE, WHEN IT HAPPENS", lx + lw / 2, ly + 330, at + 0.8, 24, "middle", mid)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("3", ACCENT), ("  VS  ", GRAPHITE), ("1", PEN)], 380, 560, 72, "middle", at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.8)
        sh.note("TEXT SEARCH VS COUNTED AT THE SOURCE, IN OUR TEST", 380, 620, S("payoff-1") + 1.0, 20, "middle",
                fade)
        sh.checklist((("FOUR SIGNALS, MOST-USED FEATURE", True), ("FAILURES NEXT TO THE TOTAL", True)),
                     100, 500, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Metrics)
