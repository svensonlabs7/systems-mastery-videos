"""Skill 108 · Dependency Hell — "No solution found". A new library needs shared v1 while another needs v2, so nothing
installs; underneath pinned versions the deeper packages drift between installs. Lock the whole resolved tree, give
conflicting tools their own environments, and depend on less. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (960, 330)
LIBS = ((620, 520, "OLD LIBRARY"), (1300, 520, "NEW LIBRARY"))
SHARED = (960, 740)


def node(sh, x, y, label, col=GRAPHITE, at=-2, alpha=1.0, w=300):
    sh.fill(rect(x - w / 2, y - 36, w, 72, 12), WHITE, at, alpha=alpha)
    sh.ink(rect(x - w / 2, y - 36, w, 72, 12), col, 4, at, 0.3, alpha, double=False)
    sh.label(label, x, y + 9, at, 30, col=col, alpha=alpha, bold=1.0)


class DependencyHell(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.add = S("hook-1") + 0.8
        self.lock = S("how-1") + 2.4
        self.split = S("how-2") + 2.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= self.split

        # the tree
        node(sh, *APP, "YOUR APP", w=240)
        for i, (lx, ly, name) in enumerate(LIBS):
            at = -2 if i == 0 else self.add
            node(sh, lx, ly, name, PEN if i == 1 else GRAPHITE, at)
            sh.ink(lines((APP[0], APP[1] + 36, lx, ly - 36)), GRAPHITE, 3, at, 0.3, double=False)
        sx, sy = SHARED
        if not phase2:
            need = (("NEEDS SHARED v2", LIBS[0]), ("NEEDS SHARED v1", LIBS[1]))
            for i, (txt, (lx, ly, _)) in enumerate(need):
                at = S("cause-1") + 0.6 + i * 2.0
                sh.ink(lines((lx, ly + 36, sx + (-80 if i == 0 else 80), sy - 36)), ACCENT if t >= S("cause-1") + 4.4
                       else GRAPHITE, 3, at, 0.3, double=False)
                sh.note(txt, lx, ly + 84, at, 28, "middle", sh.hide(self.split))
            node(sh, sx, sy, "SHARED: v1 OR v2?", ACCENT if t >= S("cause-1") + 4.4 else GRAPHITE, S("cause-1") + 0.6,
                 w=380)
        else:
            late = sh.hide(S("where-1"))
            for i, (lx, ly, name) in enumerate(LIBS):
                ex = lx + (-60 if i == 0 else 60)
                sh.ink(lines((lx, ly + 36, ex, sy - 36)), PEN, 3, self.split, 0.3, late, double=False)
                node(sh, ex, sy, f"SHARED v{2 - i}", PEN, self.split + 0.2, late, w=220)
                sh.dotted(rect(lx - 200, ly - 70, 400 if i else 400, 350, 16), PEN, 3, self.split + 0.4, 0.5, late)
            sh.note("SEPARATE ENVIRONMENTS", 960, 860, self.split + 0.6, 26, "middle", sh.hide(S("payoff-1")))
        sh.stamp("NO SOLUTION FOUND", APP[0], APP[1] - 90, S("hook-2") + 0.6, ACCENT, 28, alpha=sh.hide(S("name-1")))

        # drift, and the lock file
        if S("cause-2") <= t < S("how-2"):
            day = int((t - S("cause-2")) * 1.5) % 3
            if t < self.lock:
                sh.note(f"DAY {day + 1}: deeper package {('3.1', '3.4', '4.0')[day]}", 1640, 330, None, 32, "middle")
            else:
                sh.note("LOCKED: deeper package 3.1", 1640, 330, self.lock, 32, "middle")
        sh.title_block(S("cause-1") + 0.4, self.number, "Dependency hell")
        sh.title("DEPENDENCY HELL", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("SAME PINS: DIFFERENT EACH DAY", ACCENT), ("  ·  ", GRAPHITE), ("FULL LOCK: IDENTICAL", PEN)], 960, 870,
                34, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("EVERY APP: A LOCK FILE", True), ("UPGRADE ON PURPOSE, WITH TESTS", True)),
                     700, 680, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, DependencyHell)
