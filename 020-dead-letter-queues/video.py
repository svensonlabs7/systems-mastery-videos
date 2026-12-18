"""Skill 20 · Dead Letter Queues — "The stuck Saturday". A broken order fails and returns to the front forever while
the line waits; after three tries it is set aside in a bin, an alert rings, the line flows, and after the fix it is
sent back through. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

FRONT, GAP, LINE_Y = 1200, 70, 520            # the line of orders, front at the right
BOT = (1470, 420)                             # the worker
BIN = (1100, 720, 260, 130)                   # set aside
BELL = (1560, 760)
GOOD = 18                                     # good orders still behind the broken one (#1 was already done)
CYCLE = 0.6


class DeadLetterQueues(Video):
    start_cam = (1250, 520, 1.6)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.tries3 = [S("name-2") + 0.4 + i * 0.8 for i in range(3)]
        self.aside = self.tries3[-1] + 0.8
        self.proc = [self.aside + 0.6 + k * 0.45 for k in range(GOOD)]
        self.fixed, self.redrive = S("how-2") + 0.6, S("how-2") + 1.4

    def bounce(self, t0, t):
        """The broken order's trip to the worker and back, as an x offset; 0 at the front."""
        p = prog(t, t0, CYCLE)
        return 0 if p in (0, 1) else 200 * math.sin(math.pi * p)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the worker and the line of orders
        sh.robot(*BOT, -2, "WORKER")
        sh.ink(lines((FRONT + 40, LINE_Y, BOT[0] - 90, LINE_Y)), GRAPHITE, 3, -2, double=False)
        moved = prog(t, self.aside, 0.4)
        for k in range(GOOD):
            done = sum(prog(t, p, 0.35) for p in self.proc[:k])
            x = FRONT - GAP * (k + 1 - moved - done)
            p = prog(t, self.proc[k], 0.35)
            if p >= 1 or x < 380:
                continue
            sh.ticket(x + 220 * p if p > 0 else x, LINE_Y, 1.0, 1 - p, str(k + 3))
        processed = 1 + sum(1 for p in self.proc if t >= p + 0.35) + (t >= self.redrive + 1.4)
        sh.text(f"GOOD ORDERS DONE: {min(processed, 19)} OF 19", 760, 640, 30, "middle", at=-2, alpha=1.0, bold=0.8)

        # the broken order: back to the front, over and over
        if t < S("name-1"):
            cyc = int(max(0, t - S("hook-1") - 0.4) / CYCLE)
            x = FRONT + self.bounce(S("hook-1") + 0.4 + cyc * CYCLE, t)
            tries = min(200, 1 + int(max(0, t - S("hook-1")) / (S("name-1") - S("hook-1")) * 199))
            sh.text([(f"TRIES ON #2: {tries}", ACCENT)], BOT[0], 330, 30, "middle", at=S("hook-1") + 0.4, alpha=1.0,
                    bold=0.9)
        elif t < self.aside:
            x = FRONT + sum(self.bounce(s, t) for s in self.tries3)
            n = sum(1 for s in self.tries3 if t >= s + CYCLE / 2)
            if n:
                sh.text([(f"TRY {n} OF 3", ACCENT)], BOT[0], 330, 30, "middle", alpha=1.0, bold=0.9)
        else:
            x = None
        if x is not None:
            sh.ticket(x, LINE_Y, 1.0, 1.0, "2", fill_col=ACCENT)
            if x > FRONT + 150:
                sh.cross(BOT[0], BOT[1] + 55, None, ACCENT, 1.2)
        sh.note("EVERYONE ELSE WAITS", 760, 440, S("cause-1") + 0.4, 28, "middle", sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Dead letter queues")

        # naming it: three strikes, then the bin
        sh.title("DEAD LETTER QUEUE", S("name-1") + 0.15)
        bx, by, bw, bh = BIN
        at = S("name-2") + 0.2
        sh.marker(rect(bx, by, bw, bh, 8), ACCENT, at + 0.4, alpha=0.7)
        sh.ink(poly((bx, by), (bx, by + bh), (bx + bw, by + bh), (bx + bw, by), closed=False), GRAPHITE, 6, at, 0.4)
        sh.label("SET ASIDE", bx + bw / 2, by + bh + 40, at + 0.3, 30, bold=1.0)
        inbin = self.aside <= t < self.redrive
        p = prog(t, self.aside - 0.1, 0.5)
        if 0 < p < 1:
            sh.ticket(lerp(FRONT, bx + bw / 2, p), lerp(LINE_Y, by + bh - 40, p), 1.0, 1.0, "2", fill_col=ACCENT)
        elif inbin:
            sh.ticket(bx + bw / 2, by + bh - 40, 1.0, 1.0, "2", fill_col=ACCENT)

        # the alert
        cx, cy = BELL
        a = sh.show(S("how-1") + 0.2, 0.2) * sh.hide(S("payoff-1"))
        if a > 0:
            wob = 8 * math.sin(t * 30) * (1 - prog(t, S("how-1") + 0.2, 1.4))
            sh.c.save()
            sh.c.rotate(wob, cx, cy - 40)
            sh.fill(parse(f"M{cx - 34} {cy + 24} Q{cx - 34} {cy - 40} {cx} {cy - 42} Q{cx + 34} {cy - 40} "
                          f"{cx + 34} {cy + 24} Z"), WHITE, alpha=a)
            sh.ink(parse(f"M{cx - 34} {cy + 24} Q{cx - 34} {cy - 40} {cx} {cy - 42} Q{cx + 34} {cy - 40} "
                         f"{cx + 34} {cy + 24} Z"), GRAPHITE, 5, alpha=a, double=False)
            sh.fill(circle(cx, cy + 32, 8), ACCENT, alpha=a)
            sh.c.restore()
            sh.note("ALERT: 1 SET ASIDE", cx, cy + 90, S("how-1") + 0.6, 26, "middle", a)

        # fixed, and sent back through
        sh.stamp("FIXED", BOT[0], 330, self.fixed, PEN, 28, alpha=sh.hide(S("payoff-1")))
        p = prog(t, self.redrive, 0.8)
        if 0 < p < 1:
            sh.ticket(lerp(bx + bw / 2, FRONT, p), lerp(by + bh - 40, LINE_Y, p), 1.0, 1.0, "2")
        q = prog(t, self.redrive + 0.8, 0.5)
        if 0 < q < 1:
            sh.ticket(FRONT + 220 * q, LINE_Y, 1.0, 1 - q, "2")
        sh.check(BOT[0] + 100, BOT[1] - 10, self.redrive + 1.4, PEN, 1.0, sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        w1 = text_width("2 OF 19", 56)
        sh.text([("2 OF 19", ACCENT)], 120, 330, 56, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.arrow(lines((140 + w1, 312, 210 + w1, 312)), S("payoff-1") + 0.9, col=GRAPHITE, width=4, alpha=fade)
        sh.text([("19 OF 19", PEN)], 232 + w1, 330, 56, at=S("payoff-1") + 1.2, alpha=fade, bold=1.6)
        sh.note("GOOD ORDERS THROUGH, IN OUR TEST", 124, 390, S("payoff-1") + 1.6, 24, alpha=fade)
        sh.checklist((("BACKGROUND WORK THAT RETRIES", True), ("ORDER MATTERS: STOP AND WAIT", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, DeadLetterQueues)
