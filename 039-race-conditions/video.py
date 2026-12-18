"""Skill 39 · Race Conditions — "A hundred and one gifts". Two requests both read 99 claimed, both say yes and both
write 100, through the gap between check and act; an atomic "claim only if fewer than 100" closes it, and so does a
lock around the read and the write. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PA, PB = (250, 420), (250, 700)
BOARD = (860, 370, 380, 220)
LANE = {"A": Lane((330, 430), (850, 450)), "B": Lane((330, 690), (850, 540))}
GO = 0.5
TL = (1330, 1830, 630, 720)                   # the timeline: x0, x1, row A, row B


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


class RaceConditions(Video):
    start_cam = (760, 560, 1.3)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        a = S("hook-1") + 1.0
        self.race = dict(ar=a, br=a + 0.3, aw=a + 1.8, bw=a + 2.1)
        self.atomic = (S("how-1") + 3.2, S("how-1") + 3.8)
        self.lock_a, self.lock_b = S("how-2") + 0.6, S("how-2") + 0.9

    def state(self, t):
        """(claimed, gifts handed) shown on the counter."""
        S, r = self.S, self.race
        if t < S("name-1"):
            return (100 if t >= r["aw"] + GO else 99), 99 + (t >= r["aw"] + GO) + (t >= r["bw"] + GO)
        if t < S("how-2"):
            done = t >= self.atomic[0] + GO
            return 99 + done, 99 + done
        done = t >= self.lock_a + 1.6
        return 99 + done, 99 + done

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # two customers, the gift counter
        sh.person(*PA, -2, "A", size=0.9)
        sh.person(*PB, -2, "B", size=0.9)
        for lane in LANE.values():
            sh.dotted(lane.path(), at=-2)
        x, y, w, h = BOARD
        sh.board(x, y, w, h, -2, "GIFT COUNTER")
        claimed, gifts = self.state(t)
        sh.text(f"CLAIMED: {claimed}", x + 40, y + 110, 32, bold=1.0, alpha=1.0)
        sh.text([(f"GIFTS GIVEN: {gifts}", ACCENT if gifts > 100 else GRAPHITE)], x + 40, y + 166, 32, bold=1.0,
                alpha=1.0)

        # the race: both read 99, both write 100
        r = self.race
        early = sh.hide(S("name-1"))
        for k, rd, wr in (("A", r["ar"], r["aw"]), ("B", r["br"], r["bw"])):
            sh.travel(LANE[k], rd, GO, "ticket", mark="READ", size=1.2)
            sh.travel(LANE[k], rd + GO, GO, "ticket", reverse=True, mark="99", size=1.2)
            sh.travel(LANE[k], wr, GO, "ticket", mark="100", size=1.2)
            sh.check(LANE[k].pts[0][0] + 20, LANE[k].pts[0][1] - 70, wr + GO, PEN, 0.8, early)
        sh.stamp("ONE GIFT TOO MANY", x + w / 2, y + h + 60, r["bw"] + GO + 0.2, ACCENT, 26, alpha=early)

        # the timeline: read and write, as two steps, with a gap between
        x0, x1, ya, yb = TL
        scale = (x1 - x0) / 3.2
        tl = sh.hide(S("name-2"))
        at = S("cause-1") + 0.2
        for k, row, rd, wr in (("A", ya, r["ar"], r["aw"]), ("B", yb, r["br"], r["bw"])):
            sh.label(k, x0 - 30, row + 6, at, 26, alpha=tl)
            for s, lab in ((rd, "READ"), (wr, "WRITE")):
                bx = x0 + (s - r["ar"]) * scale
                sh.fill(rect(bx, row - 22, 0.6 * scale, 44, 6), MK1, at + 0.3, alpha=tl)
                sh.ink(rect(bx, row - 22, 0.6 * scale, 44, 6), GRAPHITE, 3, at + 0.3, 0.3, tl, double=False)
                sh.label(lab, bx + 0.3 * scale, row + 8, at + 0.4, 22, alpha=tl)
        gx0, gx1 = x0 + 0.6 * scale, x0 + (r["aw"] - r["ar"]) * scale
        sh.fill(rect(gx0, ya - 30, gx1 - gx0, yb - ya + 60, 6), ACCENT, S("cause-2") + 1.0, alpha=0.25 * tl)
        sh.note("THE GAP", (gx0 + gx1) / 2, ya - 44, S("cause-2") + 1.2, 26, "middle", tl)
        sh.title_block(S("cause-1") + 0.4, self.number, "Race conditions")

        # naming it; then check-and-claim as one step
        sh.title("RACE CONDITION", S("name-1") + 0.15)
        mid = sh.hide(S("payoff-1"))
        sh.note("CLAIM ONLY IF FEWER THAN 100", x + w / 2, y - 40, S("how-1") + 1.6, 26, "middle",
                sh.hide(S("how-2")))
        a0, b0 = self.atomic
        sh.travel(LANE["A"], a0, GO, "ticket", mark="CLAIM", size=1.2)
        sh.travel(LANE["A"], a0 + GO, GO, "ticket", reverse=True, mark="YES", size=1.2)
        sh.travel(LANE["B"], b0, GO, "ticket", mark="CLAIM", size=1.2)
        sh.travel(LANE["B"], b0 + GO, GO, "ticket", reverse=True, mark="GONE", col=ACCENT, size=1.2)
        sh.cross(LANE["B"].pts[0][0] + 20, LANE["B"].pts[0][1] - 70, b0 + 2 * GO, ACCENT, 0.8,
                 sh.hide(S("how-2")))

        # or a lock around the read and the write
        if self.lock_a - 0.2 <= t < S("payoff-1"):
            padlock(sh, x + w - 40, y + 30, 1.0, alpha=mid)
        sh.travel(LANE["A"], self.lock_a, GO, "ticket", mark="IN", size=1.2)
        sh.travel(LANE["A"], self.lock_a + 1.1, GO, "ticket", reverse=True, mark="YES", size=1.2)
        sh.travel(LANE["B"], self.lock_b, GO, "ticket", mark="WAIT", size=1.2)
        if self.lock_b + GO <= t < self.lock_a + 1.6:
            sh.ink(arc(850, 540, 28, -90, 360 * prog(t, self.lock_b + GO, 1.1)), ACCENT, 4, double=False)
        sh.travel(LANE["B"], self.lock_a + 1.7, GO, "ticket", reverse=True, mark="GONE", col=ACCENT, size=1.2)
        sh.note("ONE INSIDE AT A TIME", x + w / 2, y - 40, S("how-2") + 0.4, 26, "middle", mid)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("51", ACCENT), ("  VS  ", GRAPHITE), ("400", PEN)], 1380, 330, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("A SHARED COUNTER, 400 ADDS, IN OUR TEST", 1384, 390, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("COUNTERS, STOCK, LIMITS, FILES", True), ("ASK: WHAT IF TWO ARRIVE AT ONCE?", True)),
                     1300, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, RaceConditions)
