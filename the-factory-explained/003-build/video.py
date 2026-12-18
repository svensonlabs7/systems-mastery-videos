"""The Factory, explained · Ch. 3 · Build — one Claude Code agent writes the change inside a locked OpenHands
sandbox, one run at a time, with no GitHub key inside the box and egress locked down; Ponytail keeps the diff to
the smallest change that solves the ask. See ../../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
from sketch import *  # noqa: E402,F403

BOX = (680, 140, 560, 560)                     # the sandbox board: x, y, w, h
BRANCH_LANE = Lane((BOX[0] + BOX[2], 320), (1480, 280))     # sandbox edge -> adapter
PR_LANE = Lane((1480, 280), (1650, 280))                    # adapter -> the PR board
SHORTCUT_LANE = Lane((BOX[0] + BOX[2], 500), (1480, 560))   # the forbidden direct push


class Build(Video):
    start_cam = FULL

    def setup(self):
        S = self.S
        self.branch_t0 = S("how-2") + 0.1
        self.pr_t0 = self.branch_t0 + 1.1

    def board(self, sh):
        S, E = self.S, self.E

        # -- hook/cause: a new coder standing right next to the real app, too close for comfort
        zone_a = sh.hide(S("name-1"))
        sh.robot(360, 230, S("hook-1"), "NEW CODER", alpha=zone_a)
        sh.server(560, 190, S("hook-1") + 0.3, "REAL APP", alpha=zone_a)
        sh.note("A REAL PASSWORD + INTERNET ACCESS", 210, 140, S("hook-2"), 28, alpha=zone_a)
        sh.cross(635, 285, S("cause-1") + 0.3, size=2.2, alpha=zone_a)
        sh.note("ONE WRONG COMMAND...", 460, 430, S("cause-1") + 0.5, 28, "middle", alpha=zone_a)

        # -- name: the hero shot, a sealed sandbox with one coder inside
        x, y, w, h = BOX
        sh.title("SANDBOX", S("name-1"), x=120, y=172)
        sh.board(x, y, w, h, S("name-1") + 0.3, "SANDBOX")
        sh.robot(x + w / 2, y + 160, S("name-2") + 0.3, "CLAUDE CODE")

        # -- how: no key inside, and only a branch (never the box itself) leaves it
        sh.note("NO GITHUB KEY IN THE BOX", x + 40, y + 110, S("how-1") + 0.4, 26, alpha=1.0)
        sh.sign(1480, 280, S("how-2"), "ADAPTER", r=60, size=26)
        sh.board(1650, 190, 240, 190, S("how-2") + 0.2, "PULL REQUEST")
        sh.travel(BRANCH_LANE, self.branch_t0, 1.0, what="ticket", mark="BRANCH")
        sh.travel(PR_LANE, self.pr_t0, 0.8, what="ticket", mark="PR")
        sh.note("ONLY THE ADAPTER OPENS A PR", 1430, 420, self.pr_t0 + 0.1, 26, alpha=1.0)

        # -- caveat: Ponytail keeps the diff small
        sh.checklist((("SMALLEST CHANGE — YES", True), ("EXTRA FEATURES — NO", False)),
                      x + 20, y + h + 60, S("caveat-1") + 0.1, 1.0)

        # -- payoff: it lands as a normal pull request, reviewed, never a direct push
        sh.stamp("REVIEW ME", 1770, 285, S("payoff-1") + 0.3, size=26)

        # -- where: the shortcut nobody is allowed to take
        sh.sign(1480, 560, S("where-1"), "MAIN", r=60, size=26)
        sh.dotted(SHORTCUT_LANE.path(), ACCENT, 5, S("where-1") + 0.2, 0.6)
        sh.cross(1080, 500, S("where-1") + 0.9, size=1.3)
        sh.note("NO DIRECT PUSH TO MAIN", 900, 600, S("where-1") + 1.1, 26)


if __name__ == "__main__":
    run(__file__, Build)
