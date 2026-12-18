"""Skill 104 · Infrastructure as Code — "Nobody remembers the steps". A server built by hand can't be rebuilt, and a
setup script run twice creates everything twice; a file describing the end state, applied by a tool that changes only
the difference, is a no-op the second time and puts back hand edits. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

FILE = (180, 340, 460, 380)
WORLD = (1000, 340, 760, 380)
WANT = (("SERVER", "web"), ("DATABASE", "main"), ("PORT", "443"))


class Iac(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.run1, self.run2 = S("cause-1") + 1.2, S("cause-1") + 4.4
        self.apply1 = S("how-1") + 4.0
        self.apply2 = S("how-2") + 1.0
        self.drift = S("how-2") + 3.0
        self.fix = S("how-2") + 4.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        wx, wy, ww, wh = WORLD
        sh.board(wx, wy, ww, wh, -2, "WHAT EXISTS")

        if not phase2:
            # the hand-built server, then a script that duplicates
            sh.server(wx + 80, wy + 100, -2, None, 120, 150)
            sh.label("HAND-BUILT", wx + 140, wy + 290, -2, 22)
            sh.note("STEPS: ???", wx + 140, wy + 330, S("hook-2") + 0.6, 26, "middle", sh.hide(S("name-1")))
            for k, at in enumerate((self.run1, self.run2)):
                if t >= at:
                    for j in range(2):
                        sh.db(wx + 320 + k * 220 + j * 0, wy + 120 + j * 120, at + j * 0.2, None, rx=50, ry=12, h=60,
                              col=ACCENT if k else GRAPHITE)
            if t >= self.run2:
                sh.stamp("CREATED TWICE", wx + ww / 2 + 100, wy + wh + 50, self.run2 + 0.4, ACCENT, 26,
                         alpha=sh.hide(S("name-1")))
            fx, fy, fw, fh = FILE
            if t >= S("cause-1"):
                sh.board(fx, fy, fw, fh, S("cause-1") + 0.2, "setup.sh", sh.hide(S("name-1")))
                for i, st in enumerate(("create server", "create database", "open port 443")):
                    sh.text(st, fx + 30, fy + 110 + i * 46, 28, at=S("cause-1") + 0.4 + i * 0.2,
                            alpha=sh.hide(S("name-1")), bold=0.6)
        else:
            late = sh.hide(S("payoff-1"))
            fx, fy, fw, fh = FILE
            sh.board(fx, fy, fw, fh, S("how-1") + 0.2, "infra file: END STATE", late)
            for i, (k, v) in enumerate(WANT):
                sh.text(f"{k}: {v}", fx + 30, fy + 110 + i * 46, 30, at=S("how-1") + 0.4 + i * 0.3, alpha=late,
                        bold=0.8)
            sh.arrow(lines((fx + fw + 20, fy + fh / 2, wx - 20, wy + wh / 2)), S("how-1") + 2.0, 0.4, PEN, 5, late)
            sh.note("ONLY THE DIFFERENCE", (fx + fw + wx) / 2, fy + fh / 2 - 30, S("how-1") + 2.4, 24, "middle",
                    late)
            if t >= self.apply1:
                sh.server(wx + 80, wy + 100, self.apply1, None, 120, 150)
                sh.db(wx + 360, wy + 130, self.apply1 + 0.2, None, rx=60, ry=14, h=80)
                port = "443" if not (self.drift <= t < self.fix) else "8080 (HAND EDIT)"
                sh.text([(f"PORT {port}", ACCENT if "8080" in port else PEN)], wx + 300, wy + 300, 30,
                        at=self.apply1 + 0.4, bold=0.9)
            if self.apply2 <= t < self.apply2 + 1.8:
                sh.note("RUN AGAIN: 0 CHANGES", wx + ww / 2, wy + wh + 50, None, 28, "middle")
            if t >= self.fix:
                sh.note("NEXT RUN: PUT BACK", wx + ww / 2, wy + wh + 50, self.fix, 28, "middle", late)
        sh.title_block(S("cause-1") + 0.4, self.number, "Infra as code")
        sh.title("INFRASTRUCTURE AS CODE", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("SCRIPT x2: 2 COPIES", ACCENT), ("  ·  ", GRAPHITE), ("END STATE x2: 1, NO CHANGES", PEN)], 960,
                800, 34, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("ANYTHING YOU'D NEED TO REBUILD", True), ("REVIEW THE PLAN BEFORE APPLYING", True)),
                     FILE[0], FILE[1] + 60, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Iac)
