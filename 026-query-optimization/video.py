"""Skill 26 · Query Optimization — "Page fifty thousand". Skipping to a deep page reads a million orders and throws
them away; the plan shows it, and a bookmark ("older than the last one I saw") lets the index jump straight there.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

STRIP = (760, 300, 400, 570)                  # every order, newest at the top
NLINES, MARK_AT = 44, 0.82                    # how deep page 50,000 sits
PAGE = (1400, 300, 380, 440)
BIN = (330, 760)                              # where skipped rows are thrown away
PLAN = (140, 290, 500, 210)
LY = lambda i: STRIP[1] + 16 + i * (STRIP[3] - 32) / NLINES      # noqa: E731


class QueryOptimization(Video):
    start_cam = (1590, 520, 1.7)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.page1 = S("hook-1") + 0.8
        self.deep = S("hook-2") + 1.6
        self.scan = (S("cause-1") + 0.4, S("cause-1") + 5.0)
        self.jump = S("how-2") + 0.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # every order, newest first; new ones push the rest down
        x, y, w, h = STRIP
        sh.marker(rect(x + 12, y + 12, w, h, 8), MK1, -2)
        sh.fill(rect(x, y, w, h, 8), WHITE, -2)
        sh.ink(rect(x, y, w, h, 8), GRAPHITE, 5, -2)
        push = 3 * prog(t, S("cause-2") + 0.5, 1.2) * sh.hide(S("name-1"))
        for i in range(NLINES):
            yy = LY(i) + push * (STRIP[3] - 32) / NLINES
            if yy < y + h - 10:
                sh.ink(lines((x + 22, yy, x + w - 22 - (i * 53) % 110, yy)), MK3, 3, double=False)
        for i in range(3):
            sh.ink(lines((x + 22, LY(i), x + w - 60, LY(i))), PEN, 3, S("cause-2") + 0.5 + i * 0.3, 0.3,
                   sh.hide(S("name-1")), double=False)
        sh.label("ALL ORDERS, NEWEST FIRST", x + w / 2, y - 26, -2, 26)
        sh.note("NEW ORDERS: PAGES SHIFT", x - 40, y + 60, S("cause-2") + 0.8, 26, "end", sh.hide(S("name-1")))

        # the page the customer is looking at
        px, py, pw, ph = PAGE
        sh.fill(rect(px, py, pw, ph, 12), WHITE, -2)
        sh.ink(rect(px, py, pw, ph, 12), GRAPHITE, 5, -2)
        deep = t >= self.deep - 1.2
        sh.text("ORDER HISTORY", px + pw / 2, py + 44, 26, "middle", bold=0.9, alpha=1.0)
        sh.text([("PAGE 50,000" if deep else "PAGE 1", PEN)], px + pw / 2, py + 84, 26, "middle", bold=0.8, alpha=1.0)
        ready = (t >= self.page1 and not deep) or t >= self.scan[1] + 0.6
        if ready:
            for i in range(10):
                sh.ink(lines((px + 30, py + 130 + i * 28, px + pw - 40 - (i * 37) % 80, py + 130 + i * 28)), MK3, 3,
                       double=False)
        elif deep:
            sh.c.save()
            sh.c.rotate((t * 360) % 360, px + pw / 2, py + 260)
            sh.ink(arc(px + pw / 2, py + 260, 30, 0, 270), ACCENT, 7, double=False)
            sh.c.restore()

        # the slow way: read a million rows from the top, throw them away, then read twenty
        s0, s1 = self.scan
        fold = sh.hide(S("name-2"))
        p = prog(t, s0, s1 - s0)
        if 0 < p and t < S("name-2"):
            band = y + 16 + p * MARK_AT * (h - 32)
            sh.fill(rect(x + 6, y + 10, w - 12, band - y - 10, 6), ACCENT, alpha=0.25 * fold)
            sh.ink(lines((x - 20, band, x + w + 20, band)), ACCENT, 5, alpha=fold, double=False)
            for k in range(6):
                q = ((t - s0) * 2 + k / 6) % 1
                if t < s1:
                    sh.dot(lerp(x, BIN[0], q), lerp(band, BIN[1], q), 7, ACCENT, fold)
        sh.text([(f"READ AND THROWN AWAY: {int(1_000_000 * p):,}", ACCENT)], BIN[0], BIN[1] + 60, 28, "middle",
                at=s0, alpha=fold, bold=0.9)
        sh.ink(poly((BIN[0] - 90, BIN[1] - 30), (BIN[0] - 70, BIN[1] + 20), (BIN[0] + 70, BIN[1] + 20),
                    (BIN[0] + 90, BIN[1] - 30), closed=False), GRAPHITE, 5, s0, 0.3, fold)
        sh.title_block(S("cause-1") + 0.4, self.number, "Query optimization")

        # naming it: the plan says what the database will do
        sh.title("QUERY OPTIMIZATION", S("name-1") + 0.15)
        bx, by, bw, bh = PLAN
        plan = sh.hide(S("payoff-1"))
        at = S("name-2") + 2.0
        sh.board(bx, by, bw, bh, at, "THE PLAN", plan)
        sh.text([("SCAN ORDERS, SKIP 1,000,000", ACCENT)], bx + 30, by + 110, 26, at=at + 0.6, bold=0.8,
                alpha=plan * sh.hide(S("how-1") + 1.4))
        sh.ink(lines((bx + 24, by + 102, bx + bw - 30, by + 98)), PEN, 5, S("how-1") + 1.2, 0.3,
               plan * sh.hide(S("how-1") + 1.4), double=False)
        sh.text([("SEARCH ORDERS USING INDEX", PEN)], bx + 30, by + 160, 26, at=S("how-1") + 1.4, bold=0.8, alpha=plan)

        # the fix: a bookmark, and a jump straight to it
        my = y + 16 + MARK_AT * (h - 32)
        at = S("how-1") + 0.6
        sh.fill(poly((x + w, my - 20), (x + w + 70, my - 20), (x + w + 90, my), (x + w + 70, my + 20), (x + w, my + 20)),
                ACCENT, at)
        sh.note("OLDER THAN THE LAST ONE I SAW", x + w + 110, my + 8, at + 0.3, 24, alpha=sh.hide(S("where-1")))
        sh.arrow(parse(f"M{x - 30} {y + 20} Q{x - 160} {(y + my) / 2} {x - 20} {my}"), self.jump, 0.5, PEN, 5)
        sh.fill(rect(x + 6, my - 4, w - 12, 60, 4), PEN, self.jump + 0.5, alpha=0.25)
        sh.note("ONE JUMP", x - 150, (y + my) / 2, self.jump + 0.4, 26, "end", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("4 ms", ACCENT), ("  VS  ", GRAPHITE), ("0.01 ms", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("PAGE 50,000, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("RUNS OFTEN, OR SOMEONE WAITS", True), ("MEASURE FIRST", True),
                      ("SMALL, ONCE A NIGHT: LEAVE IT", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, QueryOptimization)
