"""Skill 103 · Semantic Versioning — "Wouldn't even start". An unpinned library jumped from 0.47 to 1.9 on a fresh
install and removed a setting the app used; major.minor.patch promise how risky an upgrade is, ranges allow patch and
minor only, and a lock file makes every install match what was tested. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LAPTOP = (220, 400, 300, 200)
SERVER = (1420, 380)
PARTS = (("MAJOR", "WILL BREAK", ACCENT), ("MINOR", "NEW, NOTHING BROKEN", PEN), ("PATCH", "FIXES ONLY", PEN))


class Semver(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.install = S("hook-2") + 0.4
        self.lock = S("how-2") + 4.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("name-2")

        # laptop and new server, each with the library's version
        x, y, w, h = LAPTOP
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
        sh.ink(lines((x - 30, y + h + 10, x + w + 30, y + h + 10)), GRAPHITE, 6, -2)
        sh.label("YOUR LAPTOP", x + w / 2, y + h + 50, -2, 24)
        sh.text([("library 0.47.3", GRAPHITE)], x + w / 2, y + 90, 30, "middle", alpha=1.0, bold=0.9)
        sh.check(x + w / 2, y + 150, S("hook-1") + 0.8, PEN, 1.0)
        sh.server(SERVER[0], SERVER[1], -2, None, 170, 210)
        sh.label("NEW SERVER", SERVER[0] + 85, SERVER[1] + 240, -2, 24)
        locked = t >= self.lock
        if t >= self.install:
            ver = "0.47.3 (LOCKED)" if locked else "1.9.0"
            sh.text([(f"library {ver}", PEN if locked else ACCENT)], SERVER[0] + 85, SERVER[1] - 40, 30, "middle",
                    alpha=1.0, bold=0.9)
            if not locked:
                sh.cross(SERVER[0] + 85, SERVER[1] + 105, self.install + 1.0, ACCENT, 1.6)
            else:
                sh.check(SERVER[0] + 85, SERVER[1] + 105, self.lock, PEN, 1.6)
        sh.arrow(lines((x + w + 60, y + 100, SERVER[0] - 40, y + 100)), self.install - 0.6, 0.5, GRAPHITE, 4)
        sh.note("FRESH INSTALL: \"ANY VERSION\"", 960, y + 70, self.install - 0.4, 24, "middle",
                sh.hide(S("how-2") + 4.0))
        sh.note("THE NEW VERSION REMOVED A SETTING YOU USED", 960, 720, S("cause-1") + 2.6, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "SemVer")

        # naming it: three numbers and what each promises
        sh.title("SEMANTIC VERSIONING", S("name-1") + 0.15)
        if phase2:
            late = sh.hide(S("payoff-1"))
            for i, (k, promise, col) in enumerate(PARTS):
                bx = 520 + i * 340
                sh.text([(("1", "9", "0")[i], col)], bx + 100, 700, 80, "middle", at=S("name-2") + 0.6 + i * 0.3,
                        alpha=late, bold=2.0)
                if i < 2:
                    sh.text(".", bx + 270, 700, 80, "middle", at=S("name-2") + 0.6, alpha=late, bold=2.0)
                sh.label(k, bx + 100, 760, S("name-2") + 0.8 + i * 0.3, 26, col=col, alpha=late)
                sh.label(promise, bx + 100, 806, S("how-1") + 0.4 + (2 - i) * 1.4, 26, alpha=late)
            sh.note("BEFORE 1.0: ANYTHING CAN CHANGE", 960, 866, S("how-1") + 5.4, 24, "middle", late)
            sh.note("ALLOW PATCH + MINOR · LOCK FILE", 960, y + 70, S("how-2") + 4.2, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0.47: ACCEPTED", PEN), ("  ·  ", GRAPHITE), ("1.9: TypeError", ACCENT)], 960, 760, 40, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("THE SAME STARTUP SETTING, IN OUR TEST", 960, 805, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("EVERY DEPENDENCY", True), ("UPDATE ON PURPOSE, WITH TESTS", True)),
                     700, 700, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Semver)
