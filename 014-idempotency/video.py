"""Skill 14 · Idempotency — "Charged twice". The bank charges, the reply is lost, the customer taps again and is
charged again; with a ticket per payment the bank records ticket → result and answers a repeat with the first result.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PAY = Lane((1530, 450), (865, 505))           # the phone to the bank
PHONE = (1540, 150)
LEDGER = (200, 470, 380, 300)
SEEN = (930, 640, 470, 190)                   # the bank's book of tickets
GO = 1.0


class Idempotency(Video):
    start_cam = (1270, 450, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.r1, self.r2 = S("hook-1") + 0.6, S("hook-2") + 0.3
        self.a7, self.a7_again, self.b2 = S("how-1") + 0.3, S("how-2") + 0.2, S("reuse-1") + 0.3
        # (start, end) of each wait on the phone, and what it says once paid
        self.waits = [(self.r1, self.r2 + 2.0, "$40"), (self.a7, self.a7_again + 2.2, "$40"),
                      (self.b2, self.b2 + 2.2, "$25")]

    def screen(self, sh, x, y):
        t = sh.t
        cur = [w for w in self.waits if w[0] <= t] or [self.waits[0]]
        start, end, amount = cur[-1]
        sh.text("CHECKOUT", x + 120, y + 196, 20, "middle", bold=0.6)
        btn = rect(x + 30, y + 236, 180, 56, 12)
        sh.fill(btn, MK1)
        sh.ink(btn, GRAPHITE, 3, double=False)
        sh.text(f"PAY {amount}", x + 120, y + 272, 24, "middle", bold=0.9)
        if start <= t < end:
            sh.c.save()
            sh.c.rotate((t * 360) % 360, x + 120, y + 350)
            sh.ink(arc(x + 120, y + 350, 22, 0, 270), ACCENT, 6, double=False)
            sh.c.restore()
        elif t >= end:
            sh.check(x + 120, y + 350, end, PEN, 1.2)
            sh.text([("PAID", PEN)], x + 120, y + 405, 24, "middle", bold=0.8)
        for tap in (self.r1, self.r2, self.a7, self.b2):
            if tap <= t < tap + 0.4:
                sh.ink(circle(x + 120, y + 264, 46 + 40 * (t - tap)), PEN, 3, alpha=1 - (t - tap) / 0.4, double=False)

    def request(self, sh, t0, mark=None, lost=False, reply=None):
        sh.travel(PAY, t0, GO, "ticket" if mark else "dot", mark=mark, size=1.3)
        if lost:
            p = prog(sh.t, t0 + GO + 0.2, 0.5)
            if 0 < p < 1:
                sh.ticket(*PAY.at(PAY.len * (1 - p * 0.5)), 1.0, mark=reply)
            if t0 + GO + 0.7 <= sh.t < t0 + GO + 1.5:
                mx, my = PAY.at(PAY.len * 0.5)
                sh.ink(poly((mx - 20, my - 26), (mx, my - 8), (mx - 16, my + 6), (mx + 6, my + 24), closed=False),
                       ACCENT, 5, double=False)
        else:
            sh.travel(PAY, t0 + GO + 0.2, GO, "ticket", reverse=True, mark=reply, size=1.3)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the phone, the bank, the line between, the bank's list of charges
        sh.phone("9:41", "", "", x=PHONE[0], y=PHONE[1], screen=self.screen)
        sh.server(700, 420, -2, None, 150, 190)
        sh.label("BANK", 775, 660, -2, 30, bold=1.0)
        sh.dotted(PAY.path(), at=-2)
        x, y, w, h = LEDGER
        sh.board(x, y, w, h, -2, "CHARGES")
        rows = sh.hide(S("name-2"), 0.4)
        sh.text("$40  CHARGED", x + 30, y + 106, 28, at=self.r1 + GO, bold=0.8, alpha=rows)
        sh.text([("$40  CHARGED", ACCENT)], x + 30, y + 150, 28, at=self.r2 + GO, bold=0.8, alpha=rows)
        sh.stamp("CHARGED TWICE", x + w / 2, y + 230, self.r2 + 2.6, ACCENT, 28, alpha=rows)

        # the first tap goes through and its reply is lost; the second is a brand-new charge
        self.request(sh, self.r1, lost=True, reply="OK")
        self.request(sh, self.r2, reply="OK")
        sh.note("REPLY LOST", 1200, 420, S("cause-1") + 1.2, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Idempotency")

        # naming it: a ticket per payment, and the bank's book of tickets
        sh.title("IDEMPOTENCY", S("name-1") + 0.15)
        bx, by, bw, bh = SEEN
        sh.board(bx, by, bw, bh, S("name-2") + 0.4, "TICKETS SEEN")
        self.request(sh, self.a7, mark="A7", lost=True, reply="OK")
        sh.text("$40  ·  A7", x + 30, y + 106, 28, at=self.a7 + GO, bold=0.8)
        sh.text("A7: CHARGED $40", bx + 30, by + 104, 28, at=self.a7 + GO + 0.2, bold=0.8)
        self.request(sh, self.a7_again, mark="A7", reply="SAME")
        sh.ink(loop(bx + 140, by + 96, 140, 26, grow=0.04), ACCENT, 5, self.a7_again + GO + 0.1, 0.4,
               sh.hide(S("reuse-1")), double=False)
        sh.note("SAME TICKET: SAME ANSWER", bx + bw / 2, by + bh + 40, self.a7_again + GO + 0.3, 26, "middle",
                sh.hide(S("payoff-1")))
        sh.note("NO SECOND CHARGE", x + w / 2, y + h + 40, self.a7_again + GO + 0.8, 26, "middle",
                sh.hide(S("payoff-1")))

        # a new purchase, a new ticket
        self.request(sh, self.b2, mark="B2", reply="OK")
        sh.text("$25  ·  B2", x + 30, y + 150, 28, at=self.b2 + GO, bold=0.8)
        sh.text("B2: CHARGED $25", bx + 30, by + 148, 28, at=self.b2 + GO + 0.2, bold=0.8)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5 TRIES, 1 CHARGE", PEN)], 120, 330, 60, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("FIVE AT ONCE, ONE TICKET, IN OUR TEST", 124, 392, S("payoff-1") + 1.0, 26, alpha=fade)
        sh.checklist((("CHARGES, MESSAGES, NEW RECORDS", True), ("READING DATA: ALREADY SAFE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Idempotency)
