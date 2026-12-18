"""Skill 25 · Database Indexing — "A million orders". A lookup reads every row of the table; a sorted index of order
numbers is halved step by step to the right entry, which points straight at the row. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

TABLE = (260, 330, 360, 540)
NROWS, TARGET_ROW = 36, 25
IDX = (1120, 300, 420, 590)
KEYS = [10234, 18822, 23417, 31090, 39954, 44120, 51876, 58213, 63002, 70451, 77789, 85310, 91204]
WANT = 58213
ROW_Y = lambda i: TABLE[1] + 14 + i * (TABLE[3] - 28) / NROWS     # noqa: E731
KEY_Y = lambda i: IDX[1] + 96 + i * 36                              # noqa: E731


def halving(keys, want):
    """The ranges a binary search looks at, ending on the key."""
    lo, hi, out = 0, len(keys) - 1, []
    while lo <= hi:
        mid = (lo + hi) // 2
        out.append((lo, hi, mid))
        if keys[mid] == want:
            return out
        lo, hi = (mid + 1, hi) if keys[mid] < want else (lo, mid - 1)
    return out


STEPS = halving(KEYS, WANT)
assert KEYS[STEPS[-1][2]] == WANT


class DatabaseIndexing(Video):
    start_cam = (440, 600, 1.6)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.scan = (S("hook-2") + 0.3, S("name-1"))
        self.steps = [S("how-1") + 0.9 + i * 1.0 for i in range(len(STEPS))]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the table of orders, and the lookup that reads every row
        x, y, w, h = TABLE
        sh.marker(rect(x + 14, y + 14, w, h, 8), MK1, -2)
        sh.fill(rect(x, y, w, h, 8), WHITE, -2)
        sh.ink(rect(x, y, w, h, 8), GRAPHITE, 5, -2)
        for i in range(NROWS):
            sh.ink(lines((x + 24, ROW_Y(i), x + w - 24 - (i * 37) % 90, ROW_Y(i))), MK3, 3, -2, double=False)
        big = t >= S("hook-2")
        sh.text("TABLE: 1,000,000 ORDERS" if big else "TABLE: 1,000 ORDERS", x + w / 2, y - 24, 28, "middle",
                bold=0.9, alpha=1.0)
        s0, s1 = self.scan
        if s0 <= t < s1 + 0.4:
            p = ((t - s0) / 1.4) % 1
            band = rect(x + 8, ROW_Y(int(p * NROWS)) - 7, w - 16, 14, 4)
            sh.fill(band, ACCENT, alpha=0.7 * sh.hide(s1 + 0.2))
            read = int(1_000_000 * prog(t, s0, s1 - s0))
            sh.text([(f"ROWS READ: {read:,}", ACCENT)], 880, 600, 30, "middle", alpha=sh.hide(s1 + 0.2), bold=0.9)
        sh.note("EVERY ROW, TOP TO BOTTOM", 880, 650, S("cause-1") + 0.6, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Indexing")

        # naming it: the sorted index, each number pointing to its row
        sh.title("INDEX", S("name-1") + 0.15)
        ix, iy, iw, ih = IDX
        gone = sh.hide(S("where-1"))
        at = S("name-2") + 0.3
        sh.board(ix, iy, iw, ih, at, "ORDER NUMBERS, SORTED", gone)
        for i, k in enumerate(KEYS):
            sh.text(f"#{k}", ix + 40, KEY_Y(i), 24, at=at + 0.6 + i * 0.08, alpha=gone, bold=0.6)
            sh.text(f"ROW {(k * 7919) % 999_983:,}", ix + iw - 36, KEY_Y(i), 20, "end", at=at + 0.6 + i * 0.08,
                    alpha=gone * 0.7)

        # halving: each step keeps the half that can hold the number
        sh.ticket(880, 380, 2.0, sh.show(S("how-1") + 0.2) * sh.hide(S("payoff-1")), f"#{WANT}", w=90)
        sh.note("LOOKING FOR", 880, 330, S("how-1") + 0.2, 24, "middle", sh.hide(S("payoff-1")))
        for i, (lo, hi, mid) in enumerate(STEPS):
            a = sh.show(self.steps[i], 0.2) * sh.hide(self.steps[i] + 1.0 if i < len(STEPS) - 1 else S("payoff-1"))
            if a > 0:
                top, bot = KEY_Y(lo) - 26, KEY_Y(hi) + 10
                sh.ink(poly((ix - 10, top), (ix - 24, top), (ix - 24, bot), (ix - 10, bot), closed=False), ACCENT, 5,
                       alpha=a * gone, double=False)
                sh.text([(f"STEP {i + 1}", ACCENT)], ix - 36, (top + bot) / 2 + 8, 22, "end", alpha=a * gone,
                        bold=0.8)
        found = self.steps[-1] + 0.3
        sh.ink(loop(ix + 90, KEY_Y(STEPS[-1][2]) - 8, 76, 20, grow=0.05), PEN, 4, found, 0.3, gone, double=False)
        sh.dotted(lines((ix - 40, KEY_Y(STEPS[-1][2]) - 8, x + w + 10, ROW_Y(TARGET_ROW))), PEN, 4, found + 0.2, 0.5,
                  gone)
        sh.fill(rect(x + 8, ROW_Y(TARGET_ROW) - 7, w - 16, 14, 4), PEN, found + 0.6, alpha=0.6 * gone)
        sh.note("~20 STEPS, NOT 1,000,000", 880, 600, found + 0.6, 28, "middle", sh.hide(S("how-2") + 1.0))
        sh.note("EVERY SAVE UPDATES EVERY INDEX", 880, 780, S("how-2") + 2.4, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("19 ms", ACCENT), ("  VS  ", GRAPHITE), ("0.02 ms", PEN)], 680, 560, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("A MILLION ROWS, IN OUR TEST", 684, 610, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("A FREQUENT SEARCH GOT SLOW", True), ("CHECK THE PLAN USES IT", True),
                      ("A FEW THOUSAND ROWS: SKIP IT", False)), 700, 420, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, DatabaseIndexing)
