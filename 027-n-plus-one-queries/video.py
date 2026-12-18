"""Skill 27 · N+1 Queries — "A hundred and one trips". The dashboard fetches the list, then makes one more trip per
order for its items; fetching the items for all orders at once makes it two trips. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ROAD = Lane((400, 640), (1450, 640))
GO = 0.5
TRIP_MS = 1.5                                 # what one round trip cost in our test (1 ms latency plus work)


class NPlusOne(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        a = S("cause-1") + 0.5
        self.a = [a] + [a + 2 * GO + 0.3 + i * (S("name-1") - a - 2 * GO - 1.0) / 100 for i in range(100)]
        b = S("how-1") + 0.6
        self.b = [b, b + 2 * GO + 0.6]

    def trips(self, sh, starts, marks, t):
        for s, m in zip(starts, marks):
            sh.travel(ROAD, s, GO, "dot", PEN, size=0.8)
            sh.travel(ROAD, s + GO, GO, "ticket", reverse=True, mark=m, size=1.4 if m else 0.7)
        done = sum(1 for s in starts if t >= s + 2 * GO)
        return done

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, the database, the road between
        sh.app(140, 520, -2, "DASHBOARD", w=240, h=200)
        sh.db(1560, 540, -2, "DATABASE", rx=100, h=160)
        sh.dotted(ROAD.path(), at=-2)
        sh.note("ON YOUR LAPTOP: INSTANT", 260, 420, S("hook-2") + 0.2, 28, "middle", sh.hide(S("cause-1")))
        sh.stamp("IN PRODUCTION: SLOW", 260, 470, S("hook-2") + 1.6, ACCENT, 24, alpha=sh.hide(S("cause-1") + 0.4))

        # one trip for the list, then one trip per order
        if t < S("name-2"):
            marks = ["100 ORDERS"] + [None] * 100
            n = self.trips(sh, self.a, marks, t)
            sh.text([(f"TRIPS: {n}", ACCENT if n > 2 else PEN)], 925, 440, 44, "middle", alpha=sh.hide(S("name-2")),
                    bold=1.4)
            sh.text(f"TIME: {n * TRIP_MS:.0f} ms", 925, 500, 30, "middle", alpha=sh.hide(S("name-2")), bold=0.8)
        sh.note("THEN ONE MORE TRIP PER ORDER", 925, 730, self.a[1], 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "N+1 queries")

        # naming it
        sh.title("N + 1", S("name-1") + 0.15)
        sh.text([("1", PEN), ("  +  ", GRAPHITE), ("100", ACCENT)], 925, 470, 64, "middle", at=S("name-2") + 0.2,
                alpha=sh.hide(S("how-1")), bold=1.8)
        sh.note("THE LIST    ONE PER ITEM", 925, 530, S("name-2") + 0.8, 26, "middle", sh.hide(S("how-1")))

        # the fix: the list, then all the items in one go
        if t >= S("how-1"):
            n = self.trips(sh, self.b, ["100 ORDERS", "ALL ITEMS"], t)
            fold = sh.hide(S("where-1"))
            sh.text([(f"TRIPS: {n}", PEN)], 925, 440, 44, "middle", alpha=fold, bold=1.4)
            sh.text(f"TIME: {n * 2:.0f} ms", 925, 500, 30, "middle", alpha=fold, bold=0.8)
        sh.note("ITEMS FOR ALL 100, IN ONE ASK", 925, 730, self.b[1] + 0.2, 26, "middle", sh.hide(S("payoff-1")))
        sh.stamp("TEST: AT MOST 2 QUERIES", 925, 820, S("how-2") + 2.6, PEN, 24, rot=-4, alpha=sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("101 / 152 ms", ACCENT), ("  VS  ", GRAPHITE), ("2 / 4 ms", PEN)], 120, 330, 48,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("QUERIES / TIME FOR THE PAGE, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("A LOOP THAT FETCHES OVER A NETWORK", True), ("THREE OR FOUR ITEMS: FINE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, NPlusOne)
