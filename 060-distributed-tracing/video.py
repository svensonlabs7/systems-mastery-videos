"""Skill 60 · Distributed Tracing — "Eight seconds, four services". Each service logs on its own and none looks slow;
one ID given at the front door and passed along lets the steps be joined into a waterfall where the slow step is the
long bar. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SVC = ("FRONT", "CART", "PAYMENT", "EMAIL")
SX, SY = [300, 640, 980, 1320], 300
SW, SH = 200, 110
HOP = [Lane((SX[i] + SW, SY + SH / 2), (SX[i + 1], SY + SH / 2)) for i in range(3)]
WF = (300, 560, 1220)                        # waterfall: left, top, width (for 8 s)
SPANS = ((0, 0.0, 8.0), (1, 0.3, 7.6), (2, 0.7, 7.1), (3, 7.2, 7.8))   # service, start s, end s


class Tracing(Video):
    start_cam = (960, 420, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.tag = S("name-2") + 1.6
        self.draw = S("how-1") + 1.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # four services in a row, each with its own "fine" log
        for i, (x, name) in enumerate(zip(SX, SVC)):
            sh.fill(rect(x, SY, SW, SH, 10), WHITE, -2)
            sh.ink(rect(x, SY, SW, SH, 10), GRAPHITE, 5, -2)
            sh.label(name, x + SW / 2, SY + SH / 2 + 8, -2, 28, bold=1.0)
            if i < 3:
                sh.dotted(HOP[i].path(), at=-2)
            sh.note("LOG: FINE", x + SW / 2, SY + SH + 36, S("hook-2") + 0.6 + i * 0.3, 22, "middle",
                    sh.hide(S("name-2")))
        sh.text([("CHECKOUT: 8 s", ACCENT)], 960, 220, 36, "middle", at=S("hook-1") + 0.6,
                alpha=sh.hide(S("name-1")), bold=1.2)
        sh.note("NOTHING TIES ONE CHECKOUT TOGETHER", 960, 520, S("cause-1") + 0.6, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Tracing")

        # naming it: one ID at the front door, carried through every hop
        sh.title("DISTRIBUTED TRACING", S("name-1") + 0.15)
        for i, lane in enumerate(HOP):
            sh.travel(lane, self.tag + 0.4 + i * 0.6, 0.6, "ticket", mark="ID 7F3A", col=MK1, size=1.2)
        for i, x in enumerate(SX):
            sh.text([("ID 7F3A", PEN)], x + SW / 2, SY - 18, 24, "middle", at=self.tag + 0.4 + i * 0.6, bold=0.8,
                    alpha=sh.hide(S("where-1")))

        # the waterfall
        wx, wy, ww = WF
        at = self.draw
        late = sh.hide(S("where-1"))
        sh.ink(lines((wx, wy - 20, wx, wy + 4 * 60)), GRAPHITE, 3, at, 0.3, late, double=False)
        for k, (i, a, b) in enumerate(SPANS):
            y = wy + k * 60
            p = prog(t, at + k * 0.4, 0.5)
            if p <= 0:
                continue
            slow = i == 2
            x0, x1 = wx + ww * a / 8, wx + ww * b / 8
            bar = rect(x0, y, (x1 - x0) * p, 36, 6)
            sh.fill(bar, ACCENT if slow else MK2, alpha=late * 0.85)
            sh.ink(bar, GRAPHITE, 2.5, alpha=late, double=False)
            sh.label(SVC[i], wx - 70, y + 26, None, 22, alpha=late)
        sh.note("THE LONG BAR: PAYMENT WAITS ON THE BANK", wx + ww / 2, wy + 4 * 60 + 40, S("how-2") + 1.4, 24,
                "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("ONE STEP: OVER 4/5 OF THE TIME", PEN)], 960, 868, 34, "middle", at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.2)
        sh.note("A RUN JOINED ACROSS OUR APP AND 7 CI CHECKS, IN OUR TEST", 960, 906, S("payoff-1") + 1.0, 20,
                "middle", fade)
        sh.checklist((("ONE REQUEST, SEVERAL SERVICES", True), ("ONE APP: A REQUEST ID IN EVERY LOG", True)),
                     560, 600, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Tracing)
