"""Skill 5 · API Gateways — "The photo leak". Three parts of an app each check visitors on their own and the newest
forgot one; a gate in front of every part runs one checklist, lifts its arm only when every row passes, and the
parts become reachable only through it. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SX, SW, SH = 1300, 130, 160                   # the parts: x, width, height
SY = [200, 420, 640]
PARTS = ("PAYMENTS", "PROFILES", "PHOTOS")
DIRECT = [Lane((300, 640), (SX - 20, y + SH / 2)) for y in SY]   # before the gate: straight to each part
GATE = (700, 860, 520, 720)                   # left post, right post, beam, ground
IN = Lane((300, 640), (700, 640))
OUT = [Lane((860, 640), (SX - 20, y + SH / 2)) for y in SY]
ROWS = ("WHO ARE YOU?", "WHAT DID YOU SEND?", "HOW OFTEN?", "WHICH PART?")
CARD = (590, 250, 380, 230)                   # the checklist on the gate


class ApiGateways(Video):
    start_cam = (1400, 500, 1.6)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.good = S("how-1") + 0.3              # a request that passes every row
        self.bad = S("payoff-1") + 0.3            # a request that fails "what did you send?"

    def gate(self, sh, at):
        l, r, top, ground = GATE
        sh.guide(lines((l - 140, ground, r + 120, ground)), at, 0.3)
        for x in (l, r):
            sh.marker(rect(x - 10, top, 20, ground - top), MK1, at + 0.5)
            sh.ink(box(x - 10, top, 20, ground - top, over=6), GRAPHITE, 5, at + 0.1, 0.4)
        sh.ink(lines((l - 30, top, r + 30, top), over=10), GRAPHITE, 6, at + 0.3, 0.3)

    def arm(self, sh, at, lift):
        """The barrier: a striped orange arm from the left post, raised by `lift` (0 down, 1 up)."""
        a = sh.show(at, 0.3)
        if a <= 0:
            return
        l, r = GATE[0], GATE[1]
        c = sh.c
        c.save()
        c.rotate(-78 * ease_in_out(lift), l, 640)
        sh.fill(rect(l, 632, r - l + 10, 16, 3), WHITE, alpha=a)
        for i in range(4):
            sh.fill(rect(l + 8 + i * 40, 632, 20, 16), ACCENT, alpha=a)
        sh.ink(rect(l, 632, r - l + 10, 16, 3), ACCENT_DARK, 3, alpha=a, double=False)
        c.restore()
        sh.dot(l, 640, 9, GRAPHITE, a)

    def check_run(self, sh, t0, fail=None):
        """One request at the gate: each row ticked in turn, a cross at the row that fails; it ends on its own."""
        x, y = CARD[0], CARD[1]
        end = t0 + 0.9 + (len(ROWS) if fail is None else fail + 1) * 0.45 + 2.6
        a = sh.hide(end, 0.4)
        for k in range(len(ROWS) if fail is None else fail + 1):
            mark = sh.cross if k == fail else sh.check
            mark(x + 38, y + 92 + k * 38, t0 + 0.9 + k * 0.45, ACCENT if k == fail else PEN, 0.7, a)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the three parts, drawn before the film starts, each with its own little row of checks
        own = sh.hide(S("how-2") + 1.0, 0.5)
        for k, y in enumerate(SY):
            sh.server(SX, y, -2, None, SW, SH)
            sh.label(PARTS[k], SX + SW + 110, y + SH / 2 - 14, -2, 30)
            for i in range(3):
                bad = k == 2 and i == 0
                (sh.cross if bad else sh.check)(SX + SW + 62 + i * 40, y + SH / 2 + 30, -2 if not bad else
                                                S("cause-2") + 0.5, ACCENT if bad else PEN, 0.5, own)
        sh.note("EACH PART CHECKS ON ITS OWN", 1430, 140, S("cause-1") + 1.2, 28, "middle", sh.hide(S("name-1")))
        sh.ink(loop(SX + SW + 62, SY[2] + SH / 2 + 30, 34, 30, grow=0.05), ACCENT, 5, S("cause-2") + 0.8, 0.4,
               sh.hide(S("name-1")), double=False)

        # the leak: photos streaming out of the unguarded part
        for i in range(10):
            sh.travel(DIRECT[2], S("hook-2") + 0.3 + i * 0.3, 1.1, "ticket", reverse=True, size=0.8)
            sh.travel(DIRECT[2], S("cause-2") + 1.6 + i * 0.3, 1.1, "ticket", reverse=True, size=0.8)
        sh.stamp("NO LOGIN", SX + SW / 2, SY[2] + SH / 2, S("hook-2") + 0.6, ACCENT, 26, alpha=sh.hide(S("name-1")))

        # the visitor and the old direct routes
        at = S("cause-1") + 0.2
        sh.person(200, 590, at, size=0.9)
        sh.note("ANYONE", 200, 770, at + 0.3, 28, "middle")
        old = sh.hide(S("name-2"), 0.4)
        for i, lane in enumerate(DIRECT):
            sh.dotted(lane.path(), at=at + 0.3 + i * 0.1, dur=0.5, alpha=old)
        sh.title_block(at + 0.9, self.number, "API gateways")

        # naming it, and the gate with its checklist
        sh.title("API GATEWAY", S("name-1") + 0.15)
        at = S("name-2")
        self.gate(sh, at)
        gone = sh.hide(S("where-1"))
        sh.dotted(IN.path(), at=at + 0.5, dur=0.4, alpha=gone)
        for i, lane in enumerate(OUT):
            sh.dotted(lane.path(), at=at + 0.6 + i * 0.1, dur=0.4)
        cx, cy, cw, ch = CARD
        sh.board(cx, cy, cw, ch, at + 0.4, "ONE CHECKLIST", gone)
        for k, row in enumerate(ROWS):
            sh.text(row, cx + 70, cy + 102 + k * 38, 26, at=at + 0.8 + k * 0.2, bold=0.5, alpha=gone)
        lift = prog(t, self.good + 2.7, 0.4) - prog(t, self.good + 4.4, 0.4)
        self.arm(sh, at + 0.6, lift)

        # one request passes every row and goes to photos; later, one fails a row and is sent back
        self.check_run(sh, self.good)
        sh.travel(IN, self.good, 0.9)
        sh.travel(OUT[2], self.good + 3.0, 0.8)
        self.check_run(sh, self.bad, fail=1)
        sh.travel(IN, self.bad, 0.9)
        sh.travel(IN, self.bad + 2.0, 0.9, reverse=True)
        sh.note("STOPPED HERE", 640, 790, self.bad + 1.9, 28, "middle", sh.hide(S("where-1")))

        # only through the gate; and who decides what
        sh.note("ONLY THROUGH THE GATE", 1060, 850, S("how-2") + 1.2, 28, "middle", sh.hide(S("payoff-1")))
        for i, s in enumerate(("THE GATE: WHO YOU ARE", "EACH PART: WHAT YOU MAY TOUCH")):
            sh.note(s, 1430, 110 + i * 36, S("auth-1") + 0.3 + i * 1.6, 26, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("STOPPED AT THE GATE", PEN)], 100, 880, 52, at=self.bad + 2.4, alpha=fade, bold=1.4)
        sh.note("A BAD REQUEST, IN OUR TEST. THE APP DID NOTHING", 104, 930, self.bad + 3.0, 24, alpha=fade)
        sh.checklist((("SEVERAL PARTS, SAME CHECKS", True), ("ONE SMALL APP: ITS FRAMEWORK IS THE GATE", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 30)


if __name__ == "__main__":
    run(__file__, ApiGateways)
