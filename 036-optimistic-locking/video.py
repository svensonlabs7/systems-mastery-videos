"""Skill 36 · Optimistic Locking — "Alice's paragraph is gone". Bob saves a copy from before Alice's change and
overwrites it; with a version number every save says "only if it is still the version I read", Bob's stale save is
refused, and he reloads and adds his edit on top. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DOC = (800, 340, 320, 420)
ALICE, BOB = (330, 560), (1590, 560)
A_LANE = Lane((410, 560), (790, 520))
B_LANE = Lane((1510, 560), (1130, 520))
GO = 0.7


class OptimisticLocking(Video):
    start_cam = (960, 540, 1.2)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.open1, self.a1, self.b1 = S("hook-1") + 0.8, S("hook-2") + 0.6, S("hook-2") + 2.6
        self.open2 = S("how-1") + 0.4
        self.a2, self.b2 = S("how-2") + 0.4, S("how-2") + 2.0
        self.reload, self.b3 = S("how-2") + 3.6, S("how-2") + 5.0

    def page(self, t):
        """(version, alice's paragraph, bob's paragraph) on the page at time t."""
        S = self.S
        if t < S("name-1"):
            return None, self.a1 + GO <= t < self.b1 + GO, t >= self.b1 + GO
        if t < S("how-1"):
            return None, False, False
        v = 3 if t >= self.b3 + GO else 2 if t >= self.a2 + GO else 1
        return v, v >= 2, v >= 3

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the page, and what is on it
        x, y, w, h = DOC
        sh.marker(rect(x + 14, y + 14, w, h, 10), MK1, -2)
        sh.fill(rect(x, y, w, h, 10), WHITE, -2)
        sh.ink(rect(x, y, w, h, 10), GRAPHITE, 5, -2)
        sh.label("PRODUCT PAGE", x + w / 2, y + 40, -2, 26, bold=1.0)
        v, a, b = self.page(t)
        for i in range(4):
            sh.ink(lines((x + 30, y + 90 + i * 26, x + w - 30 - (i * 37) % 70, y + 90 + i * 26)), MK3, 3, -2,
                   double=False)
        yy = y + 210
        if a:
            sh.note("ALICE", x + 30, yy, None, 20)
            for i in range(3):
                sh.ink(lines((x + 30, yy + 22 + i * 24, x + w - 40 - i * 30, yy + 22 + i * 24)), PEN, 4,
                       double=False)
            yy += 110
        if b:
            sh.note("BOB", x + 30, yy, None, 20)
            for i in range(3):
                sh.ink(lines((x + 30, yy + 22 + i * 24, x + w - 40 - i * 30, yy + 22 + i * 24)), GRAPHITE, 5,
                       double=False)
        if v:
            sh.text([(f"VERSION {v}", ACCENT)], x + w / 2, y - 30, 32, "middle", bold=1.2, alpha=1.0)

        # the two teammates, opening and saving
        sh.person(*ALICE, -2, "ALICE", size=0.9)
        sh.person(*BOB, -2, "BOB", GRAPHITE, size=0.9)
        sh.dotted(A_LANE.path(), at=-2)
        sh.dotted(B_LANE.path(), at=-2)
        for o in (self.open1, self.open2):
            mark = "V1" if o == self.open2 else None
            sh.travel(A_LANE, o, GO, "ticket", reverse=True, mark=mark, size=1.3)
            sh.travel(B_LANE, o, GO, "ticket", reverse=True, mark=mark, size=1.3)
        sh.travel(A_LANE, self.a1, GO, "ticket", mark="SAVE", size=1.3)
        sh.travel(B_LANE, self.b1, GO, "ticket", mark="SAVE", size=1.3)
        sh.stamp("ALICE'S WORK: GONE", x + w / 2, y + h + 50, self.b1 + GO + 0.2, ACCENT, 26,
                 alpha=sh.hide(S("name-1")))
        sh.note("BOB'S COPY: FROM BEFORE ALICE", BOB[0], BOB[1] - 110, S("cause-1") + 0.4, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Optimistic locking")

        # naming it; then every save names the version it read
        sh.title("OPTIMISTIC LOCKING", S("name-1") + 0.15)
        sh.note("EDIT FREELY, CHECK ON SAVE", x + w / 2, y + h + 50, S("name-2") + 0.4, 26, "middle",
                sh.hide(S("how-1")))
        sh.travel(A_LANE, self.a2, GO, "ticket", mark="IF V1", size=1.3)
        sh.check(x - 40, y + 230, self.a2 + GO, PEN, 1.0, sh.hide(self.b2 + GO))
        sh.travel(B_LANE, self.b2, GO, "ticket", mark="IF V1", size=1.3)
        sh.travel(B_LANE, self.b2 + GO + 0.1, GO, "ticket", reverse=True, mark="NOW V2", col=ACCENT, size=1.3)
        sh.cross(x + w + 40, y + 230, self.b2 + GO, ACCENT, 1.0, sh.hide(self.reload))
        sh.note("REFUSED: CHANGED SINCE YOU LOOKED", BOB[0], BOB[1] - 110, self.b2 + GO + 0.2, 24, "middle",
                sh.hide(self.reload))
        sh.travel(B_LANE, self.reload, GO, "ticket", reverse=True, mark="V2", size=1.3)
        sh.note("RELOAD, ADD ON TOP", BOB[0], BOB[1] - 110, self.reload + 0.2, 26, "middle", sh.hide(S("payoff-1")))
        sh.travel(B_LANE, self.b3, GO, "ticket", mark="IF V2", size=1.3)
        sh.check(x + w + 40, y + 230, self.b3 + GO, PEN, 1.0, sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("ERASED", ACCENT), ("  VS  ", GRAPHITE), ("REFUSED, NOTHING LOST", PEN)], 120, 880, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("BOB'S STALE SAVE, IN OUR TEST", 124, 930, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("EDITS RARELY COLLIDE", True), ("ONE HOT RECORD ALL DAY: A LOCK", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, OptimisticLocking)
