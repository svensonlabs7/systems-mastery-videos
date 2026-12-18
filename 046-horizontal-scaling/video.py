"""Skill 46 · Horizontal Scaling — "The silent alarm". Two copies each count failed logins in their own memory, see
fifteen apiece and never reach the alarm at twenty; one shared store sees all thirty. And a lock every copy shares
makes more copies slower past a point. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ATT = (180, 540)
COPY = {"A": (640, 330), "B": (640, 600)}
CW, CH = 140, 170
DB = (1330, 470)
BELL = (1660, 420)
TO = {k: Lane((260, 540), (x - 10, y + CH / 2)) for k, (x, y) in COPY.items()}
UP = {k: Lane((x + CW + 10, y + CH / 2), (DB[0] - 120, DB[1] + 70)) for k, (x, y) in COPY.items()}
BARS = ((1, 17.5), (2, 28.5), (4, 26.0), (8, 21.5))


class HorizontalScaling(Video):
    start_cam = (800, 520, 1.25)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2") + 1.0, 1.0)
        self.a = [(S("hook-2") + 0.4 + i * 0.16, "AB"[i % 2]) for i in range(30)]
        self.b = [(S("how-1") + 0.6 + i * 0.13, "AB"[i % 2]) for i in range(30)]

    def bell(self, sh, ring, at):
        x, y = BELL
        wob = 10 * math.sin(sh.t * 30) if ring else 0
        sh.c.save()
        sh.c.rotate(wob, x, y - 40)
        body = parse(f"M{x - 34} {y + 24} Q{x - 34} {y - 40} {x} {y - 42} Q{x + 34} {y - 40} {x + 34} {y + 24} Z")
        sh.fill(body, ACCENT if ring else WHITE, at)
        sh.ink(body, GRAPHITE, 5, at, 0.3, double=False)
        sh.fill(circle(x, y + 32, 8), GRAPHITE, at)
        sh.c.restore()

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        attempts = self.b if phase2 else self.a

        # the attacker, two copies, and each copy's own count
        sh.person(*ATT, -2, "30 TRIES", ACCENT, size=0.9)
        own = {"A": 0, "B": 0}
        for s, k in attempts:
            sh.travel(TO[k], s, 0.5, "dot", ACCENT, size=0.7)
            if t >= s + 0.5:
                own[k] += 1
        for k, (x, y) in COPY.items():
            sh.server(x, y, -2, None, CW, CH)
            sh.label(f"COPY {k}", x + CW / 2, y + CH + 34, -2, 26)
            sh.dotted(TO[k].path(), at=-2)
            if not phase2:
                sh.text([(f"COUNT: {own[k]}", GRAPHITE)], x + CW + 30, y + CH / 2 + 10, 28, alpha=sh.hide(S("name-1")),
                        bold=0.9)
        self.bell(sh, False, -2) if not phase2 else None
        sh.note("ALARM AT 20", BELL[0], BELL[1] + 90, -2, 24, "middle")
        sh.note("SILENT", BELL[0], BELL[1] - 80, self.a[-1][0] + 0.8, 26, "middle", sh.hide(S("name-1")))
        sh.note("EACH SAW ONLY 15", 1080, 470, S("cause-1") + 2.4, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Horizontal scaling")

        # naming it; then one shared store that every copy writes to
        sh.title("HORIZONTAL SCALING", S("name-1") + 0.15)
        at = S("how-1") + 0.2
        late = sh.hide(S("where-1"))
        sh.db(*DB, at, "SHARED STORE", rx=130, h=180, alpha=late)
        for k in COPY:
            sh.dotted(UP[k].path(), at=at + 0.3, dur=0.4, alpha=late)
        shared = 0
        if phase2:
            for s, k in attempts:
                sh.travel(UP[k], s + 0.5, 0.4, "dot", PEN, size=0.6)
                shared += t >= s + 0.9
            sh.text(f"COUNT: {shared}", DB[0], DB[1] + 120, 30, "middle", alpha=late, bold=1.0)
            ring_at = attempts[19][0] + 0.9
            self.bell(sh, ring_at <= t < ring_at + 2.5, -2)
            sh.stamp("ALARM", BELL[0], BELL[1] - 90, ring_at, ACCENT, 28, alpha=sh.hide(S("where-1")))

        # a shared lock: more copies, then slower
        at = S("how-2") + 3.4
        bars = sh.hide(S("where-1"))
        for i, (n, v) in enumerate(BARS):
            bx = 180 + i * 110
            hgt = v * 6
            sh.fill(rect(bx, 900 - hgt, 70, hgt, 4), ACCENT if i > 1 else PEN, at + i * 0.3, alpha=0.7 * bars)
            sh.label(f"{n}", bx + 35, 930, at + i * 0.3, 24, alpha=bars)
        sh.note("COPIES SHARING ONE LOCK: WORK DONE", 180, 700, at, 22, alpha=bars)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("SAW 30, FIRED", PEN)], 1080, 300, 44, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("SHARED COUNT, IN OUR TEST", 1080, 345, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("ONE MACHINE ISN'T ENOUGH", True), ("CAN'T AFFORD IT GOING DOWN", True),
                      ("UNTIL THEN: ONE COPY", False)), 980, 640, S("where-1") + 0.2, E("where-2") - S("where-1"),
                     56, 28)


if __name__ == "__main__":
    run(__file__, HorizontalScaling)
