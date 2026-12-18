"""Skill 52 · Blue-Green Deployment — "Marked crashed while running". The new copy's startup cleanup, sharing the old
copy's database, marks blue's live orders as crashed; a switch moves all traffic to green and back again, and both
copies are made safe to run side by side. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

USERS = (180, 560)
ROUTER = (560, 560)
BLUE, GREEN = (1000, 320), (1000, 660)
SW_, SH_ = 150, 170
DB = (1560, 470)
TO_R = Lane((260, 560), (520, 560))
TO = {"B": Lane((600, 540), (BLUE[0] - 10, BLUE[1] + SH_ / 2)), "G": Lane((600, 580), (GREEN[0] - 10, GREEN[1] + SH_ / 2))}
DBL = {"B": Lane((BLUE[0] + SW_ + 10, BLUE[1] + SH_ / 2), (DB[0] - 150, DB[1] + 60)),
       "G": Lane((GREEN[0] + SW_ + 10, GREEN[1] + SH_ / 2), (DB[0] - 150, DB[1] + 150))}


class BlueGreen(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        self.green_up = S("hook-2") + 0.3
        self.mark = S("hook-2") + 1.4
        self.flip, self.back = S("how-1") + 2.6, S("how-1") + 5.2
        self.flip2 = S("how-2") + 4.6

    def side(self, t):
        if self.flip <= t < self.back or t >= self.flip2:
            return "G"
        return "B"

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # users, the switch, two copies, one shared database
        sh.person(*USERS, -2, "USERS", size=0.9)
        sh.dotted(TO_R.path(), at=-2)
        rx, ry = ROUTER
        sh.fill(circle(rx, ry, 44), WHITE, -2)
        sh.ink(circle(rx, ry, 44), GRAPHITE, 5, -2, double=False)
        side = self.side(t)
        sh.c.save()
        sh.c.rotate(-30 if side == "B" else 30, rx, ry)
        sh.ink(lines((rx - 20, ry, rx + 40, ry)), ACCENT, 8, double=False)
        sh.c.restore()
        sh.label("SWITCH", rx, ry + 80, -2, 26)
        for k, (x, y), col, name in (("B", BLUE, PEN, "BLUE: OLD"), ("G", GREEN, "#2E8B57", "GREEN: NEW")):
            at = -2 if k == "B" else self.green_up
            sh.server(x, y, at, None, SW_, SH_)
            sh.fill(rect(x - 6, y - 6, 18, SH_ + 12, 4), col, at, alpha=0.8)
            sh.label(name, x + SW_ / 2, y + SH_ + 34, at, 26, col=col)
            sh.dotted(TO[k].path(), at=at, alpha=1.0 if side == k else 0.3)
            sh.dotted(DBL[k].path(), at=at)
        sh.db(*DB, -2, "SHARED DATABASE", rx=150, h=220)

        # live traffic goes wherever the switch points
        for i in range(30):
            s = S("hook-1") + 0.4 + i * 0.7
            if s > S("where-1"):
                break
            sh.travel(TO_R, s, 0.4, "dot", PEN, size=0.6)
            sh.travel(TO[self.side(s + 0.4)], s + 0.4, 0.5, "dot", PEN, size=0.6)

        # the new copy's startup marks blue's live orders as crashed
        sh.travel(DBL["G"], self.mark - 0.6, 0.6, "ticket", mark="CLEANUP", col=ACCENT, size=1.1)
        early = sh.hide(S("name-1"))
        sh.text([("ORDER 812: CRASHED?", ACCENT)], DB[0], DB[1] + 140, 26, "middle", at=self.mark, alpha=early,
                bold=0.9)
        sh.note("STILL RUNNING ON BLUE", BLUE[0] + SW_ / 2, BLUE[1] - 40, self.mark + 0.4, 24, "middle", early)
        sh.note("SHARED. GREEN THINKS IT'S ALONE", DB[0], DB[1] - 60, S("cause-1") + 1.2, 22, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Blue-green")

        # naming it; test green, flip, flip back; then make both copies safe side by side
        sh.title("BLUE-GREEN DEPLOYMENT", S("name-1") + 0.15)
        sh.note("TEST GREEN WHILE BLUE SERVES", GREEN[0] + SW_ / 2, GREEN[1] + SH_ + 70, S("how-1") + 0.4, 22,
                "middle", sh.hide(self.flip))
        sh.note("FLIPPED", rx, ry - 70, self.flip, 26, "middle", sh.hide(self.back))
        sh.note("BACK IN A SECOND", rx, ry - 70, self.back, 26, "middle", sh.hide(S("how-2")))
        late = sh.hide(S("payoff-1"))
        sh.note("NO \"I'M ALONE\" STARTUP STEP", DB[0], DB[1] - 60, S("how-2") + 1.2, 22, "middle", late)
        sh.note("BLUE FINISHES ITS WORK, THEN STOPS", BLUE[0] + SW_ / 2, BLUE[1] - 40, S("how-2") + 3.2, 22, "middle",
                late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("MARKED CRASHED", ACCENT), ("  VS  ", GRAPHITE), ("NO COLLISION", PEN)], 100, 860, 40,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("A LIVE ORDER, SHARED STATE VS FIXED, IN OUR TEST", 104, 904, S("payoff-1") + 1.0, 20, alpha=fade)
        sh.checklist((("ROLLBACK IN SECONDS", True), ("DATABASE CHANGES FIRST, BOTH VERSIONS", True)),
                     100, 820, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, BlueGreen)
