"""Skill 37 · Pessimistic Locking — "The single line". Checkout locks every seat and holds the lock while the card is
charged, so the whole site queues; locking one seat just long enough to reserve it lets customers flow, and a short
timeout offers the next free seat instead of hanging. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

COLS, ROWS = 6, 4
GX, GY, SW_, SH_, DX, DY = 900, 380, 64, 56, 84, 80
QUEUE_X, QUEUE_Y = [600 - i * 44 for i in range(10)], 600
TO_GRID = Lane((640, 600), (880, 520))
CHARGE = 2.4                                   # the slow step


def seat(i):
    return GX + (i % COLS) * DX, GY + (i // COLS) * DY


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


class PessimisticLocking(Video):
    start_cam = (1000, 540, 1.3)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        t0 = S("hook-1") + 1.2
        self.slow = [t0 + k * (CHARGE + 0.5) for k in range(int((S("name-1") - t0) / (CHARGE + 0.5)))]
        self.fast = [S("how-1") + 0.8 + k * 0.45 for k in range(int((S("how-2") - S("how-1") - 1.0) / 0.45))]
        self.held = S("how-2") + 0.6                    # someone holds seat 0 while a newcomer waits
        self.gave_up = self.held + 1.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the seats, filling as they are sold
        sold = sum(1 for s in self.slow if t >= s + CHARGE + 0.4) if not phase2 else \
            sum(1 for s in self.fast if t >= s + 0.35) + (1 if t >= self.gave_up + 0.6 else 0)
        for i in range(COLS * ROWS):
            x, y = seat(i)
            taken = i < sold or (phase2 and i == COLS * ROWS - 1 and t >= self.held)
            sh.fill(rect(x, y, SW_, SH_, 8), PEN if taken else WHITE, -2, alpha=0.5 if taken else 1.0)
            sh.ink(rect(x, y, SW_, SH_, 8), GRAPHITE, 3, -2, double=False)
        sh.label("SEATS", GX + (COLS * DX) / 2 - 10, GY + ROWS * DY + 60, -2, 28)

        # the line of customers
        served = sum(1 for s in self.slow if t >= s) if not phase2 else sum(1 for s in self.fast if t >= s)
        waiting = max(0, 10 - served) if not phase2 else max(0, 10 - served % 10)
        for k in range(min(waiting, 10)):
            sh.person(QUEUE_X[k], QUEUE_Y, -2, None, PEN, 1.0, 0.5)
        sh.dotted(TO_GRID.path(), at=-2)
        if not phase2:
            sh.text([(f"WAITING IN LINE: {8 + int(max(0, t - S('hook-2')) * 3)}", ACCENT)], 400, 740, 30,
                    "middle", at=S("hook-2"), alpha=sh.hide(S("name-1")), bold=0.9)

        # the slow way: one lock over every seat, held through the card charge
        early = sh.hide(S("name-1"))
        for s in self.slow:
            sh.travel(TO_GRID, s, 0.4, "dot", PEN, size=0.8)
            if s + 0.4 <= t < s + 0.4 + CHARGE:
                sh.ink(rect(GX - 24, GY - 70, COLS * DX + 30, ROWS * DY + 90, 14), ACCENT, 6, double=False,
                       alpha=early)
                padlock(sh, GX + COLS * DX / 2, GY - 70, 1.4, alpha=early)
                p = prog(t, s + 0.4, CHARGE)
                sh.ink(arc(1640, 520, 36, -90, 360 * p), PEN, 5, double=False, alpha=early)
                sh.note("CHARGING CARD…", 1640, 600, None, 24, "middle", early)
        sh.note("EVERY SEAT, WHOLE CHARGE", 1640, 380, S("cause-1") + 1.2, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Pessimistic locking")

        # naming it; then one seat, a brief hold, the charge after letting go
        sh.title("PESSIMISTIC LOCKING", S("name-1") + 0.15)
        for k, s in enumerate(self.fast):
            sh.travel(TO_GRID, s - 0.4, 0.4, "dot", PEN, size=0.8)
            if s <= t < s + 0.35:
                x, y = seat(k)
                padlock(sh, x + SW_ / 2, y + SH_ / 2 + 4, 0.8)
            p = prog(t, s + 0.35, 1.2)
            if 0 < p < 1:
                sh.coin(lerp(GX + COLS * DX, 1700, p), lerp(560, 760, p), 0.35)
        sh.note("ONE SEAT, A MOMENT", 1640, 380, S("how-1") + 0.8, 26, "middle", sh.hide(S("how-2")))
        sh.note("CARD CHARGED AFTER", 1700, 820, S("how-1") + 2.4, 24, "middle", sh.hide(S("how-2")))

        # a seat held by someone else: wait briefly, then take the next free one
        late = sh.hide(S("payoff-1"))
        if self.held <= t < S("payoff-1"):
            x, y = seat(COLS * ROWS - 1)
            padlock(sh, x + SW_ / 2, y + SH_ / 2 + 4, 0.8, alpha=late)
        if self.held <= t < self.gave_up:
            sh.ink(arc(760, 520, 30, -90, 360 * prog(t, self.held, self.gave_up - self.held)), ACCENT, 5,
                   double=False)
        sh.note("WAIT 0.5 s, THEN GIVE UP", 1640, 380, self.held + 0.2, 26, "middle", late)
        sh.note("NEXT FREE SEAT INSTEAD", 600, 440, self.gave_up + 0.2, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0.5 s", PEN), ("  VS  ", GRAPHITE), ("HANGING", ACCENT)], 120, 880, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("SECOND CHECKOUT WITH A TIMEOUT, IN OUR TEST", 124, 930, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("COLLISIONS ARE COMMON", True), ("REDOING WORK IS COSTLY", True),
                      ("RARE COLLISIONS: OPTIMISTIC", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, PessimisticLocking)
