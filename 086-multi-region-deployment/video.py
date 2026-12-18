"""Skill 86 · Multi-Region Deployment — "Missing orders after the switch". Changes cross the ocean a little behind,
so when Virginia fails the orders still in transit are lost; and when both regions edit one record, last-one-wins
drops an edit while a proper merge keeps both. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

VA, FR = (400, 520), (1520, 520)
SEA = Lane((520, 470), (1400, 470))
WAVES = (640, 1280, 640)
CARD = (720, 690, 480, 190)


class MultiRegion(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.sends = [S("hook-1") + 0.8 + i * 0.6 for i in range(10)]
        self.down = S("hook-2") + 0.4
        self.edit = S("how-2") + 2.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # two regions and the ocean
        dead = self.down <= t < S("how-1")
        sh.db(*VA, -2, None, rx=120, h=170, alpha=0.4 if dead else 1)
        sh.db(*FR, -2, None, rx=120, h=170)
        sh.label("VIRGINIA", VA[0], VA[1] + 220, -2, 28, bold=1.0, col=ACCENT if dead else GRAPHITE)
        sh.label("FRANKFURT", FR[0], FR[1] + 220, -2, 28, bold=1.0)
        if dead:
            sh.cross(VA[0], VA[1] + 80, self.down, ACCENT, 2.0)
        x0, x1, wy = WAVES
        for k in range(2):
            sh.ink(lines(*[(x0 + i * 80, wy + k * 30, x0 + i * 80 + 40, wy + k * 30 - 12) for i in range(8)],
                         *[(x0 + i * 80 + 40, wy + k * 30 - 12, x0 + i * 80 + 80, wy + k * 30) for i in range(8)]),
                   MK2, 3, -2, double=False)
        sh.dotted(SEA.path(), at=-2)

        # orders copied across, a little behind; the ones in transit when Virginia dies are lost
        copied = lost = 0
        for s in self.sends:
            arrive = s + 2.2
            if s >= self.down:
                break
            if arrive <= self.down:
                sh.travel(SEA, s, 2.2, "ticket", size=1.0)
                copied += t >= arrive
            else:
                lost += 1
                p = prog(t, s, 2.2)
                if 0 < p and t < self.down + 0.6:
                    px, py = SEA.at(SEA.len * min(p, prog(self.down, s, 2.2)))
                    sh.ticket(px, py + 60 * prog(t, self.down, 0.6), 1.0, 1 - prog(t, self.down, 0.6))
        early = sh.hide(S("name-1"))
        if t >= self.down + 0.6:
            sh.stamp("ORDERS LOST IN TRANSIT", 960, 360, self.down + 0.8, ACCENT, 26, alpha=early)
        sh.note("COPIES TRAVEL A LITTLE BEHIND", 960, 760, S("cause-1") + 0.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Multi-region")

        # naming it; the copy delay; then two edits to one record
        sh.title("MULTI-REGION DEPLOYMENT", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= S("how-1"):
            sh.dimension(560, 1360, 420, "COPY DELAY = DATA YOU CAN LOSE", S("how-1") + 0.6, late)
        if t >= S("how-2"):
            cx, cy, cw, ch = CARD
            sh.board(cx, cy, cw, ch, S("how-2") + 0.4, "PROFILE OF ANA", late)
            sh.travel(Lane((VA[0] + 100, VA[1] + 160), (cx - 10, cy + 100)), self.edit, 0.8, "ticket",
                      mark="PHONE", size=1.0)
            sh.travel(Lane((FR[0] - 100, FR[1] + 160), (cx + cw + 10, cy + 100)), self.edit, 0.8, "ticket",
                      mark="ADDRESS", size=1.0)
            lww = self.edit + 1.0 <= t < self.edit + 3.4
            if lww:
                sh.text([("LATER WINS: ADDRESS ONLY", ACCENT)], cx + 30, cy + 110, 26, alpha=late, bold=0.9)
                sh.note("PHONE CHANGE: GONE", cx + 30, cy + 160, self.edit + 1.6, 22, alpha=late)
            elif t >= self.edit + 3.4:
                sh.text([("MERGED: PHONE + ADDRESS", PEN)], cx + 30, cy + 110, 26, at=self.edit + 3.4, alpha=late,
                        bold=0.9)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("DELAY 3: 3 LOST", ACCENT), ("  ·  ", GRAPHITE), ("MERGE: BOTH KEPT", PEN)], 960, 300, 36,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("GLOBAL USERS, OR A REGION CAN'T STOP YOU", True), ("MOST APPS: ONE REGION + BACKUPS", False)),
                     620, 740, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, MultiRegion)
