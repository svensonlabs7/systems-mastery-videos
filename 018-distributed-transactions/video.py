"""Skill 18 · Distributed Transactions — "The vanishing hundred". Two accounts in two databases, saved one after the
other, lose $100 when the app crashes between saves; a coordinator's vote keeps them in step but locks everyone when
it dies; one database with one save covers both. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DBS = ((760, "SAVINGS"), (1300, "CHECKING"))
DB_Y, RX, DH = 540, 110, 170
TO_SAVINGS = Lane((350, 650), (640, 650))
COIN = Lane((880, 620), (1180, 620))
BOT = (1030, 290)


def money(v):
    return f"${v:,}"


class DistributedTransactions(Video):
    start_cam = (850, 600, 1.3)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.debit, self.crash = S("hook-1") + 1.8, S("hook-2") + 0.4
        self.commit = S("name-2") + 3.6
        self.dead = S("how-1") + 2.2
        self.merge, self.one_save = S("how-2") + 1.2, S("how-2") + 3.4

    def balances(self, t):
        S = self.S
        if t < S("name-1"):
            return (900 if t >= self.debit else 1000), 1000
        if t < self.commit:
            return 1000, 1000
        if t < self.one_save:
            return 900, 1100
        return 800, 1200

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        sav, chk = self.balances(t)

        # your app, and the two accounts in two databases
        sh.app(120, 520, -2, w=220, h=190)
        two = sh.hide(self.merge, 0.5)
        for (cx, name), v in zip(DBS, (sav, chk)):
            sh.db(cx, DB_Y, -2, f"{name} DATABASE", rx=RX, h=DH, alpha=two)
            sh.text(money(v), cx, DB_Y + 110, 34, "middle", alpha=two, bold=1.0)
        total = sav + chk
        sh.text([(f"TOTAL: {money(total)}", ACCENT if total != 2000 else PEN)], 1030, 860, 36, "middle", at=-2,
                alpha=1.0, bold=1.0)

        # the hook: the debit lands, the app crashes before the credit, the coin is lost on the way
        sh.travel(TO_SAVINGS, self.debit - 0.6, 0.6)
        p = prog(t, S("hook-2") - 0.2, 1.0)
        if 0 < p and t < self.crash + 0.6:
            sh.coin(*COIN.at(COIN.len * min(p, 0.55)), 0.5, 1 - prog(t, self.crash, 0.5))
        if self.crash <= t < S("name-1"):
            mx, my = COIN.at(COIN.len * 0.55)
            sh.ink(poly((mx - 16, my - 30), (mx + 4, my - 10), (mx - 12, my + 6), (mx + 8, my + 26), closed=False),
                   ACCENT, 5, double=False)
        sh.stamp("CRASH", 230, 470, self.crash, ACCENT, 32, alpha=sh.hide(S("name-1")))
        for i, (x, y) in enumerate(((495, 630), (1030, 590))):
            sh.label(f"SAVE {i + 1}", x, y, S("cause-1") + 1.0 + i * 0.6, 24, col=PEN, alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Transactions")

        # naming it: a coordinator asks both to get ready, then says commit
        sh.title("DISTRIBUTED TRANSACTION", S("name-1") + 0.15)
        at = S("name-2") + 0.3
        coord = sh.hide(self.merge, 0.5)
        dead = self.dead <= t < self.merge
        sh.robot(BOT[0], BOT[1], at, "COORDINATOR", ACCENT if dead else GRAPHITE, alpha=coord)
        for cx, _ in DBS:
            sh.dotted(lines((BOT[0] + (-80 if cx < BOT[0] else 80), BOT[1] + 80, cx, DB_Y - 20)), at=at + 0.4,
                      dur=0.4, alpha=coord)
        for k, base in enumerate((S("name-2") + 1.6, S("how-1") + 0.4)):
            hide = sh.hide(base + 1.8 if k == 0 else self.merge)
            sh.note("GET READY?", BOT[0] + 100, BOT[1] + 30, base, 26, alpha=hide)
            for cx, _ in DBS:
                sh.note("YES", cx, DB_Y - 40, base + 0.8, 26, "middle", hide)
        sh.note("COMMIT", BOT[0] + 100, BOT[1] + 30, self.commit - 0.2, 26, alpha=sh.hide(S("how-1")))
        if dead:
            sh.cross(BOT[0], BOT[1] + 55, self.dead, ACCENT, 1.6)
        for cx, _ in DBS:
            lx, ly = cx + RX - 10, DB_Y + 20
            sh.ink(arc(lx, ly - 18, 13, 180, 180), ACCENT, 5, self.dead + 0.4, 0.2, sh.hide(self.merge), double=False)
            sh.fill(rect(lx - 18, ly - 18, 36, 30, 4), ACCENT, self.dead + 0.5, alpha=sh.hide(self.merge))
        sh.note("LOCKED, WAITING FOR A DECISION", 1030, 812, self.dead + 0.8, 26, "middle", sh.hide(self.merge))

        # one database, one save for both
        at = self.merge + 0.2
        sh.db(1030, 480, at, "ONE DATABASE", rx=200, ry=36, h=260, hero=True)
        sh.text(f"SAVINGS   {money(sav)}", 1030, 610, 32, "middle", at=at + 0.6, bold=0.9)
        sh.text(f"CHECKING  {money(chk)}", 1030, 660, 32, "middle", at=at + 0.8, bold=0.9)
        sh.ink(poly((820, 578), (806, 578), (806, 674), (820, 674), closed=False), ACCENT, 6, self.one_save - 0.3, 0.3, double=False)
        sh.note("ONE SAVE", 790, 630, self.one_save, 26, "end")

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("$1,900", ACCENT), ("  VS  ", GRAPHITE), ("$2,000", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("TWO SAVES VS ONE, WITH A CRASH, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("MUST CHANGE TOGETHER: ONE PLACE", True), ("ACROSS SERVICES: STEPS + UNDO", True)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, DistributedTransactions)
