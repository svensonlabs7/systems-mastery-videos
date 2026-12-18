"""Skill 63 · SLOs — "Broken in the first week". A 99.9% promise over sixty orders a month allows less than one
failure, so one bad day breaks it and everyone stops looking; a target based on what users need, over enough events,
leaves real room. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

GRID = (200, 420, 30)                         # sixty orders as dots: left, top, spacing
COLS = 20
FAIL = 7
RANGE = (200, 1100, 680)                      # the uncertainty bar: left, right, y


class Slos(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        self.fill = (S("hook-1") + 0.6, S("hook-2") + 2.0)
        self.room = S("how-2") + 3.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the promise
        phase2 = t >= S("how-2") + 2.0
        target = "90% OVER 90 DAYS" if phase2 else "99.9% OF ORDERS"
        sh.board(1280, 300, 480, 230, -2, "THE PROMISE")
        sh.text([(target, PEN)], 1520, 430, 40 if not phase2 else 34, "middle", alpha=1.0, bold=1.4)
        broken = not phase2 and t >= self.fill[0] + 0.12 * FAIL + 0.3 and t < S("how-1")
        if broken:
            sh.stamp("BROKEN", 1520, 500, self.fill[0] + 0.12 * FAIL + 0.3, ACCENT, 28)
        sh.note("NOBODY LOOKS ANYMORE", 1520, 580, S("hook-2") + 4.0, 24, "middle", sh.hide(S("name-1")))

        # sixty orders a month; one failure
        gx, gy, gs = GRID
        for i in range(60):
            at = self.fill[0] + i * 0.03 if i > FAIL else self.fill[0] + i * 0.12
            fail = i == FAIL
            sh.dot(gx + (i % COLS) * gs * 1.6, gy + (i // COLS) * gs * 1.6, 9, ACCENT if fail else PEN,
                   sh.show(at, 0.1))
        sh.note("~60 ORDERS A MONTH", gx + 480, gy - 40, -2, 24, "middle")
        allowed = 6.0 if phase2 else 0.06
        sh.text([(f"FAILURES ALLOWED: {allowed:g}", PEN if phase2 else ACCENT)], gx + 480, gy + 200, 34, "middle",
                at=S("cause-1") + 1.6, bold=1.2, alpha=sh.hide(S("payoff-1")))
        if phase2:
            for i, k in enumerate((FAIL, 23, 41, 50, 55, 59)):
                sh.ink(circle(gx + (k % COLS) * gs * 1.6, gy + (k // COLS) * gs * 1.6, 16), PEN, 3,
                       self.room + i * 0.2, 0.2, sh.hide(S("payoff-1")), double=False)
        sh.title_block(S("cause-1") + 0.4, self.number, "SLOs")

        # naming it; a target users need, never 100%
        sh.title("SERVICE LEVEL OBJECTIVE", S("name-1") + 0.15)
        sh.note("WHAT USERS NEED, NOT 100%", 1520, 580, S("how-1") + 0.8, 24, "middle", sh.hide(S("payoff-1")))

        # the payoff: how sure can you be with few events?
        x0, x1, ry = RANGE
        late = sh.hide(S("where-1"))
        at = S("payoff-1") + 0.4
        for k, (lo, hi, label, ys) in enumerate(((31, 86, "8 EVENTS", 0), (77, 83, "600 EVENTS", 60))):
            y = ry + ys
            a0, a1 = x0 + (x1 - x0) * lo / 100, x0 + (x1 - x0) * hi / 100
            sh.ink(lines((a0, y, a1, y)), ACCENT if k == 0 else PEN, 14, at + k * 3.0, 0.6, late, double=False)
            sh.note(f"{label}: {lo}%-{hi}%", x1 + 30, y + 8, at + k * 3.0 + 0.4, 24, alpha=late)
        sh.ink(lines((x0, ry - 30, x0, ry + 90), (x1, ry - 30, x1, ry + 90)), GRAPHITE, 2, at, 0.3, late,
               double=False)
        sh.note("0%", x0, ry + 120, at, 20, "middle", late)
        sh.note("100%", x1, ry + 120, at, 20, "middle", late)

        # where it fits
        sh.checklist((("ONE OR TWO, FOR WHAT USERS CARE ABOUT", True), ("START LOOSE, TIGHTEN", True)),
                     200, 760, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Slos)
