"""Skill 16 · Pub/Sub — "The missed invoices". A loudspeaker announcement reaches only whoever is listening, so a
restarting helper misses two orders; a board keeps every announcement in order, each helper keeps a bookmark, and
the helper catches up from where it stopped. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SUBS = ("EMAIL", "INVOICES", "WAREHOUSE")
SX, SW, SH = 1500, 120, 140
SY = [220, 450, 680]
SRC = (390, 580)                              # where announcements leave your app
SPEAK = [Lane(SRC, (SX - 10, y + SH / 2)) for y in SY]
BOARD = (700, 300, 380, 400)
ROW = lambda i: BOARD[1] + 102 + i * 50      # noqa: E731
INV = 1                                       # the helper that restarts


class PubSub(Video):
    start_cam = (960, 520, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.shouts = [S("hook-1") + 0.8, S("hook-1") + 2.6, S("hook-2") + 0.4, S("hook-2") + 1.8]
        self.down = [(S("hook-2"), S("hook-2") + 3.0), (S("how-1") + 1.4, S("how-2") + 1.6)]
        self.posts = [S("how-1") + 0.5 + i * 0.9 for i in range(4)]
        back = self.down[1][1]
        self.reads = {k: [p + 0.6 for p in self.posts] for k in range(3)}
        self.reads[INV] = [p + 0.6 for p in self.posts[:1]] + [back + 0.5 + i * 0.6 for i in range(4)]

    def is_down(self, t):
        return any(a <= t < b for a, b in self.down)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, and the three helpers
        sh.app(140, 480, -2, w=220, h=200)
        for k, y in enumerate(SY):
            down = k == INV and self.is_down(t)
            sh.server(SX, y, -2, None, SW, SH, lights=(ACCENT if down else GRAPHITE,) * 3, alpha=0.5 if down else 1)
            sh.label(SUBS[k], SX + SW + 100, y + SH / 2, -2, 28)
        sh.note("RESTARTING", SX + SW / 2, SY[INV] - 24, None, 24, "middle", 1.0 if self.is_down(t) else 0.0)

        # the loudspeaker: copies fly to whoever is listening right then; the restarting helper's copies are lost
        speaker = sh.hide(S("name-2"))
        got = [0, 0, 0]
        for s in self.shouts:
            for i in range(3):
                r = 30 + 160 * prog(t, s, 0.6)
                if s <= t < s + 0.6:
                    sh.ink(arc(SRC[0], SRC[1], r, -50, 100), PEN, 3, alpha=1 - prog(t, s, 0.6), double=False)
            for k in range(3):
                missed = k == INV and self.is_down(s + 0.9)
                if missed:
                    p = prog(t, s, 0.9)
                    if 0 < p < 0.8:
                        sh.ticket(*SPEAK[k].at(SPEAK[k].len * p), 0.7)
                    sh.cross(*SPEAK[k].at(SPEAK[k].len * 0.8), s + 0.75, ACCENT, 0.7, speaker)
                else:
                    sh.travel(SPEAK[k], s, 0.9, "ticket", size=0.9)
                    got[k] += t >= s + 0.9
        for k, y in enumerate(SY):
            sh.text([(f"GOT {got[k]} OF 4", ACCENT if got[k] < 4 and t > self.shouts[-1] + 1 else PEN)],
                    SX + SW + 100, y + SH / 2 + 40, 24, "middle", at=S("hook-1") + 0.8, alpha=speaker, bold=0.6)
        sh.note("NOTHING WRITTEN DOWN", 900, 860, S("cause-2") + 0.3, 28, "middle", speaker)
        sh.title_block(S("cause-1") + 0.4, self.number, "Pub / sub")

        # naming it, then the board: every announcement kept in order, each helper reading at its own bookmark
        sh.title("PUBLISH / SUBSCRIBE", S("name-1") + 0.15)
        bx, by, bw, bh = BOARD
        sh.board(bx, by, bw, bh, S("how-1"), "THE BOARD")
        for i, p in enumerate(self.posts):
            sh.travel(Lane(SRC, (bx - 10, ROW(i) - 8)), p - 0.5, 0.5, "ticket", size=0.8)
            sh.text(f"{i + 1}.  ORDER {101 + i} SHIPPED", bx + 30, ROW(i), 26, at=p, bold=0.6)
        for k, y in enumerate(SY):
            read = [r for r in self.reads[k] if r <= t]
            if t < S("how-1") + 0.5:
                continue
            for j, r in enumerate(self.reads[k]):
                row = j if k != INV or j == 0 else j - 1
                sh.travel(Lane((bx + bw + 10, ROW(row) - 8), (SX - 10, y + SH / 2)), r - 0.4, 0.4, "ticket",
                          size=0.7)
            row = (len(read) - 1 if k != INV or len(read) <= 1 else len(read) - 2) if read else -1
            mx, my = bx + bw + 20 + k * 40, ROW(max(row, 0)) - 8 if row >= 0 else by + 70
            sh.fill(poly((mx, my), (mx + 22, my - 12), (mx + 22, my + 12)), ACCENT if k == INV else PEN)
            sh.label(SUBS[k][0], mx + 12, my + 32, None, 20, col=PEN)
        sh.note("BOOKMARKS", bx + bw + 92, by + 340, S("how-2") + 0.3, 24, "middle", sh.hide(S("payoff-1")))
        sh.note("READS ON FROM HERE", SX + SW / 2, SY[INV] - 24, self.down[1][1] + 0.2, 24, "middle",
                sh.hide(self.down[1][1] + 3.5))
        sh.note("ROW 1 READ TWICE? MAKE IT SAFE TO REPEAT", bx + bw / 2, by + bh + 50, S("dup-1") + 0.3, 24, "middle",
                sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("2 OF 4", ACCENT)], 120, 330, 56, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        w1 = text_width("2 OF 4", 56)
        sh.arrow(lines((140 + w1, 312, 210 + w1, 312)), S("payoff-1") + 0.9, col=GRAPHITE, width=4, alpha=fade)
        sh.text([("4 OF 4", PEN)], 232 + w1, 330, 56, at=S("payoff-1") + 1.2, alpha=fade, bold=1.6)
        sh.note("LOUDSPEAKER VS BOARD, IN OUR TEST", 124, 390, S("payoff-1") + 1.6, 24, alpha=fade)
        sh.checklist((("SEVERAL PARTS, SAME EVENTS", True), ("ONE READER: CHECK THE STATE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, PubSub)
