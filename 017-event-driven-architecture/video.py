"""Skill 17 · Event-Driven Architecture — "The missing welcome email". Steps that each listen for the one before fall
like dominoes until one listener is gone, and then the chain stops in silence; a conductor calling each step in order
names the missing step at once; and an event saved together with its change. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

STEPS = ("SIGNUP", "PROFILE", "EMAIL", "NEWSLETTER")
DX = [500, 800, 1100, 1400]                   # each domino's left edge
DY, DW, DH = 420, 50, 140
LINK = [Lane((DX[i] + DW + 14, DY + DH - 10), (DX[i + 1] - 14, DY + DH - 10)) for i in range(3)]
BROKEN = 1                                    # the link from profile to email was lost
CY = 760                                      # the conductor's row
CALL_X = [600, 900, 1200]


class EventDriven(Video):
    start_cam = (960, 500, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        f0 = S("hook-2") + 0.3
        self.falls = [f0, f0 + 1.2, None, None]
        self.calls = [S("how-2") + 2.0 + i * 1.4 for i in range(2)]

    def domino(self, sh, i, alpha=1.0):
        x = DX[i]
        fall = self.falls[i]
        a = 80 * ease_in(prog(sh.t, fall, 0.3)) if fall else 0
        sh.c.save()
        sh.c.rotate(a, x + DW, DY + DH)
        r = rect(x, DY, DW, DH, 6)
        sh.fill(r, WHITE, alpha=alpha)
        sh.marker(r, MK1, alpha=alpha)
        sh.ink(r, GRAPHITE, 5, alpha=alpha)
        sh.ink(lines((x + 8, DY + DH / 2, x + DW - 8, DY + DH / 2)), GRAPHITE, 3, alpha=alpha, double=False)
        for yy in (DY + 36, DY + DH - 36):
            sh.fill(circle(x + DW / 2, yy, 6), GRAPHITE, alpha=alpha)
        sh.c.restore()
        sh.label(STEPS[i], x + DW / 2, DY + DH + 44, -2, 26)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the dominoes: each step listens for the one before; one listener is missing
        for i in range(4):
            self.domino(sh, i)
        for i, lane in enumerate(LINK):
            if i == BROKEN:
                sh.dotted(lines((lane.pts[0][0], lane.pts[0][1], lane.pts[0][0] + 70, lane.pts[0][1])), at=-2)
                sh.dotted(lines((lane.pts[1][0] - 70, lane.pts[1][1], *lane.pts[1])), at=-2)
            else:
                sh.dotted(lane.path(), at=-2)
        sh.note("LISTENS FOR", (DX[0] + DX[1] + DW) / 2, DY + DH + 90, -2, 22, "middle", sh.hide(S("how-2")))
        f = self.falls
        sh.travel(LINK[0], f[0] + 0.3, 0.9, "dot", PEN)
        p = prog(t, f[1] + 0.3, 0.6)
        if 0 < p < 1:
            sh.dot(*LINK[1].at(min(p, 0.45) * LINK[1].len), 10, PEN, 1 - max(0, p - 0.6) / 0.4)
        sh.note("NO ERROR. JUST SILENCE.", 1250, 340, S("hook-2") + 2.6, 30, "middle", sh.hide(S("name-1")))
        mx = (LINK[1].pts[0][0] + LINK[1].pts[1][0]) / 2
        sh.ink(loop(mx, DY + DH - 10, 90, 40, grow=0.05), ACCENT, 5, S("cause-1") + 1.6, 0.4, sh.hide(S("how-1")),
               double=False)
        sh.note("LISTENER LOST IN AN UPDATE", mx, DY + DH + 90, S("cause-1") + 2.0, 24, "middle", sh.hide(S("how-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Event-driven design")

        # naming it; the conductor, who calls each step and fails loudly at the missing one
        sh.title("EVENT-DRIVEN", S("name-1") + 0.15)
        sh.note("GOOD: MANY PARTS, SAME FACTS", 1250, 340, S("how-1") + 0.4, 28, "middle", sh.hide(S("how-2")))
        at = S("how-2") + 0.3
        sh.person(330, CY - 30, at, "CONDUCTOR", GRAPHITE, size=0.9)
        for i, x in enumerate(CALL_X):
            missing = i == 1
            if missing:
                sh.dotted(rect(x - 95, CY - 40, 190, 70, 8), at=at + 0.3 + i * 0.1, dur=0.3)
            else:
                sh.ink(rect(x - 95, CY - 40, 190, 70, 8), GRAPHITE, 4, at + 0.3 + i * 0.1, 0.3, double=False)
            sh.label(STEPS[i + 1], x, CY, at + 0.5 + i * 0.1, 24, alpha=0.5 if missing else 1.0)
        for i, c in enumerate(self.calls):
            sh.arrow(lines((400, CY - 6, CALL_X[i] - 105, CY - 6)), c, 0.4, PEN, alpha=sh.hide(c + 1.2, 0.3))
            if i == 0:
                sh.check(CALL_X[0], CY - 70, c + 0.5, PEN, 0.9)
        sh.stamp("MISSING: EMAIL", CALL_X[1], CY - 80, self.calls[1] + 0.6, ACCENT, 26)

        # the outbox: the change and its event, saved together
        at = S("outbox-1") + 0.3
        ob = sh.hide(S("where-1"))
        sh.db(1690, 620, at, None, rx=110, ry=22, h=180, alpha=ob)
        sh.ticket(1645, 720, 1.4, ob * sh.show(at + 0.5), "USER", w=70)
        sh.ticket(1740, 720, 1.4, ob * sh.show(at + 0.7), "EVENT", w=70)
        sh.ink(lines((1680, 710, 1705, 710)), ACCENT, 6, at + 0.9, 0.2, ob, double=False)
        sh.note("SAVED TOGETHER", 1690, 880, at + 1.0, 26, "middle", ob)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("SILENT", ACCENT), ("  VS  ", GRAPHITE), ("LOUD", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("DOMINOES VS CONDUCTOR, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("MANY PARTS, SAME EVENTS", True), ("ONE PIPELINE YOU OWN: CONDUCTOR", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, EventDriven)
