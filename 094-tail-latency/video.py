"""Skill 94 · Tail Latency — "Fast ninety-nine times in a hundred". A page that waits on a hundred services is slow
whenever any one of them is, which is most of the time; sending a backup copy of a late request to another server
and taking the first answer cuts the tail for a few percent extra requests. See ../engine/sketch.py."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

GRID = (1000, 320, 10, 10, 56)                 # x, y, cols, rows, step
PAGE = (180, 380, 520, 360)
rng = random.Random(94)
SLOW = sorted(rng.sample(range(100), 1))


class TailLatency(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.fan = S("hook-1") + 1.4
        self.hedge = S("how-1") + 3.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # a hundred small services, one of them slow
        gx, gy, c, r, st = GRID
        phase2 = t >= S("how-1")
        hedged = t >= self.hedge + 1.4
        for i in range(100):
            x, y = gx + (i % c) * st, gy + (i // c) * st
            slow = i in SLOW and t >= self.fan + 1.0 and not hedged
            done = t >= self.fan + 0.4 + (i % 7) * 0.05 and not slow
            sh.fill(rect(x, y, st - 14, st - 14, 6), ACCENT if slow else PEN if done else WHITE, -2,
                    alpha=0.8 if (slow or done) else 1)
            sh.ink(rect(x, y, st - 14, st - 14, 6), GRAPHITE, 2, -2, double=False)
        sh.label("100 SERVICES, EACH SLOW 1 TIME IN 100", gx + c * st / 2, gy - 30, -2, 26)
        sx, sy = gx + (SLOW[0] % c) * st, gy + (SLOW[0] // c) * st
        if phase2:
            p = prog(t, self.hedge, 1.2)
            if p > 0:
                sh.ink(lines((sx + 26, sy + 26, sx + 26 + 140 * p, sy - 60 * p)), PEN, 4, alpha=sh.hide(S("where-1")),
                       double=False)
                sh.fill(rect(sx + 120, sy - 90, 52, 52, 6), PEN if hedged else WHITE, alpha=sh.hide(S("where-1")))
                sh.ink(rect(sx + 120, sy - 90, 52, 52, 6), PEN, 3, alpha=sh.hide(S("where-1")), double=False)
                sh.note("BACKUP COPY", sx + 146, sy - 110, self.hedge + 0.4, 22, "middle", sh.hide(S("where-1")))

        # the page waits for all of them
        x, y, w, h = PAGE
        sh.fill(rect(x, y, w, h, 12), WHITE, -2)
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
        sh.text("YOUR PAGE", x + 30, y + 50, 30, at=-2, bold=1.0)
        waiting = t >= self.fan + 1.0 and not hedged
        if waiting:
            sh.c.save()
            sh.c.rotate((t * 360) % 360, x + w / 2, y + h / 2 + 30)
            sh.ink(arc(x + w / 2, y + h / 2 + 30, 50, 0, 270), ACCENT, 8, double=False)
            sh.c.restore()
            sh.note("WAITING FOR THE SLOWEST ONE", x + w / 2, y + h - 30, None, 24, "middle")
        elif hedged:
            sh.check(x + w / 2, y + h / 2 + 30, self.hedge + 1.4, PEN, 2.0)
        sh.dotted(lines((x + w + 10, y + h / 2, gx - 20, gy + r * st / 2)), at=-2)
        sh.text([("SLOW PAGES: 63%", ACCENT)], x + w / 2, y + h + 70, 36, "middle", at=S("cause-1") + 3.4,
                alpha=sh.hide(S("how-1")), bold=1.2)
        sh.title_block(S("cause-1") + 0.4, self.number, "Tail latency")

        # naming it
        sh.title("TAIL LATENCY", S("name-1") + 0.15)
        sh.note("ONLY IF SAFE TO SEND TWICE · CANCEL THE LOSER", x + w / 2, y + h + 70, S("how-2") + 0.4, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("1 s", ACCENT), ("  TO  ", GRAPHITE), ("29 ms", PEN)], x + w / 2, y + h + 70, 48, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("SLOWEST 0.1%, FOR 5% EXTRA REQUESTS, IN OUR SIMULATION", x + w / 2, y + h + 112, S("payoff-1") + 1.0,
                20, "middle", fade)
        sh.checklist((("ONE PAGE, MANY SERVICES", True), ("ONE APP, ONE DATABASE: FIX DIRECTLY", False)),
                     x, y + h + 50, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, TailLatency)
