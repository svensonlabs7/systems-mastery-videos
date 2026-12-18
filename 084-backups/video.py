"""Skill 84 · Backups — "Success, every night". A year of nightly "success" checks only that a file exists, and the
archive will not open the day it is needed; three copies on two kinds of storage with one off-site, and an automatic
test restore compared with the original. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LOG = (160, 320, 560, 470)
COPIES = ((1000, 520, "THE APP"), (1300, 520, "BACKUP DISK"), (1600, 520, "CLOUD, ELSEWHERE"))


class Backups(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.need = S("hook-2") + 1.2
        self.copies = S("how-1") + 0.6
        self.restore = S("how-2") + 1.2

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the nightly log
        x, y, w, h = LOG
        sh.board(x, y, w, h, -2, "NIGHTLY BACKUP LOG", sh.hide(S("where-1")))
        rows = ("JAN: SUCCESS", "MAR: SUCCESS", "JUN: SUCCESS", "SEP: SUCCESS", "DEC: SUCCESS")
        for i, r in enumerate(rows):
            sh.text([(r, PEN)], x + 40, y + 100 + i * 52, 28, at=S("hook-1") + 0.4 + i * 0.3, bold=0.8,
                    alpha=sh.hide(S("how-2")))
        sh.note("CHECK: \"IS THE FILE THERE?\"", x + w / 2, y + h + 50, S("cause-1") + 0.4, 26, "middle",
                sh.hide(S("how-2")))

        # the day you need it
        early = sh.hide(S("how-1"))
        sh.ticket(1200, 520, 2.4, early * sh.show(self.need - 0.4), "BACKUP.TAR", w=170)
        sh.stamp("WON'T OPEN", 1200, 640, self.need, ACCENT, 32, alpha=early)
        sh.note("NEVER ONCE RESTORED", 1200, 720, S("cause-1") + 2.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Backups")

        # naming it; three copies, two kinds, one elsewhere
        sh.title("BACKUPS", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if phase2:
            for i, (cx, cy, label) in enumerate(COPIES):
                at = self.copies + i * 0.6
                if i == 2:
                    sh.ink(arc(cx, cy - 10, 60, 180, 180), GRAPHITE, 5, at, 0.4, late, double=False)
                    sh.ink(lines((cx - 90, cy + 20, cx + 90, cy + 20)), GRAPHITE, 5, at + 0.2, 0.3, late,
                           double=False)
                    sh.ink(arc(cx - 60, cy + 10, 30, 180, 180), GRAPHITE, 5, at + 0.2, 0.3, late, double=False)
                else:
                    sh.db(cx, cy - 60, at, None, rx=70, h=100, alpha=late)
                sh.label(label, cx, cy + 90, at + 0.2, 22, alpha=late)
            sh.text([("3 COPIES · 2 KINDS OF STORAGE · 1 ELSEWHERE", PEN)], 1300, 380, 28, "middle",
                    at=self.copies + 1.8, alpha=late, bold=1.0)

        # the test restore
        if t >= S("how-2"):
            rows = ("UNPACK INTO A SCRATCH FOLDER", "COMPARE WITH THE ORIGINAL")
            for i, r in enumerate(rows):
                sh.check(x + 40, y + 100 + i * 60 - 8, self.restore + i * 1.0, PEN, 0.7, late)
                sh.text(r, x + 80, y + 100 + i * 60, 28, at=self.restore + i * 1.0, alpha=late, bold=0.7)
            sh.text([("DEC BACKUP: RESTORE FAILED", ACCENT)], x + 40, y + 260, 28, at=self.restore + 2.4, alpha=late,
                    bold=1.0)
            sh.note("CAUGHT TONIGHT, NOT ON THE BAD DAY", x + w / 2, y + h + 50, self.restore + 3.0, 24, "middle",
                    late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("FILE CHECK: OK", ACCENT), ("  VS  ", GRAPHITE), ("TEST RESTORE: FAILED", PEN)], 1300, 860, 32,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("A DAMAGED BACKUP, IN OUR TEST", 1300, 900, S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("DATA SOMEONE WOULD MISS", True), ("KEYS AND SETTINGS TOO", True)),
                     160, 380, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Backups)
