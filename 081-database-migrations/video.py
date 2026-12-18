"""Skill 81 · Database Migrations — "Task became prompt". Renaming a column in one step breaks the old version still
running and the rollback; expand/contract adds the new column beside the old, writes both and backfills in batches,
moves readers, and removes the old column last. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

TABLE = (760, 340, 700, 420)
OLD, NEW = (260, 460), (260, 740)
ROWS = 6
STEPS = ("1 EXPAND", "2 WRITE BOTH + COPY", "3 MOVE READERS", "4 CONTRACT")


class Migrations(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.rename = S("hook-1") + 2.6
        h1, h2 = S("how-1"), S("how-2")
        self.s = [h1 + 1.0, h1 + 3.6, h2 + 0.6, h2 + 3.2]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        x, y, w, h = TABLE

        # the table and its columns
        sh.board(x, y, w, h, -2, "RUNS TABLE")
        cols = []
        if not phase2:
            cols = [("prompt" if t >= self.rename else "task", 0)]
        else:
            if t < self.s[3]:
                cols.append(("task", 0))
            if t >= self.s[0]:
                cols.append(("prompt", 1 if t < self.s[3] else 0))
        for name, k in cols:
            cx = x + 60 + k * 320
            col = PEN if name == "prompt" else GRAPHITE
            sh.text([(name, col)], cx, y + 100, 34, alpha=1.0, bold=1.2)
            for r in range(ROWS):
                ry = y + 150 + r * 42
                filled = name == "task" or (not phase2) or (t >= self.s[1] + r * 0.3)
                if filled:
                    sh.ink(lines((cx, ry, cx + 220 - (r * 37) % 80, ry)), MK3 if name == "task" else PEN, 4,
                           double=False)

        # the old and new versions of the app, writing
        sh.app(OLD[0] - 110, OLD[1] - 80, -2, "OLD VERSION", w=220, h=150)
        sh.app(NEW[0] - 110, NEW[1] - 80, -2, "NEW VERSION", w=220, h=150)
        early = not phase2
        if early:
            for k in range(8):
                s = S("hook-1") + 0.8 + k * 1.2
                if s > S("how-1"):
                    break
                lane = Lane((OLD[0] + 120, OLD[1]), (x - 10, y + 100))
                sh.travel(lane, s, 0.6, "ticket", mark="task", size=1.1)
                if s + 0.6 >= self.rename:
                    sh.travel(lane, s + 0.6, 0.5, "ticket", reverse=True, mark="ERROR", col=ACCENT, size=1.1)
            sh.stamp("NO COLUMN NAMED task", x + w / 2, y + h + 60, self.rename + 1.0, ACCENT, 24,
                     alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Migrations")

        # naming it; the steps
        sh.title("DATABASE MIGRATIONS", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        if phase2:
            for i, (label, at) in enumerate(zip(STEPS, self.s)):
                done = t >= at
                sh.text([(label, PEN if done else MK3)], x + w + 40, y + 60 + i * 64, 28, at=S("how-1") + 0.4,
                        alpha=late, bold=0.9 if done else 0.4)
            lane_o = Lane((OLD[0] + 120, OLD[1]), (x - 10, y + 120))
            lane_n = Lane((NEW[0] + 120, NEW[1]), (x - 10, y + 200))
            for k in range(10):
                s = S("how-1") + 1.2 + k * 1.1
                if s < self.s[3] - 0.6:
                    sh.travel(lane_o, s, 0.6, "ticket", mark="task", size=1.0)
                sh.travel(lane_n, s + 0.3, 0.6, "ticket", mark="both" if s < self.s[2] else "prompt", col=MK1,
                          size=1.0)
            sh.note("OLD VERSION GONE", OLD[0], OLD[1] + 110, self.s[3] - 0.4, 22, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("ONE STEP: BROKE OLD CODE", ACCENT), ("  ·  ", GRAPHITE), ("BATCHES: 0 WRITES FAILED", PEN)],
                x + w / 2, 860, 32, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("ANY CHANGE TO STORED DATA", True), ("TEST ON A COPY OF REAL DATA", True)),
                     x, y + h + 50, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Migrations)
