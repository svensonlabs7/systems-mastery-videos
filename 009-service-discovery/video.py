"""Skill 9 · Service Discovery — "The new address". The app calls a typed-in address that died overnight; a phone
book lists every copy by name, each copy checks in every few seconds, and a copy that stops checking in is erased.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SX, SW, SH = 1490, 110, 140                   # payment copies: x, width, height
SY = [240, 450, 660]
ADDR = ("No. 12", "No. 47", "No. 63")
BOOK = (640, 270, 470, 270)
ROW_Y = [370, 420]                            # the book's rows for No. 47 and No. 63
OLD = Lane((370, 640), (SX - 10, SY[0] + SH / 2))          # the typed-in address
LOOKUP = Lane((370, 560), (BOOK[0] - 10, 470))
CALL = Lane((370, 650), (SX - 10, SY[1] + SH / 2))
BEATS = [Lane((SX - 10, SY[k] + SH / 2), (BOOK[0] + BOOK[2] + 10, ROW_Y[k - 1] - 8)) for k in (1, 2)]
TTL, EVERY = 6, 1.5


class ServiceDiscovery(Video):
    start_cam = (560, 520, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.dies = [S("hook-2") + 0.5, 999, S("how-2") + 1.0]
        self.born = [-2, S("hook-2") + 1.2, S("cause-1") + 0.8]
        self.listed = [None, S("name-2") + 1.0, S("name-2") + 1.8]
        self.beats = {k: [b for b in (self.listed[k] + i * EVERY for i in range(60)) if b < self.dies[k]]
                      for k in (1, 2)}

    def seen(self, k, t):
        past = [b for b in self.beats[k] if b + 0.5 <= t]
        return t - (past[-1] + 0.5) if past else 0.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, and the address it was given
        sh.app(140, 520, -2, w=220, h=190)
        sh.note("CALLS: No. 12", 250, 400, -2, 28, "middle", sh.hide(S("how-1")))
        sh.note("CALLS: \"PAYMENTS\"", 250, 400, S("how-1") + 0.3, 28, "middle", sh.hide(S("where-1")))
        sh.dotted(OLD.path(), at=S("hook-1") + 0.6, dur=0.6, alpha=sh.hide(S("name-1")))

        # the payment copies: No. 12 dies overnight, No. 47 and No. 63 appear on new addresses
        for k in range(3):
            if t < self.born[k] or (k == 0 and t >= S("name-2")):
                continue
            dead = t >= self.dies[k]
            sh.server(SX, SY[k], self.born[k], None, SW, SH, lights=(ACCENT if dead else GRAPHITE,) * 3,
                      alpha=0.5 if dead else 1.0)
            sh.label(ADDR[k], SX + SW + 90, SY[k] + SH / 2, self.born[k] + 0.3, 30)
            if dead:
                sh.cross(SX + SW / 2, SY[k] + SH / 2, self.dies[k], ACCENT, 1.3)
        sh.label("PAYMENTS", SX + SW / 2 + 40, 190, -2, 30, bold=1.0)
        sh.travel(OLD, S("hook-2") + 2.2, 1.0)
        sh.stamp("CHECKOUT FAILED", 1150, 330, S("hook-2") + 3.2, ACCENT, 26, alpha=sh.hide(S("name-1")))
        sh.note("NEW COPY, NEW ADDRESS", 1545, 870, S("cause-1") + 1.2, 26, "middle", sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Service discovery")

        # naming it: the phone book, each copy writing itself in
        sh.title("SERVICE DISCOVERY", S("name-1") + 0.15)
        x, y, w, h = BOOK
        at = S("name-2") + 0.2
        sh.board(x, y, w, h, at, "PHONE BOOK")
        for k in (1, 2):
            erased = self.dies[k] + TTL - 0.5
            row = sh.hide(erased + 1.2, 0.5)
            ry = ROW_Y[k - 1]
            if self.listed[k] <= t:
                sh.text(f"PAYMENTS: {ADDR[k]}", x + 30, ry, 26, at=self.listed[k], bold=0.6, alpha=row)
            if S("how-2") <= t:
                late = self.seen(k, t) >= 3
                sh.text([(f"SEEN {int(self.seen(k, t))}s AGO", ACCENT if late else PEN)], x + w - 26, ry, 22,
                        "end", alpha=row * sh.show(S("how-2"), 0.3))
            sh.ink(lines((x + 24, ry - 8, x + w - 20, ry - 12)), ACCENT, 6, erased, 0.3, row, double=False)

        # the lookup by name, then the call to whoever is listed
        sh.dotted(LOOKUP.path(), at=S("how-1") + 0.2, dur=0.4, alpha=sh.hide(S("where-1")))
        sh.travel(LOOKUP, S("how-1") + 0.6, 0.7)
        sh.travel(LOOKUP, S("how-1") + 1.4, 0.7, "ticket", reverse=True, mark="47")
        sh.dotted(CALL.path(), at=S("how-1") + 2.0, dur=0.5, alpha=sh.hide(S("where-1")))
        sh.travel(CALL, S("how-1") + 2.2, 1.0)
        sh.check(SX - 40, SY[1] + 10, S("how-1") + 3.2, PEN, 0.9, sh.hide(S("how-2")))

        # check-ins, every few seconds, from every live copy
        for i, k in enumerate((1, 2)):
            for b in self.beats[k]:
                sh.travel(BEATS[i], b, 0.5, "dot", PEN, reverse=False, size=0.6)
        sh.note("EVERY COPY CHECKS IN", 1250, 860, S("how-2") + 0.4, 26, "middle", sh.hide(S("payoff-1")))
        sh.note("SILENT TOO LONG: ERASED", x + w / 2, y + h - 34, self.dies[2] + TTL - 0.3, 24, "middle",
                sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("FAILED CALLS: 10", PEN)], 100, 880, 52, at=S("payoff-1") + 3.2, alpha=fade, bold=1.4)
        w1 = text_width("FAILED CALLS: 10", 52)
        sh.arrow(lines((118 + w1, 862, 186 + w1, 862)), S("payoff-1") + 3.8, col=GRAPHITE, width=4, alpha=fade)
        sh.text([("3", PEN)], 206 + w1, 880, 52, at=S("payoff-1") + 4.0, alpha=fade, bold=1.4)
        sh.note("ONE CRASHED COPY, IN OUR TEST", 104, 930, S("payoff-1") + 4.4, 24,
                alpha=fade)
        sh.checklist((("COPIES SCALE UP, DOWN, OR MOVE", True), ("FIXED ADDRESSES: A CONFIG FILE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ServiceDiscovery)
