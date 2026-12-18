"""Skill 68 · IAM — "The photo helper had the admin key". A helper that only saves images holds a key that can do
everything, so its compromise opens every door; a narrow key per job does the same work, and a stolen copy opens one
door. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DOORS = ("SAVE IMAGES", "READ SECRETS", "MERGE CODE", "PUSH TO MAIN", "CHANGE SETTINGS", "ROTATE KEYS", "DELETE ALL")
DX0, DY, DW, DH, GAP = 560, 380, 150, 220, 22
HELPER = (240, 490)


def key(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(circle(x - 22 * s, y, 14 * s), col, 5, alpha=alpha, double=False)
    sh.ink(lines((x - 8 * s, y, x + 30 * s, y), (x + 20 * s, y, x + 20 * s, y + 10 * s),
                 (x + 30 * s, y, x + 30 * s, y + 12 * s)), col, 5, alpha=alpha, double=False)


class Iam(Video):
    start_cam = (960, 520, 1.05)

    def setup(self):
        S = self.S
        self.hacked = S("hook-2") + 2.4
        self.open_all = S("cause-1") + 3.4
        self.narrow = S("how-1") + 3.2
        self.stolen2 = S("how-2") + 0.8

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the photo helper and its key
        sh.robot(*HELPER, -2, "PHOTO HELPER", ACCENT if (self.hacked <= t < S("how-1") or t >= self.stolen2)
                 else GRAPHITE)
        admin = not phase2 or t < self.narrow
        key(sh, HELPER[0] + 170, HELPER[1] + 40, 1.4, ACCENT if admin else PEN)
        sh.label("ADMIN KEY" if admin else "SAVE-IMAGES KEY", HELPER[0] + 180, HELPER[1] - 20, None, 22,
                 col=ACCENT if admin else PEN)

        # the seven doors
        n_open = 0
        for i, name in enumerate(DOORS):
            x = DX0 + i * (DW + GAP)
            if not phase2:
                opened = (i == 0 and t >= S("hook-1") + 1.6) or t >= self.open_all + i * 0.15
            else:
                opened = (i == 0 and t >= self.narrow + 0.6) or (i == 0 and t >= self.stolen2)
            n_open += opened
            col = (PEN if i == 0 else ACCENT) if opened else GRAPHITE
            if opened:
                sh.fill(poly((x, DY), (x + DW * 0.55, DY + 20), (x + DW * 0.55, DY + DH + 20), (x, DY + DH)), MK1)
                sh.ink(poly((x, DY), (x + DW * 0.55, DY + 20), (x + DW * 0.55, DY + DH + 20), (x, DY + DH)), col, 4,
                       double=False)
            sh.ink(rect(x, DY, DW, DH, 6), col, 4, -2, double=False)
            sh.label(name, x + DW / 2, DY + DH + 40, -2, 18, col=col)
        if phase2 and t >= self.stolen2:
            sh.note("STOLEN: ONE DOOR, NOT SEVEN", 1160, 330, self.stolen2 + 0.4, 26, "middle",
                    sh.hide(S("payoff-1")))
        sh.stamp("HACKED", HELPER[0], HELPER[1] - 60, self.hacked, ACCENT, 26, alpha=sh.hide(S("name-1")))
        sh.note("ONE LEAK, EVERY POWER", 1160, 330, self.open_all + 0.6, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Access")

        # naming it
        sh.title("IDENTITY & ACCESS", S("name-1") + 0.15)
        sh.note("ONLY WHAT ITS JOB NEEDS", HELPER[0] + 60, HELPER[1] + 220, self.narrow, 24, "middle",
                sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("7 OF 7", ACCENT), ("  VS  ", GRAPHITE), ("1 OF 7", PEN)], 1160, 820, 52, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("ACTIONS A STOLEN KEY ALLOWS, IN OUR TEST", 1160, 870, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("EVERY SERVICE, SCRIPT, TEAMMATE", True), ("SHARED ADMIN KEY? SPLIT IT, ONE PER JOB", True)),
                     700, 760, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Iam)
