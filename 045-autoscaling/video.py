"""Skill 45 · Autoscaling — "Fifty-six changes in twenty minutes". The server count chases every wobble in traffic;
ignoring small changes and waiting before scaling down follows the trend instead. See ../engine/sketch.py."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

X0, X1 = 420, 1560
LOAD_Y0, LOAD_Y1 = 600, 390                   # load panel: baseline, top
REP_Y0, REP_STEP = 880, 28                    # replica panel: baseline, pixels per server
N = 160

rng = random.Random(45)
LOAD = [300 + 70 * math.sin(i / 3.1) * rng.uniform(0.4, 1.0) + rng.uniform(-35, 35) for i in range(N)]
WANT = [math.ceil(v / 60) for v in LOAD]
FLAP = WANT[:]
CALM = [max(WANT[max(0, i - 30):i + 1]) for i in range(N)]
changes = lambda reps: sum(1 for a, b in zip(reps, reps[1:]) if a != b)   # noqa: E731
assert changes(FLAP) > 3 * changes(CALM)


class Autoscaling(Video):
    start_cam = (990, 600, 1.2)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("cause-1"), 1.0)
        self.a = (S("hook-1") + 0.6, E("cause-1"))
        self.b = (S("how-1") + 0.8, E("how-2") - 1.0)

    def plot(self, sh, reps, span, col, alpha):
        u = clamp((sh.t - span[0]) / (span[1] - span[0]))
        k = max(1, int(u * (N - 1)))
        xs = [X0 + (X1 - X0) * i / (N - 1) for i in range(k + 1)]
        load = [(x, LOAD_Y0 - (v - 150) / 300 * (LOAD_Y0 - LOAD_Y1)) for x, v in zip(xs, LOAD)]
        sh.ink(lines(*[(*a, *b) for a, b in zip(load, load[1:])]), GRAPHITE, 3, alpha=alpha, double=False)
        segs = []
        for i in range(k):
            y0, y1 = REP_Y0 - reps[i] * REP_STEP, REP_Y0 - reps[i + 1] * REP_STEP
            segs += [(xs[i], y0, xs[i + 1], y0), (xs[i + 1], y0, xs[i + 1], y1)]
        sh.ink(lines(*segs), col, 5, alpha=alpha, double=False)
        return changes(reps[:k + 1]) / changes(reps), reps[k]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the two panels: traffic, and servers running
        sh.ink(lines((X0, LOAD_Y1 - 20, X0, LOAD_Y0), (X0, LOAD_Y0, X1 + 20, LOAD_Y0)), GRAPHITE, 4, -2)
        sh.ink(lines((X0, REP_Y0 - 9 * REP_STEP, X0, REP_Y0), (X0, REP_Y0, X1 + 20, REP_Y0)), GRAPHITE, 4, -2)
        sh.label("TRAFFIC", X0 - 90, (LOAD_Y0 + LOAD_Y1) / 2, -2, 26)
        sh.label("SERVERS", X0 - 90, REP_Y0 - 4 * REP_STEP, -2, 26)
        sh.label("20 MINUTES", X1 - 60, REP_Y0 + 34, -2, 22)

        # chasing every wobble
        early = sh.hide(S("name-2"))
        if t >= self.a[0] and t < S("name-2") + 0.3:
            n, cur = self.plot(sh, FLAP, self.a, ACCENT, early)
            sh.text([(f"CHANGES: {round(n * 56)}", ACCENT)], X1 + 60, REP_Y0 - 6 * REP_STEP, 30, alpha=early, bold=1.0)
        sh.note("EVERY NEW SERVER STARTS COLD", 990, 330, S("hook-2") + 2.6, 24,
                "middle", sh.hide(S("cause-1")))
        sh.note("CHASES EVERY WOBBLE", 990, 330, S("cause-1") + 0.4, 24, "middle",
                early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Autoscaling")

        # naming it; then calm: ignore small changes, wait before scaling down
        sh.title("AUTOSCALING", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= self.b[0]:
            n, cur = self.plot(sh, CALM, self.b, PEN, late)
            sh.text([(f"CHANGES: {round(n * 4)}", PEN)], X1 + 60, REP_Y0 - 6 * REP_STEP, 30, alpha=late, bold=1.0)
        sh.note("WAIT 5 QUIET MINUTES TO SCALE DOWN", 990, 330, S("how-1") + 0.6, 24,
                "middle", sh.hide(S("how-2")))
        sh.dotted(lines((X0, REP_Y0 - 8 * REP_STEP, X1, REP_Y0 - 8 * REP_STEP)), ACCENT, 3, S("how-2") + 4.4, 0.6,
                  late)
        sh.note("MAXIMUM", X1 + 60, REP_Y0 - 8 * REP_STEP + 8, S("how-2") + 4.8, 24, alpha=late)
        sh.note("NEW SERVERS NEED A MINUTE: KEEP SPARE ROOM", 990, 330,
                S("how-2") + 0.4, 24, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("56", ACCENT), ("  TO  ", GRAPHITE), ("4", PEN)], 990, 300, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.8, anchor="middle")
        sh.note("CHANGES IN 20 MINUTES, IN OUR TEST", 990, 345, S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("TRAFFIC SWINGS OVER THE DAY", True), ("STEADY TRAFFIC: FIXED COUNT", False)),
                     560, 360, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Autoscaling)
