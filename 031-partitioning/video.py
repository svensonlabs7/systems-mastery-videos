"""Skill 31 · Partitioning — "The table that only grows". One year-long table makes "this month" scan everything and
cleanup delete row by row; a drawer per month opens one drawer per question and retires a whole drawer at once, and
a size cap is no substitute. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

BOX = (700, 300, 520, 560)
MONTHS = ("JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC")
NOW = 9                                       # October
DW, DH = 230, 76


def drawer_xy(i):
    x, y, w, h = BOX
    return x + 20 + (i // 6) * (DW + 20), y + 30 + (i % 6) * (DH + 12)


class Partitioning(Video):
    start_cam = (960, 560, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.scan = (S("hook-2") + 0.3, S("name-1"))
        self.open = S("how-1") + 1.2
        self.retire = S("how-2") + 0.8

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = BOX

        # the one big table: scanned top to bottom, and cleaned up row by row
        one = sh.hide(S("name-2"), 0.4)
        sh.fill(rect(x, y, w, h, 10), WHITE, -2, alpha=one)
        sh.marker(rect(x + 14, y + 14, w, h, 10), MK1, -2, alpha=one)
        sh.ink(rect(x, y, w, h, 10), GRAPHITE, 5, -2, alpha=one)
        for i in range(30):
            ly = y + 24 + i * 17.6
            sh.ink(lines((x + 24, ly, x + w - 30 - (i * 41) % 120, ly)), MK3, 3, -2, alpha=one, double=False)
        sh.label("ORDER EVENTS: ALL YEAR, ONE TABLE", x + w / 2, y - 26, -2, 26, alpha=one)
        s0, s1 = self.scan
        if s0 <= t < s1:
            p = ((t - s0) / 1.6) % 1
            sh.fill(rect(x + 8, y + 10 + p * (h - 40), w - 16, 20, 4), ACCENT, alpha=0.7 * one)
        sh.note("\"THIS MONTH?\" READS ALL OF IT", 400, 480, S("hook-2") + 0.6, 26, "middle", sh.hide(S("name-2")))
        sh.note("CLEANUP: ONE ROW AT A TIME", 400, 560, S("cause-1") + 1.6, 26, "middle", sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Partitioning")

        # naming it: the same table as drawers, one per month
        sh.title("PARTITIONING", S("name-1") + 0.15)
        at = S("name-2") + 0.4
        sh.label("ORDER EVENTS, A DRAWER PER MONTH", x + w / 2, y - 26, at, 26)
        for i, m in enumerate(MONTHS):
            dx, dy = drawer_xy(i)
            gone = i == 0 and t >= self.retire
            pull = 70 * ease_out(prog(t, self.open, 0.4)) * (1 - prog(t, S("how-2"), 0.3)) if i == NOW else 0
            if gone:
                p = prog(t, self.retire, 0.8)
                dx, dy, a = dx - 260 * p, dy + 60 * p, 1 - p
            else:
                a = 1.0
            dx -= pull
            if a <= 0:
                continue
            col = ACCENT if gone else PEN if pull else WHITE
            sh.fill(rect(dx, dy, DW, DH, 6), col, at + i * 0.05, alpha=a * (0.35 if col != WHITE else 1))
            sh.ink(rect(dx, dy, DW, DH, 6), GRAPHITE, 4, at + i * 0.05, 0.3, a, double=False)
            sh.ink(lines((dx + DW / 2 - 24, dy + 52, dx + DW / 2 + 24, dy + 52)), GRAPHITE, 5, at + i * 0.05, 0.2, a,
                   double=False)
            sh.label(m, dx + DW / 2, dy + 32, at + 0.2 + i * 0.05, 26, alpha=a)
        sh.ticket(400, 420, 2.0, sh.show(S("how-1") + 0.3) * sh.hide(S("how-2")), "OCT?", w=70)
        sh.note("ONLY THIS DRAWER OPENS", 400, 520, self.open + 0.3, 26, "middle", sh.hide(S("how-2")))
        sh.note("A WHOLE MONTH, OUT AT ONCE", 400, 520, self.retire + 0.4, 26, "middle", sh.hide(S("trap-1")))
        nx, ny = x + 20 + 2 * (DW + 20), drawer_xy(11)[1]
        sh.dotted(rect(nx, ny, DW, DH, 6), PEN, 3, S("how-2") + 3.4, 0.4, sh.hide(S("payoff-1")))
        sh.label("NEXT: READY", nx + DW / 2, ny + 44, S("how-2") + 3.8, 22, col=PEN, alpha=sh.hide(S("payoff-1")))

        # the trap: a capped log that stops writing keeps the old and drops the new
        jx, jy = 1500, 540
        trap = sh.hide(S("payoff-1"))
        at = S("trap-1") + 0.4
        sh.fill(rect(jx, jy, 220, 260, 12), MK2, at, alpha=trap * 0.6)
        sh.ink(rect(jx, jy, 220, 260, 12), GRAPHITE, 5, at, 0.4, trap)
        sh.label("LOG: FULL", jx + 110, jy - 26, at + 0.2, 26, alpha=trap)
        sh.label("OLD ENTRIES", jx + 110, jy + 140, at + 0.4, 24, alpha=trap)
        for i in range(4):
            s = S("trap-1") + 2.4 + i * 0.5
            p = prog(t, s, 0.4)
            if 0 < p < 1:
                sh.dot(lerp(jx + 400, jx + 240, p), jy + 40, 10, PEN, trap)
            if t >= s + 0.4:
                sh.cross(jx + 250 + i * 6, jy + 40, s + 0.4, ACCENT, 0.6, trap * sh.hide(s + 1.0))
        sh.note("NEW ONES: DROPPED", jx + 110, jy + 310, S("trap-1") + 3.0, 26, "middle", trap)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("36 ms", ACCENT), ("  VS  ", GRAPHITE), ("0.8 ms", PEN)], 120, 330, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("COUNT ONE MONTH; CLEAR ONE: 46 ms VS 1.4 ms", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("BIGGER THAN THE SERVER'S MEMORY", True), ("QUESTIONS FOLLOW TIME", True),
                      ("SMALLER: ONE TABLE + INDEX", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Partitioning)
