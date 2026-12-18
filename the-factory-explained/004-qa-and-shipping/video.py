"""The Factory, explained · Chapter 4 · QA & Shipping — a pull request meets four judges (Thermo-Nuclear,
Ponytail-review, Tests, UX-Laws) that all run from main's own copy of the workflow, then GitHub's branch
protection blocks the merge button until every one of them is green. See ../../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
from sketch import *  # noqa: E402,F403

MERGE = (960, 190)                     # the sign the PR is trying to reach
REST = (960, 320)                      # where the PR ticket waits once it arrives
APPROACH = Lane((1560, 190), REST)      # the PR sliding in from off-frame
CAUSE_XY = (960, 470)                   # the "works on my machine" interrupt
JUDGES = [(300, "T-N", "THERMO-NUCLEAR"), (740, "PONY", "PONYTAIL-REVIEW"),
          (1180, "TEST", "TESTS"), (1620, "UX", "UX-LAWS")]
JY = 540
MAIN_BOX, PR_BOX = (180, 760, 340, 140), (620, 760, 340, 140)
GO = 1.0


class QAGate(Video):
    start_cam = (960, 330, 1.55)

    def setup(self):
        S = self.S
        self.cam(FULL, S("name-1"), 1.0)
        self.arrive = S("hook-1") + 0.5
        self.how_at = [S("how-1"), S("how-2"), S("how-3"), S("how-4")]


    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the PR sliding toward the merge sign, then waiting beneath it
        sh.sign(*MERGE, -2, "MERGE", r=70, size=28)
        sh.dotted(APPROACH.path(), at=-2, alpha=0.5)
        sh.travel(APPROACH, S("hook-1"), GO, "ticket", mark="PR", size=1.3)
        sh.ticket(*REST, 1.0, mark="PR", alpha=sh.show(self.arrive))

        # the interrupt: looked fine, wasn't — fades once the gate is named
        fade_cause = sh.hide(S("name-1"), 0.4)
        sh.cross(CAUSE_XY[0] - 90, CAUSE_XY[1], S("cause-1") + 0.3, alpha=fade_cause)
        sh.stamp("WORKS ON MY MACHINE", CAUSE_XY[0] + 40, CAUSE_XY[1], S("cause-1") + 0.5, size=26,
                 alpha=fade_cause)

        # naming it
        sh.title("THE QA GATE", S("name-1") + 0.15)

        # four judges in a row, each a round sign; each gets its own check as it's named
        for i, (x, code, full) in enumerate(JUDGES):
            at = S("name-2") + 0.3 + i * 0.12
            sh.sign(x, JY, at, code, r=80, size=34)
            sh.note(full, x, JY + 80 + 46, at + 0.5, 25, "middle")
            check_at = self.how_at[i] + 0.35
            sh.check(x + 58, JY - 58, check_at, PEN, 1.3, width=7)

        # the caveat: main's own copy of the workflow grades the PR; the PR can't edit its own referee
        cat = S("caveat-1")
        mx, my, mw, mh = MAIN_BOX
        px, py, pw, ph = PR_BOX
        sh.board(mx, my, mw, mh, cat, "MAIN'S COPY")
        sh.note("THIS IS WHAT RUNS", mx + 28, my + 96, cat + 0.6, 24)
        sh.board(px, py, pw, ph, cat + 0.15, "PR'S COPY")
        sh.note("CAN'T EDIT THE REFEREE", px + 20, py + 96, cat + 0.75, 22)
        sh.arrow(lines((px, py + ph / 2, mx + mw + 14, py + ph / 2)), cat + 1.0, 0.3)
        sh.cross((px + mx + mw) / 2, py + ph / 2, cat + 1.3, size=1.1)

        # the payoff: all four green, so the merge sign itself goes green
        pay = S("payoff-1")
        sh.check(*MERGE, pay + 0.3, PEN, 1.8, width=10)
        sh.stamp("MERGED", REST[0], REST[1] + 70, pay + 0.6, col=PEN, size=30)


if __name__ == "__main__":
    run(__file__, QAGate)
