"""Skill 34 · CAP Theorem — "The last ticket, sold twice". The link between two cities breaks and both sell the last
ticket; on heal one sale is erased. Chosen per action: the side without a majority refuses the sale, and the event
page is answered from the local copy, marked possibly out of date. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LEFT, RIGHT = [(330, 500), (570, 500)], [(1560, 500)]
BUY_L, BUY_R = (450, 740), (1560, 740)
LINK = (680, 1440, 560)
UP_L = Lane((BUY_L[0], BUY_L[1] - 40), (BUY_L[0], 640))
UP_R = Lane((BUY_R[0], BUY_R[1] - 40), (BUY_R[0], 640))


class CapTheorem(Video):
    start_cam = (960, 560, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.cuts = [(S("hook-2") + 0.5, S("cause-1") + 2.0), (S("how-1") + 0.3, S("payoff-1"))]
        self.ap = (S("hook-2") + 2.0, S("hook-2") + 2.6)          # left sells, right sells
        self.erased = S("cause-1") + 3.0
        self.cp_right, self.cp_left = S("how-1") + 2.6, S("how-1") + 4.4
        self.page = S("how-2") + 0.5

    def cut(self, t):
        return any(a <= t < b for a, b in self.cuts)

    def stock(self, t):
        S = self.S
        if t < S("name-1"):
            l = 0 if t >= self.ap[0] + 0.6 else 1
            r = 0 if t >= self.ap[1] + 0.6 else 1
            return l, r
        l = 0 if t >= self.cp_left + 0.6 else 1
        r = 0 if t >= self.cuts[1][1] else 1
        return l, r

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # two cities: two copies on the left, one on the right, and the link between them
        l, r = self.stock(t)
        for (x, y) in LEFT:
            sh.db(x, y, -2, None, rx=80, h=110)
            sh.text(f"LAST TICKET: {l}", x, y + 165, 22, "middle", alpha=1.0, bold=0.8)
        for (x, y) in RIGHT:
            sh.db(x, y, -2, None, rx=80, h=110)
            sh.text(f"LAST TICKET: {r}", x, y + 165, 22, "middle", alpha=1.0, bold=0.8)
        sh.label("CITY 1: TWO COPIES", 450, 420, -2, 28)
        sh.label("CITY 2: ONE COPY", 1560, 420, -2, 28)
        x0, x1, ly = LINK
        if self.cut(t):
            sh.dotted(lines((x0, ly, 990, ly), (1130, ly, x1, ly)))
            sh.ink(poly((1040, ly - 40), (1070, ly - 10), (1040, ly + 10), (1076, ly + 40), closed=False), ACCENT, 7,
                   double=False)
            sh.note("LINK DOWN", 1060, ly - 60, None, 26, "middle")
        else:
            sh.dotted(lines((x0, ly, x1, ly)), at=-2)
        sh.person(*BUY_L, -2, None, size=0.8)
        sh.person(*BUY_R, -2, None, size=0.8)

        # both sides say yes; on heal, one sale is erased
        sh.travel(UP_L, self.ap[0], 0.5, "ticket", mark="BUY", size=1.2)
        sh.travel(UP_R, self.ap[1], 0.5, "ticket", mark="BUY", size=1.2)
        early = sh.hide(S("name-1"))
        sh.check(BUY_L[0] + 70, BUY_L[1] - 40, self.ap[0] + 0.7, PEN, 1.0, early * sh.hide(self.erased))
        sh.cross(BUY_L[0] + 70, BUY_L[1] - 40, self.erased, ACCENT, 1.0, early)
        sh.check(BUY_R[0] + 70, BUY_R[1] - 40, self.ap[1] + 0.7, PEN, 1.0, early)
        sh.note("SOLD", BUY_L[0], BUY_L[1] + 120, self.ap[0] + 0.7, 26, "middle", early * sh.hide(self.erased))
        sh.note("ERASED ON HEAL", BUY_L[0], BUY_L[1] + 120, self.erased, 26, "middle", early)
        sh.note("SOLD", BUY_R[0], BUY_R[1] + 120, self.ap[1] + 0.7, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "CAP theorem")

        # naming it: refuse to stay correct, or answer and risk disagreeing
        sh.title("CAP THEOREM", S("name-1") + 0.15)
        sh.text([("REFUSE", PEN), (" OR ", GRAPHITE), ("ANSWER", ACCENT)], 1060, 330, 40, "middle",
                at=S("name-2") + 1.0, alpha=sh.hide(S("how-1")), bold=1.2)

        # per action: the sale is refused on the side without a majority; the page is answered locally
        late = sh.hide(S("payoff-1"))
        sh.travel(UP_R, self.cp_right, 0.5, "ticket", mark="BUY", size=1.2)
        sh.stamp("NOT NOW: CAN'T REACH THE OTHERS", BUY_R[0] - 80, 330, self.cp_right + 0.6, PEN, 22, rot=-4,
                 alpha=late * sh.hide(S("how-2")))
        sh.travel(UP_L, self.cp_left, 0.5, "ticket", mark="BUY", size=1.2)
        sh.check(BUY_L[0] + 70, BUY_L[1] - 40, self.cp_left + 0.7, PEN, 1.0, late * sh.show(S("name-1")))
        sh.note("MAJORITY: SOLD", BUY_L[0], BUY_L[1] + 120, self.cp_left + 0.7, 26, "middle", late)
        sh.travel(UP_R, self.page, 0.5, "ticket", mark="PAGE?", size=1.2)
        sh.travel(UP_R, self.page + 0.6, 0.5, "ticket", reverse=True, mark="PAGE", size=1.2)
        sh.note("EVENT PAGE (MAY BE OUT OF DATE)", BUY_R[0] - 60, 330, self.page + 1.0, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("1 ORDER ERASED", ACCENT), ("  VS  ", GRAPHITE), ("0", PEN)], 120, 300, 48,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("ANSWER BOTH SIDES VS REFUSE THE SMALLER, IN OUR TEST", 124, 352, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("DATA ON MORE THAN ONE MACHINE", True), ("LINK UP: YOU GET BOTH", True)),
                     760, 300, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, CapTheorem)
