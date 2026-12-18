"""Skill 7 · Docker — "Works on my laptop". The server had a different version of one ingredient; a sealed, layered
box carries the app and its exact ingredients to every machine, reuses unchanged layers, and keeps data outside.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PAD = 800                                     # the machines' platforms
MACHINES = ((360, "YOUR LAPTOP", "1.2"), (960, "TESTS", "1.2"), (1560, "SERVER", "2.0"))
BOX = (810, 290, 300, 90)                     # the hero box: x, top, width, layer height
LAYERS = (("YOUR CODE", WHITE), ("INGREDIENTS 1.2", MK1), ("BASE SYSTEM", MK2))
COPY = 0.4                                    # a box copy's scale on a machine


class Docker(Video):
    start_cam = (460, 690, 2.2)

    def setup(self):
        S = self.S
        self.cam((1480, 690, 2.2), S("hook-2"), 0.9)
        self.cam(FULL, S("cause-1"), 1.0)
        self.change = S("how-2") + 3.0           # a small code change rebuilds only the top layer

    def jar(self, sh, x, y, label, at, alpha=1.0):
        sh.fill(rect(x - 24, y - 56, 48, 56, 8), WHITE, at, alpha=alpha)
        sh.marker(rect(x - 24, y - 56, 48, 56, 8), MK1, at + 0.3, alpha=alpha)
        sh.ink(rect(x - 24, y - 56, 48, 56, 8), GRAPHITE, 4, at, 0.3, alpha, double=False)
        sh.ink(rect(x - 28, y - 68, 56, 12, 3), GRAPHITE, 4, at + 0.1, 0.2, alpha, double=False)
        sh.label(label, x, y - 24, at + 0.3, 22, alpha=alpha, bold=0.8)

    def box(self, sh, at, alpha=1.0, flash=0.0):
        """The sealed box: three stacked layers, slow ones at the bottom, with orange tape sealing the lid."""
        x, y, w, lh = BOX
        for i, (name, col) in enumerate(LAYERS):
            ly = y + i * lh
            sh.fill(rect(x, ly, w, lh), col, at + 0.1 * (2 - i), alpha=alpha)
            sh.ink(box(x, ly, w, lh, over=6), GRAPHITE, 5, at + 0.1 * (2 - i), 0.4, alpha)
            sh.label(name, x + w / 2, ly + lh / 2 + 4, at + 0.4 + 0.1 * (2 - i), 28, alpha=alpha)
        if flash > 0:
            sh.fill(rect(x + 4, y + 4, w - 8, lh - 8), ACCENT, alpha=alpha * flash * 0.5)
        sh.fill(rect(x - 12, y - 20, w + 24, 16, 3), ACCENT, at + 1.2, alpha=alpha)
        sh.ink(rect(x - 12, y - 20, w + 24, 16, 3), ACCENT_DARK, 2.5, at + 1.2, 0.2, alpha, double=False)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # three machines, each with your app and its own copy of one ingredient
        before = sh.hide(S("how-1") + 0.6, 0.4)
        for cx, name, ver in MACHINES:
            sh.guide(lines((cx - 190, PAD, cx + 190, PAD)), -2)
            sh.marker(rect(cx - 160, PAD, 320, 18), MK2, -2)
            sh.ink(box(cx - 160, PAD, 320, 18, over=8), GRAPHITE, 5, -2)
            sh.label(name, cx, PAD + 56, -2, 30)
            sh.app(cx - 110, PAD - 140, -2, None, w=150, h=140, ground=False, alpha=before)
            self.jar(sh, cx + 110, PAD, ver, -2, before)
        sh.check(360 + 60, PAD - 230, S("hook-1") + 0.6, PEN, 1.2, before)
        sh.stamp("CRASH", 1560 - 35, PAD - 80, S("hook-2") + 1.4, ACCENT, 30, alpha=before)
        sh.ink(loop(1670, PAD - 30, 52, 50, grow=0.05), ACCENT, 5, S("cause-1") + 1.4, 0.4, before, double=False)
        sh.note("SAME INGREDIENT, DIFFERENT VERSION", 1560, PAD - 290, S("cause-1") + 1.8, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.6, self.number, "Docker")

        # naming it, and the box
        sh.title("CONTAINER", S("name-1") + 0.15)
        x, y, w, lh = BOX
        self.box(sh, S("name-2") + 0.2, flash=prog(t, self.change, 0.2) - prog(t, self.change + 0.9, 0.3))

        # the same box goes to every machine
        for i, (cx, name, ver) in enumerate(MACHINES):
            t0 = S("how-1") + 0.3 + i * 0.3
            p = ease_in_out(prog(t, t0, 1.0))
            if p <= 0:
                continue
            bx, by = lerp(x + w / 2, cx, p), lerp(y + 1.5 * lh, PAD - 1.5 * lh * COPY, p)
            sh.c.save()
            sh.c.translate(bx, by)
            sh.c.scale(COPY, COPY)
            sh.c.translate(-(x + w / 2), -(y + 1.5 * lh))
            self.box(sh, -2)
            sh.c.restore()
            sh.check(cx + 100, PAD - 120, t0 + 1.1, PEN, 1.0)

        # layers: a code change rebuilds only the top; the slow ones are reused
        sh.note("SLOW INGREDIENTS FIRST, YOUR CODE LAST", x + w / 2, y + 3 * lh + 46, S("how-2") + 1.2, 24, "middle",
                sh.hide(S("payoff-1")))
        for i in (1, 2):
            sh.note("REUSED", x + w + 30, y + i * lh + lh / 2 + 8, self.change + 0.5 + i * 0.2, 26,
                    alpha=sh.hide(S("where-1")))
        sh.note("REBUILT", x + w + 30, y + lh / 2 + 8, self.change + 0.3, 26, alpha=sh.hide(S("where-1")))

        # your data lives outside the box
        at = S("data-1") + 0.6
        sh.db(1430, 140, at, None, rx=70, ry=16, h=90)
        sh.dotted(lines((x + w + 10, y - 10, 1360, 210)), at=at + 0.4, dur=0.3)
        sh.note("YOUR DATA: OUTSIDE", 1430, 290, at + 0.6, 26, "middle")

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0.1 s, NOT 2.3 s", PEN)], 120, 330, 60, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("A SMALL CODE CHANGE, REBUILT, IN OUR TEST", 124, 392, S("payoff-1") + 1.0, 26, alpha=fade)
        sh.checklist((("MORE THAN ONE MACHINE", True), ("A SCRIPT THAT ONLY RUNS IN ONE PLACE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 30)


if __name__ == "__main__":
    run(__file__, Docker)
