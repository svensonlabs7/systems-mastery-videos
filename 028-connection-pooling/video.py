"""Skill 28 · Connection Pooling — "A handshake per page". Each page opens a new connection and pays hello, encryption
and login before its one query; a pool of five lends connections that come back after use, and five that never come
back leave the next request waiting until it fails. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ROAD = Lane((380, 640), (1470, 640))
RACK = (740, 300, 440, 150)
SLOTS = [RACK[0] + 60 + i * 80 for i in range(5)]
SLOT_Y = RACK[1] + 100
STEP = 0.35                                   # one leg of a round trip


def plug(sh, x, y, col=WHITE, alpha=1.0):
    r = rect(x - 22, y - 14, 44, 28, 6)
    sh.fill(r, col, alpha=alpha)
    sh.ink(r, GRAPHITE, 3, alpha=alpha, double=False)
    sh.ink(lines((x - 8, y - 14, x - 8, y - 26), (x + 8, y - 14, x + 8, y - 26)), GRAPHITE, 4, alpha=alpha,
           double=False)


class ConnectionPooling(Video):
    start_cam = (900, 560, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.fresh = [S("hook-2") + 0.2 + i * 1.2 for i in range(3)] + [S("cause-1") + 0.4]
        self.borrows = [(S("how-1") + 0.4 + i * 0.6, i % 5) for i in range(6)]
        self.leaks = [(S("leak-1") + 0.8 + i * 0.3, i) for i in range(5)]
        self.starved = S("leak-1") + 2.8

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, the database, the road
        sh.app(140, 520, -2, w=220, h=190)
        sh.db(1580, 560, -2, "DATABASE", rx=100, h=160)
        sh.dotted(ROAD.path(), at=-2)

        # without a pool: hello, encryption, login, then the query, then the connection is thrown away
        legs = ("HELLO", "ENCRYPTION", "LOG IN", "QUERY")
        for k, s in enumerate(self.fresh):
            slow = k == len(self.fresh) - 1
            step = STEP * (2.2 if slow else 1)
            for i, leg in enumerate(legs):
                a = s + i * 2 * step
                sh.travel(ROAD, a, step, "dot", ACCENT if i < 3 else PEN, size=0.8)
                sh.travel(ROAD, a + step, step, "dot", ACCENT if i < 3 else PEN, reverse=True, size=0.8)
                if slow:
                    sh.note(leg, 925, 600, a, 30, "middle", sh.show(a) * sh.hide(a + 2 * step, 0.1))
            if slow:
                sh.cross(925, 700, s + 8 * step, ACCENT, 1.2, sh.hide(S("name-1")))
                sh.note("THROWN AWAY", 925, 770, s + 8 * step, 26, "middle", sh.hide(S("name-1")))
        sh.note("A NEW CONNECTION, EVERY PAGE", 925, 500, S("hook-2") + 0.4, 28, "middle", sh.hide(S("cause-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Connection pooling")

        # naming it: five connections, opened once, kept on a rack
        sh.title("CONNECTION POOL", S("name-1") + 0.15)
        x, y, w, h = RACK
        at = S("name-2") + 0.3
        sh.board(x, y, w, h, at, "THE POOL: 5")
        out = {}
        for s, k in self.borrows:
            if s + 0.3 <= t < s + 0.3 + 4 * STEP:
                out[k] = (s + 0.3, False)
        for s, k in self.leaks:
            if t >= s:
                out[k] = (s, True)
        for k, sx in enumerate(SLOTS):
            sh.ink(rect(sx - 28, SLOT_Y - 22, 56, 44, 6), MK2, 2, at + 0.4, 0.2, double=False)
            if t >= at + 0.6 + k * 0.1 and k not in out:
                plug(sh, sx, SLOT_Y)
            elif k in out and out[k][1]:
                sh.dotted(rect(sx - 28, SLOT_Y - 22, 56, 44, 6), ACCENT, 3)

        # borrowing: a request takes a connection down the road and puts it back
        for s, k in self.borrows:
            sh.travel(ROAD, s, 0.3, "dot", PEN, size=0.8)
            p = prog(t, s + 0.3, 2 * STEP)
            q = prog(t, s + 0.3 + 2 * STEP, 2 * STEP)
            if 0 < p < 1 or 0 < q < 1:
                f = p if q == 0 else 1 - q
                plug(sh, lerp(SLOTS[k], 1460, f), lerp(SLOT_Y, 600, f))
        sh.note("BORROW, USE, GIVE BACK", x + w / 2, 760, S("how-1") + 0.8, 28, "middle", sh.hide(S("how-2")))
        sh.note("BIGGER ISN'T FASTER", x + w / 2, 760, S("how-2") + 0.6, 28, "middle", sh.hide(S("leak-1")))

        # the leak: five taken, never returned; the next request waits, then fails
        for s, k in self.leaks:
            f = prog(t, s, 0.5)
            if f > 0 and t < S("where-1"):
                plug(sh, lerp(SLOTS[k], 1240 + k * 52, f), lerp(SLOT_Y, 800, f), ACCENT,
                     sh.hide(S("payoff-1")))
        sh.note("NEVER RETURNED", 1344, 860, self.leaks[-1][0] + 0.4, 26, "middle", sh.hide(S("payoff-1")))
        if self.starved <= t < S("payoff-1"):
            sh.dot(700, 470, 12, PEN)
            p = prog(t, self.starved, 2.4)
            sh.ink(arc(700, 470, 30, -90, 360 * p), ACCENT, 4, double=False)
        sh.cross(700, 470, self.starved + 2.4, ACCENT, 1.2, sh.hide(S("payoff-1")))
        sh.note("WAITED, THEN FAILED", 700, 540, self.starved + 2.5, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("86 ms", ACCENT), ("  VS  ", GRAPHITE), ("23 ms", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("NEW CONNECTION VS POOLED, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("REPEATED CALLS TO ONE SERVER", True), ("REUSE ONE CLIENT", True)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ConnectionPooling)
