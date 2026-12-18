"""Skill 93 · P99 Latency — "One millisecond, says the test". A test that waits for each answer freezes with the server
and records one slow request, while real users pile up during the freeze; steady-pace testing captures them, and
percentiles are combined from raw counts, never averaged. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

X0, X1 = 240, 1680
ROWS = {"TEST": 450, "USERS": 700}
FREEZE = (0.45, 0.62)                         # the freeze, as a fraction of the timeline


class P99(Video):
    start_cam = (960, 560, 1.0)

    def setup(self):
        S = self.S
        self.a = (S("cause-1") + 0.2, S("cause-2") + 3.0)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        u = clamp((t - self.a[0]) / (self.a[1] - self.a[0])) if t >= self.a[0] else 0
        head = X0 + (X1 - X0) * u
        f0, f1 = (X0 + (X1 - X0) * FREEZE[0], X0 + (X1 - X0) * FREEZE[1])

        # the timeline with a freeze
        for name, y in ROWS.items():
            sh.ink(lines((X0, y, X1, y)), GRAPHITE, 3, -2, double=False)
            sh.label("THE TEST (WAITS ITS TURN)" if name == "TEST" else "REAL USERS (DON'T WAIT)", X0, y - 60, -2,
                     26, "start", col=GRAPHITE if name == "TEST" else PEN)
        sh.fill(rect(f0, 380, f1 - f0, 360, 6), ACCENT, S("hook-2") + 0.6, alpha=0.15)
        sh.label("SERVER FREEZES", (f0 + f1) / 2, 370, S("hook-2") + 0.6, 24, col=ACCENT)

        # the test: one request at a time; during the freeze, one long request
        x = X0
        while x < head:
            if f0 <= x < f1:
                sh.ink(lines((f0, ROWS["TEST"], min(f1, head), ROWS["TEST"])), ACCENT, 10, double=False)
                x = f1
                continue
            sh.dot(x, ROWS["TEST"], 6, GRAPHITE)
            x += 22
        if head >= f1:
            sh.note("1 SLOW SAMPLE", (f0 + f1) / 2, ROWS["TEST"] + 46, None, 22, "middle")

        # real users: steady arrivals; during the freeze they pile up
        x = X0
        while x < head:
            if f0 <= x < f1:
                k = int((x - f0) / 22)
                for j in range(k + 1):
                    sh.dot(x, ROWS["USERS"] - j * 9, 5, ACCENT)
            else:
                sh.dot(x, ROWS["USERS"], 6, PEN)
            x += 22
        if head >= f1:
            sh.note("HUNDREDS WAITING", f1 + 20, ROWS["USERS"] - 80, None, 22)
        sh.title_block(S("cause-1") + 0.4, self.number, "P99 latency")

        # naming it; steady pace, combine raw counts, enough samples
        sh.title("P99 LATENCY", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        sh.note("TEST AT A STEADY PACE, LIKE USERS", 960, 800, S("how-1") + 0.4, 26, "middle", sh.hide(S("how-2")))
        rows = ("SERVER A: 62 ms  ·  SERVER B: 592 ms", "AVERAGE OF THE TWO: 327 ms  (WRONG)",
                "FROM THE COMBINED COUNTS: 62 ms")
        for i, r in enumerate(rows):
            sh.text([(r, ACCENT if "WRONG" in r else PEN if "COMBINED" in r else GRAPHITE)], 960, 790 + i * 40, 28,
                    "middle", at=S("how-2") + 0.6 + i * 1.6, alpha=late, bold=0.8)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("TEST: 1 ms", ACCENT), ("  VS  ", GRAPHITE), ("STEADY PACE: 901 ms", PEN)], 960, 810, 44, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("P99 IN OUR SIMULATION", 960, 856, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("ANYTHING USERS WAIT ON", True), ("A HANDFUL OF REQUESTS: NOISE", False)),
                     X0, 820, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, P99)
