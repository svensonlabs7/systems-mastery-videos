"""Skill 47 · Vertical Scaling — "Four times the cores". A bigger machine speeds up only the part of the report that
can run in parallel, and a container capped at two cores never sees the rest; find the real bottleneck, then make
sure the app can use what you add. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SMALL = (200, 360, 300, 230)
BIG = (1060, 300, 600, 400)
BAR_X, BAR_W, BAR_Y = 240, 640, [790, 860]
SERIAL = 0.2


def cores(sh, box, n, cols, at, alpha=1.0, busy=0):
    x, y, w, h = box
    cw, ch = (w - 40) / cols, (h - 70) / (n // cols)
    for i in range(n):
        cx, cy = x + 20 + (i % cols) * cw, y + 50 + (i // cols) * ch
        r = rect(cx + 6, cy + 6, cw - 12, ch - 12, 6)
        sh.fill(r, PEN if i < busy else WHITE, at, alpha=alpha * (0.6 if i < busy else 1))
        sh.ink(r, GRAPHITE, 3, at, 0.3, alpha, double=False)


class VerticalScaling(Video):
    start_cam = (900, 500, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.move = S("hook-1") + 2.6
        self.cap = S("cause-2") + 1.0
        self.lift = S("how-2") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the small machine, then the big one
        sh.board(*SMALL, -2, "OLD: 4 CORES")
        cores(sh, SMALL, 4, 2, -2, busy=2 if t < self.move else 0)
        sh.arrow(lines((SMALL[0] + SMALL[2] + 40, 470, BIG[0] - 30, 470)), self.move - 0.4, 0.5, GRAPHITE, 5)
        sh.board(*BIG, self.move, "NEW: 16 CORES")
        capped = self.cap <= t < self.lift
        busy = 0 if t < self.move + 0.5 else (2 if t < self.lift else 8)
        cores(sh, BIG, 16, 8, self.move + 0.2, busy=busy)
        sh.text([("4x CORES", GRAPHITE)], BIG[0] + BIG[2] / 2, BIG[1] - 30, 30, "middle", at=self.move + 0.4,
                alpha=sh.hide(S("name-1")), bold=1.0)

        # the container limit around two of the cores
        x, y, w, h = BIG
        cw = (w - 40) / 8
        if capped or (self.lift <= t < self.lift + 0.6):
            gw = 2 * cw if capped else lerp(2 * cw, w - 40, ease_out(prog(t, self.lift, 0.6)))
            sh.dotted(rect(x + 14, y + 44, gw + 12, (h - 70) / 2 + 12, 8), ACCENT, 5)
        if capped:
            sh.note("CONTAINER: 2 CORES", x + 20, y + h + 40, None, 26)

        # how long the report takes: a serial part, and a part that splits across workers
        early = sh.hide(S("payoff-1"))
        at = S("cause-1") + 0.2
        for row, (label, workers) in enumerate((("1 WORKER", 1), ("8 WORKERS", 8))):
            if row == 1 and t < self.move + 0.5:
                continue
            by = BAR_Y[row]
            sh.label(label, BAR_X - 80, by + 8, -2 if row == 0 else self.move + 0.5, 22, alpha=early)
            ser = BAR_W * SERIAL
            par = BAR_W * (1 - SERIAL) / (1 if workers == 1 else 2.41 / 0.95 * 1.2)
            if row == 1:
                par = BAR_W / 2.41 - ser
            sh.fill(rect(BAR_X, by - 16, ser, 32, 4), ACCENT, at, alpha=early)
            sh.fill(rect(BAR_X + ser, by - 16, par, 32, 4), MK2, -2, alpha=early)
            sh.ink(rect(BAR_X, by - 16, ser + par, 32, 4), GRAPHITE, 3, -2, alpha=early, double=False)
        sh.text([("ONLY 2.4x FASTER", ACCENT)], BAR_X + BAR_W / 2 + 120, BAR_Y[1] + 10, 28, at=S("hook-2") + 0.4,
                alpha=sh.hide(S("name-1")), bold=1.0)
        sh.note("ONE STEP AFTER ANOTHER: CAN'T SPLIT", BAR_X, BAR_Y[0] - 40, S("cause-1") + 0.6, 22,
                alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Vertical scaling")

        # naming it; first find the bottleneck, then make sure the app can see what you add
        sh.title("VERTICAL SCALING", S("name-1") + 0.15)
        checks = ("PROCESSOR?", "MEMORY?", "DISK?", "WAITING ON SOMETHING?")
        for i, c in enumerate(checks):
            sh.note(c, 600, 560 + i * 34, S("how-1") + 0.8 + i * 0.5, 24, alpha=sh.hide(S("how-2")))
        sh.note("LIMIT: 2 TO 16 CORES. WORKERS: 2 TO 8", x + 20, y + h + 40, self.lift, 26,
                alpha=sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("2.4x WITH 8 WORKERS", PEN), ("  ·  ", GRAPHITE), ("NO GAIN IN 2 CORES", ACCENT)], 160, 820, 34,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("IN OUR TEST", 164, 866, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("SCALE UP FIRST: SIMPLE, OFTEN ENOUGH", True), ("TOO BIG FOR ONE, OR MUST NOT FAIL: OUT", True)),
                     160, 680, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, VerticalScaling)
