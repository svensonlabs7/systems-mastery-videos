"""Skill 41 · Memory Leaks — "The weekly 3 a.m. crash". A note kept in memory for every visitor, never thrown away,
climbs to the ceiling and crashes the app every week; capping the notes at the most recent few hundred makes memory
level off under repeated work. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CX0, CX1, CY0, CY1 = 1000, 1780, 820, 380     # the memory chart: x range, baseline, top
CEIL = 420
NOTES = (180, 330, 560, 470)
COLS, ROWS = 10, 6
CAP = 24                                      # what fits on screen for "the most recent few hundred"


class MemoryLeaks(Video):
    start_cam = (1390, 600, 1.4)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("hook-2") + 2.6, 1.0)
        self.p = (S("hook-1") + 0.4, E("cause-2"))
        self.q = (S("how-1") + 0.8, E("how-2"))

    def leak(self, u):
        c = (u * 2) % 1 if u < 1 else 1.0
        return 0.12 + 0.85 * c

    def capped(self, u):
        return 0.12 + 0.26 * (1 - math.exp(-u * 6))

    def plot(self, sh, f, t0, t1, col, alpha):
        u = clamp((sh.t - t0) / (t1 - t0))
        if u <= 0:
            return
        pts = [(CX0 + (CX1 - CX0) * k / 160 * u, CY0 - (CY0 - CY1) * f(k / 160 * u)) for k in range(161)]
        segs, prev = [], None
        for (x, y) in pts:
            if prev and prev[1] < y - 100:                    # the crash: a drop straight down
                sh.ink(lines((prev[0], prev[1], x, y)), ACCENT, 3, alpha=alpha, double=False)
            elif prev:
                segs.append((prev[0], prev[1], x, y))
            prev = (x, y)
        if segs:
            sh.ink(lines(*segs), col, 5, alpha=alpha, double=False)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the memory chart, with the ceiling where the app crashes
        sh.ink(lines((CX0, CY1 - 30, CX0, CY0), (CX0, CY0, CX1 + 30, CY0)), GRAPHITE, 5, -2)
        sh.label("MEMORY", CX0 + 10, CY1 - 50, -2, 26)
        sh.label("DAYS", CX1, CY0 + 40, -2, 24)
        sh.dotted(lines((CX0, CEIL, CX1, CEIL)), ACCENT, 4, -2)
        sh.note("CRASH LINE", CX1, CEIL - 18, -2, 22, "end")
        p0, p1 = self.p
        early = sh.hide(S("name-2"))
        self.plot(sh, self.leak, p0, p1, GRAPHITE, early)
        crash = p0 + (p1 - p0) * 0.5
        sh.stamp("CRASH, 3 AM", (CX0 + CX1) / 2, CEIL - 70, crash, ACCENT, 26, alpha=early)
        for d, f in (("MON", 0.04), ("FRI", 0.42), ("MON", 0.56), ("FRI", 0.92)):
            sh.note(d, CX0 + (CX1 - CX0) * f, CY0 + 40, p0, 20, "middle", early)

        # the notes kept in memory, one per visitor
        x, y, w, h = NOTES
        sh.board(x, y, w, h, S("cause-1") + 0.2, "IN MEMORY: A NOTE PER VISITOR")
        if t < S("name-2") + 0.4:
            u = clamp((t - p0) / (p1 - p0))
            n = int(((u * 2) % 1) * COLS * ROWS) if t >= S("cause-1") else 0
        elif t >= S("how-1") + 0.8:
            u = clamp((t - self.q[0]) / (self.q[1] - self.q[0]))
            n = min(CAP, int(u * 60))
        else:
            n = 0
        for k in range(n):
            sh.ticket(x + 55 + (k % COLS) * 52, y + 100 + (k // COLS) * 56, 0.7)
        if t >= S("how-1") + 0.8:
            q = int(clamp((t - self.q[0]) / (self.q[1] - self.q[0])) * 60)
            if q > CAP:
                sh.cross(x + 55 + ((q - CAP) % CAP % COLS) * 52, y + 100, None, ACCENT, 0.5)
        sh.note("NEVER THROWN AWAY", x + w / 2, y + h + 40, S("cause-1") + 1.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Memory leaks")

        # naming it; then a limit, and memory that levels off
        sh.title("MEMORY LEAK", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        self.plot(sh, self.capped, *self.q, PEN, late)
        sh.ink(lines((x, y + 100 + 3 * 56 - 12, x + w, y + 100 + 3 * 56 - 12)), ACCENT, 5, S("how-1") + 1.6, 0.4,
               sh.hide(S("payoff-1")), double=False)
        sh.note("LIMIT: KEEP THE NEWEST, DROP THE OLDEST", x + w / 2, y + h + 40, S("how-1") + 1.8, 24, "middle",
                sh.hide(S("payoff-1")))
        sh.note("SAME WORK, AGAIN AND AGAIN: LEVELS OFF", (CX0 + CX1) / 2, CY0 - 280, S("how-2") + 2.4, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("+10 MB", ACCENT), ("  VS  ", GRAPHITE), ("UNDER 1 MB", PEN)], 1000, 250, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("5,000 VISITORS, UNLIMITED VS CAPPED, IN OUR TEST", 1004, 292, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("LISTS, CACHES, REGISTRIES THAT LIVE LONG", True), ("PER-REQUEST NOTES: CAN'T LEAK", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, MemoryLeaks)
