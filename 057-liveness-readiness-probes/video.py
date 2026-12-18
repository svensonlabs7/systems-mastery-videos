"""Skill 57 · Liveness & Readiness Probes — "Eleven restarts, zero visitors". A check at thirty seconds kills an app
that needs ninety to start, over and over; a startup probe waits for it, liveness asks only whether the app itself is
stuck, and readiness takes it out of rotation without a restart. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (860, 380, 200, 200)
BAR = (760, 640, 400, 26)
PROBES = {"STARTUP": (1460, 320), "LIVENESS": (1460, 480), "READINESS": (1460, 640)}
USERS = (300, 480)
TO = Lane((380, 480), (850, 480))
CYCLE = 1.6                                    # one start attempt on screen ("30 s" of a 90 s start)


class Probes(Video):
    start_cam = (960, 520, 1.1)

    def setup(self):
        S = self.S
        self.loop0 = S("hook-1") + 1.0
        self.ok0 = S("how-1") + 0.4
        self.ready = S("how-1") + 3.0
        self.out = S("how-2") + 2.2
        self.back = S("how-2") + 6.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the app, its start-up bar, and visitors
        x, y, w, h = APP
        sh.app(x, y, -2, w=w, h=h)
        sh.person(*USERS, -2, "VISITORS", size=0.9)
        sh.dotted(TO.path(), at=-2)
        bx, by, bw, bh = BAR
        sh.ink(rect(bx, by, bw, bh, 6), GRAPHITE, 3, -2, double=False)
        sh.label("STARTING UP", bx + bw / 2, by + bh + 34, -2, 22)
        restarts, served = 0, False
        if not phase2:
            if t >= self.loop0:
                k = int((t - self.loop0) / CYCLE)
                restarts = min(11, k)
                p = ((t - self.loop0) % CYCLE) / CYCLE
                sh.fill(rect(bx + 2, by + 2, (bw - 4) * p / 3, bh - 4, 4), MK2)
                if p > 0.85:
                    sh.cross(x + w / 2, y + h / 2, None, ACCENT, 1.4)
                    sh.note("KILLED AT 30 s", bx + bw / 2, by - 20, None, 24, "middle")
            sh.text([(f"RESTARTS: {restarts}", ACCENT)], 300, 340, 32, "middle", at=self.loop0, alpha=1.0, bold=1.0)
            sh.text([("VISITORS SERVED: 0", ACCENT)], 300, 650, 28, "middle", at=S("hook-2") + 2.0, alpha=1.0,
                    bold=0.9)
        else:
            p = prog(t, self.ok0, self.ready - self.ok0)
            sh.fill(rect(bx + 2, by + 2, (bw - 4) * p, bh - 4, 4), PEN if p >= 1 else MK2)
            served = t >= self.ready and not (self.out <= t < self.back)
        sh.note("STILL STARTING, OR STUCK?", 300, 760, S("cause-1") + 0.4, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Probes")

        # traffic flows only when the app is ready
        if served and t < S("where-1"):
            for k in range(3):
                s = t - ((t + k * 0.3) % 0.9)
                sh.travel(TO, s, 0.5, "dot", PEN, size=0.7)
        if self.out <= t < self.back:
            sh.ink(lines((620, 440, 660, 520), (660, 440, 620, 520)), ACCENT, 6, double=False)
            sh.note("DATABASE BLIP: NO VISITORS, NO RESTART", 620, 400, None, 22, "middle")

        # naming it: three probes and what each one does
        sh.title("PROBES", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        for i, (name, (px, py)) in enumerate(PROBES.items()):
            at = S("name-2") + 0.4 + i * 0.3
            sh.fill(rect(px - 190, py - 50, 380, 104, 12), WHITE, at, alpha=late)
            sh.ink(rect(px - 190, py - 50, 380, 104, 12), GRAPHITE, 4, at, 0.3, late, double=False)
            sh.label(name, px, py - 6, at, 26, alpha=late, bold=1.0)
        subs = {"STARTUP": ("WAITS FOR A SLOW START", S("how-1") + 0.4),
                "LIVENESS": ("STUCK? RESTART", S("how-1") + 3.6),
                "READINESS": ("BUSY? NO VISITORS", S("how-2") + 0.4)}
        for name, (sub, at) in subs.items():
            px, py = PROBES[name]
            sh.label(sub, px, py + 30, at, 24, col=PEN, alpha=late)
        sh.check(PROBES["STARTUP"][0] + 220, PROBES["STARTUP"][1], self.ready, PEN, 0.9, late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0 s", ACCENT), ("  VS  ", GRAPHITE), ("330 s", PEN)], 120, 860, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("SERVED: EARLY CHECK VS STARTUP PROBE, IN OUR SIMULATION", 124, 904, S("payoff-1") + 1.0, 20,
                alpha=fade)
        sh.checklist((("A PLATFORM RUNS YOUR APP FOR YOU", True), ("APP JUST EXITS: A RESTART SETTING", False)),
                     1200, 360, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Probes)
