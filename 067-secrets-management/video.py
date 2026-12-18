"""Skill 67 · Secrets Management — "The key in the debug file". A key rides a push to a public repository and is
abused within minutes while the scanner runs only after; scanning before the push blocks it, each part gets only its
own keys, and a leak is cancelled first. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LAPTOP = (200, 440, 320, 220)
REPO = (1360, 420, 340, 260)
PUSH = Lane((540, 540), (1350, 540))
GATE_X = 900


def key(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(circle(x - 22 * s, y, 14 * s), col, 5, alpha=alpha, double=False)
    sh.ink(lines((x - 8 * s, y, x + 30 * s, y), (x + 20 * s, y, x + 20 * s, y + 10 * s),
                 (x + 30 * s, y, x + 30 * s, y + 12 * s)), col, 5, alpha=alpha, double=False)


class Secrets(Video):
    start_cam = (960, 520, 1.05)

    def setup(self):
        S = self.S
        self.push1 = S("hook-1") + 3.0
        self.scan_late = S("cause-1") + 1.6
        self.push2 = S("how-1") + 1.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your laptop, with a debug file that holds the key
        x, y, w, h = LAPTOP
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
        sh.ink(lines((x - 30, y + h + 10, x + w + 30, y + h + 10)), GRAPHITE, 6, -2)
        sh.label("YOUR LAPTOP", x + w / 2, y + h + 50, -2, 24)
        sh.ticket(x + w / 2, y + h / 2, 2.2, mark="debug.log", w=110)
        key(sh, x + w / 2 + 70, y + h / 2 - 40, 0.8)

        # the public repository
        rx, ry, rw, rh = REPO
        sh.fill(rect(rx, ry, rw, rh, 12), WHITE, -2)
        sh.ink(rect(rx, ry, rw, rh, 12), GRAPHITE, 5, -2)
        sh.label("PUBLIC REPO", rx + rw / 2, ry - 26, -2, 26, bold=1.0)
        sh.dotted(PUSH.path(), at=-2)

        # the first push carries the key out; strangers use it; the scan comes after
        early = sh.hide(S("name-1"))
        p = prog(t, self.push1, 1.0)
        if 0 < p < 1:
            px, py = PUSH.at(PUSH.len * p)
            sh.ticket(px, py, 1.6, mark="debug.log", w=110)
            key(sh, px + 60, py - 30, 0.6)
        if self.push1 + 1.0 <= t < S("name-1"):
            sh.ticket(rx + rw / 2, ry + rh / 2, 1.8, mark="debug.log", w=110)
            key(sh, rx + rw / 2 + 70, ry + rh / 2 - 36, 0.7)
            for i in range(3):
                sh.person(rx + 60 + i * 110, ry + rh + 110, S("hook-2") + 0.4 + i * 0.3, None, ACCENT, size=0.6)
            spent = int(max(0, t - S("hook-2") - 0.6) * 140)
            sh.text([(f"SPENT BY STRANGERS: ${spent:,}", ACCENT)], rx + rw / 2, ry + rh + 210, 28, "middle",
                    at=S("hook-2") + 0.6, bold=1.0)
        sh.stamp("SCANNER: KEY FOUND (TOO LATE)", 960, 380, self.scan_late, ACCENT, 22, rot=-4, alpha=early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Secrets")

        # naming it; scan before the push, and block it
        sh.title("SECRETS MANAGEMENT", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= S("how-1"):
            sh.ink(lines((GATE_X, 440, GATE_X, 640)), PEN, 8, S("how-1") + 0.2, 0.3, late, double=False)
            sh.note("SCAN BEFORE PUSH", GATE_X, 420, S("how-1") + 0.4, 24, "middle", late)
            p = prog(t, self.push2, 0.8)
            stop = self.push2 + 0.8
            if t < stop + 1.4:
                px, py = PUSH.at(PUSH.len * min(p, (GATE_X - 60 - PUSH.pts[0][0]) / PUSH.len))
                sh.ticket(px, py, 1.6, mark="debug.log", w=110)
                key(sh, px + 60, py - 30, 0.6)
            sh.stamp("BLOCKED", GATE_X, 700, stop, PEN, 28, alpha=late)
        rows = (("ONLY THE KEYS EACH PART NEEDS", S("how-2") + 0.4),
                ("LEAKED? 1 CANCEL  2 REPLACE  3 CLEAN UP", S("how-2") + 3.4))
        for i, (r, at) in enumerate(rows):
            sh.note(r, 960, 800 + i * 40, at, 24, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("PUSHED", ACCENT), ("  VS  ", GRAPHITE), ("STOPPED", PEN)], 960, 810, 52, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("A FAKE KEY, SCAN AFTER VS BEFORE, IN OUR TEST", 960, 860, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("ANY APP WITH A KEY, FROM DAY ONE", True), ("KEYS IN AN UNCOMMITTED FILE OR MANAGER", True)),
                     560, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Secrets)
