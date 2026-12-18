"""Skill 32 · Replication — "Told saved, then gone". The main database says "saved" at once and ships each change to
the copy a moment later, so a crash loses what was in flight; waiting for the copy's confirmation loses nothing, a
fresh read goes to the main one, and a copy is not a backup. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

MAIN, COPY = (760, 520), (1400, 520)
IN = Lane((330, 640), (630, 640))
SHIP = Lane((890, 620), (1270, 620))
GO, SHIPGO, LAG = 0.4, 0.5, 0.7


class Replication(Video):
    start_cam = (1080, 560, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.crash = S("hook-2") + 0.4
        self.a = [S("hook-1") + 0.4 + i * 0.45 for i in range(int((self.crash - S("hook-1") - 0.4) / 0.45))]
        self.b = [S("how-1") + 0.3 + i * 1.9 for i in range(3)]
        self.mine = S("how-2") + 0.6
        self.oops = S("backup-1") + 1.4

    def counts(self, t):
        S = self.S
        if t < S("name-2"):
            main = sum(1 for s in self.a if t >= s + GO)
            copy = sum(1 for s in self.a if s + GO + LAG + SHIPGO <= min(t, self.crash))
            return 40 + main, 40 + copy
        main = copy = 60 + sum(1 for s in self.b if t >= s + GO + 2 * SHIPGO)
        if self.oops + GO <= t < S("payoff-1"):
            main = 0
        if self.oops + GO + SHIPGO <= t < S("payoff-1"):
            copy = 0
        return main, copy

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # customers, the main database, its copy
        sh.person(240, 600, -2, "CUSTOMERS", size=0.9)
        main, copy = self.counts(t)
        down = self.crash <= t < S("name-2")
        sh.db(*MAIN, -2, "MAIN DATABASE", rx=120, h=170, alpha=0.5 if down else 1.0)
        sh.db(*COPY, -2, "NOW THE MAIN ONE" if down and t >= self.crash + 1.0 else "COPY", rx=120, h=170)
        sh.text([(f"ORDERS: {main}" if not down else "DOWN", ACCENT if down or main == 0 else GRAPHITE)],
                MAIN[0], MAIN[1] + 110, 28, "middle", bold=0.9, alpha=1.0)
        sh.text([(f"ORDERS: {copy}", ACCENT if copy == 0 else GRAPHITE)], COPY[0], COPY[1] + 110, 28, "middle",
                bold=0.9, alpha=1.0)
        sh.dotted(IN.path(), at=-2)
        sh.dotted(SHIP.path(), at=-2)
        if down:
            sh.cross(MAIN[0], MAIN[1] + 60, self.crash, ACCENT, 2.0)

        # the quick way: "saved" at once, the change shipped a moment later; a crash loses what is in flight
        lost = 0
        for s in self.a:
            sh.travel(IN, s, GO, "ticket")
            sh.travel(IN, s + GO, GO, "ticket", reverse=True, mark="SAVED", col=WHITE)
            ship = s + GO + LAG
            if ship + SHIPGO <= self.crash:
                sh.travel(SHIP, ship, SHIPGO, "ticket")
            else:
                lost += 1
                p = prog(t, ship, SHIPGO)
                if 0 < p and t < min(self.crash, ship + SHIPGO):
                    sh.ticket(*SHIP.at(SHIP.len * p), 0.9)
        sh.text([(f"TOLD SAVED, NOW GONE: {lost}", ACCENT)], 1080, 450, 30, "middle", at=self.crash + 0.6,
                alpha=sh.hide(S("name-2")), bold=0.9)
        sh.note("\"SAVED\" FIRST, COPIED A MOMENT LATER", 1080, 840, S("cause-1") + 0.6, 26, "middle",
                sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Replication")

        # naming it; then wait for the copy before saying saved
        sh.title("REPLICATION", S("name-1") + 0.15)
        for s in self.b:
            sh.travel(IN, s, GO, "ticket")
            sh.travel(SHIP, s + GO, SHIPGO, "ticket")
            sh.travel(SHIP, s + GO + SHIPGO, SHIPGO, "ticket", reverse=True, mark="GOT IT", col=WHITE)
            sh.travel(IN, s + GO + 2 * SHIPGO, GO, "ticket", reverse=True, mark="SAVED", col=WHITE)
        sh.note("WAIT FOR THE COPY, THEN \"SAVED\"", 1080, 450, S("how-1") + 0.6, 28, "middle", sh.hide(S("how-2")))

        # read your own change from the main one
        sh.travel(IN, self.mine, GO, "ticket", mark="MY ORDER?", size=1.4)
        sh.travel(IN, self.mine + GO, GO, "ticket", reverse=True, mark="HERE", size=1.4)
        sh.note("JUST SAVED? READ THE MAIN ONE", 1080, 450, self.mine + 0.2, 28, "middle", sh.hide(S("backup-1")))

        # a copy is not a backup
        sh.travel(IN, self.oops, GO, "ticket", mark="DELETE ALL", col=ACCENT, size=1.6)
        sh.travel(SHIP, self.oops + GO, SHIPGO, "ticket", mark="DELETE ALL", col=ACCENT, size=1.6)
        sh.note("A COPY IS NOT A BACKUP", 1080, 450, S("backup-1") + 0.4, 28, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("14 OF 50 LOST", ACCENT), ("  VS  ", GRAPHITE), ("0", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("CONFIRMED ORDERS AFTER FAILOVER, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("LOSING A MACHINE MUST NOT LOSE DATA", True), ("PAYMENTS WAIT; PAGE VIEWS DON'T", True)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Replication)
