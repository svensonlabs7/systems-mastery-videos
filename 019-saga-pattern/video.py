"""Skill 19 · Saga — "Declined, but booked". Flight and hotel are reserved and the card is declined, leaving both
held; with an undo under every step the saga runs them backwards, a log records each finished step, and the trip
stays pending until the end. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

STEPS = ("FLIGHT", "HOTEL", "CARD")
UNDOS = ("CANCEL", "RELEASE", "REFUND")
SX, SY, SW, SH = [420, 760, 1100], 420, 240, 140
UY = 640                                      # the undo row
LOG = (1430, 400, 420, 300)


class Saga(Video):
    start_cam = (900, 520, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.done = [S("hook-1") + 1.2, S("hook-1") + 2.4, S("hook-2") + 0.3]
        self.undone = [S("how-1") + 3.4, S("how-1") + 2.2, None]

    def status(self, i, t):
        if i == 2:
            return ("DECLINED", ACCENT) if t >= self.done[2] else ("", GRAPHITE)
        if self.undone[i] and t >= self.undone[i]:
            return ("CANCELLED" if i == 0 else "RELEASED", PEN)
        return ("RESERVED", GRAPHITE) if t >= self.done[i] else ("", GRAPHITE)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the three steps, done in order
        for i, x in enumerate(SX):
            sh.marker(rect(x + 8, SY + 8, SW, SH, 10), MK1, -2)
            sh.fill(rect(x, SY, SW, SH, 10), WHITE, -2)
            sh.ink(rect(x, SY, SW, SH, 10), GRAPHITE, 5, -2)
            sh.label(f"{i + 1}. {STEPS[i]}", x + SW / 2, SY + 44, -2, 30, bold=1.0)
            s, col = self.status(i, t)
            if s:
                sh.text([(s, col)], x + SW / 2, SY + 104, 28, "middle", bold=0.9)
            if i < 2:
                sh.arrow(lines((x + SW + 12, SY + SH / 2, SX[i + 1] - 12, SY + SH / 2)), -2, col=GRAPHITE, width=4)
        sh.cross(SX[2] + SW - 26, SY + 26, self.done[2], ACCENT, 0.8)
        held = sh.hide(S("how-1") + 2.2)
        for i in range(2):
            sh.ink(loop(SX[i] + SW / 2, SY + 100, 100, 26, grow=0.05), ACCENT, 5, S("hook-2") + 1.6 + i * 0.3, 0.4,
                   held if i == 1 else sh.hide(S("how-1") + 3.4), double=False)
        sh.note("STILL HELD", SX[0] + SW / 2, SY + SH + 50, S("hook-2") + 2.2, 28, "middle", sh.hide(S("name-2")))
        sh.note("NO WAY BACK", SX[1] + SW / 2, SY + SH + 50, S("cause-1") + 1.0, 28, "middle", sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Sagas")

        # naming it: an undo under every step
        sh.title("SAGA", S("name-1") + 0.15)
        at = S("name-2") + 1.0
        for i, x in enumerate(SX):
            sh.dotted(rect(x + 20, UY, SW - 40, 70, 8), at=at + i * 0.3, dur=0.3)
            sh.label(f"UNDO: {UNDOS[i]}", x + SW / 2, UY + 40, at + 0.2 + i * 0.3, 24, col=PEN)
            sh.ink(lines((x + SW / 2, SY + SH + 10, x + SW / 2, UY - 10)), PEN, 3, at + i * 0.3, 0.2, double=False)

        # the undos run backwards: release the hotel, then cancel the flight
        back = poly((SX[2] + 40, UY + 110), (SX[1] + SW / 2, UY + 110), (SX[0] + SW / 2, UY + 110), closed=False)
        sh.ink(back, ACCENT, 6, S("how-1") + 1.2, 2.4, sh.hide(S("payoff-1")), double=False)
        sh.arrow(lines((SX[0] + SW / 2 + 30, UY + 110, SX[0] + SW / 2, UY + 110)), S("how-1") + 3.5, col=ACCENT,
                 width=6, alpha=sh.hide(S("payoff-1")))
        sh.note("BACKWARDS", SX[1] + SW / 2, UY + 150, S("how-1") + 1.6, 26, "middle", sh.hide(S("payoff-1")))

        # the saga log
        lx, ly, lw, lh = LOG
        sh.board(lx, ly, lw, lh, S("how-2") + 0.3, "SAGA LOG")
        rows = ("FLIGHT: DONE", "HOTEL: DONE", "CARD: FAILED", "UNDO HOTEL: DONE", "UNDO FLIGHT: DONE")
        for k, row in enumerate(rows):
            sh.text(row, lx + 30, ly + 96 + k * 40, 24, at=S("how-2") + 0.9 + k * 0.4, bold=0.6)

        # the trip stays pending until the end
        at = S("pending-1") + 0.3
        tag = "TRIP: PENDING" if t < S("pending-1") + 3.0 else "TRIP: CANCELLED"
        sh.text([(tag, ACCENT if "PENDING" in tag else PEN)], SX[1] + SW / 2, 350, 34, "middle", at=at, bold=1.2)
        sh.note("NO CONFIRMATION EMAIL YET", SX[1] + SW / 2, 300, at + 0.8, 24, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("2 ORPHANED", ACCENT), ("  VS  ", GRAPHITE), ("0", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("CRASH AFTER TWO STEPS: NO LOG VS LOG", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("ACROSS SERVICES, NO SHARED SAVE", True), ("ONE DATABASE: JUST ONE SAVE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Saga)
