"""Skill 75 · DDoS Protection — "Twenty slots, all held". Slow connections trickle one byte at a time and hold every
slot, so real customers rarely get in; an edge network holds the slow connections itself and passes only complete
requests, with the origin's address hidden. See ../engine/sketch.py."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SLOTS = (1360, 300, 4, 5, 70, 80)             # x, y, cols, rows, dx, dy
EDGE = (900, 340, 120, 480)
rng = random.Random(75)
BOTS = [(rng.uniform(140, 520), rng.uniform(280, 780)) for _ in range(26)]
USER = (300, 860)


def slot_xy(i):
    x, y, c, r, dx, dy = SLOTS
    return x + (i % c) * dx, y + (i // c) * dy


class Ddos(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.fill0 = S("cause-1") + 0.6
        self.edge = S("how-1") + 0.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        edge = t >= self.edge

        # the server's twenty slots
        x, y, c, r, dx, dy = SLOTS
        sh.ink(rect(x - 30, y - 60, c * dx + 40, r * dy + 80, 12), GRAPHITE, 5, -2)
        sh.label("YOUR SERVER: 20 SLOTS", x - 30 + (c * dx + 40) / 2, y - 90, -2, 24)
        held = 0 if edge else int(clamp((t - self.fill0) / 2.4) * 20) if t >= self.fill0 else 3
        for i in range(20):
            sx, sy = slot_xy(i)
            busy = i < held
            sh.fill(rect(sx, sy, dx - 14, dy - 20, 6), ACCENT if busy else WHITE, alpha=0.8 if busy else 1)
            sh.ink(rect(sx, sy, dx - 14, dy - 20, 6), GRAPHITE, 2.5, double=False)
        if edge:
            served = 3 + int(2 * ((t * 3) % 5))
            for i in range(served):
                sx, sy = slot_xy(i)
                sh.fill(rect(sx, sy, dx - 14, dy - 20, 6), PEN, alpha=0.7)

        # the bots, trickling one byte at a time
        bot_a = sh.show(S("cause-1")) if not edge else 1.0
        for i, (bx, by) in enumerate(BOTS):
            sh.dot(bx, by, 7, ACCENT, bot_a)
            if t >= S("cause-1") and (int(t * 3 + i) % 4 == 0):
                target = (EDGE[0] - 10, by) if edge else slot_xy(i % 20)
                sh.ink(lines((bx + 10, by, *target)), ACCENT, 1.5, alpha=0.35 * bot_a, double=False)
        sh.note("ONE BYTE AT A TIME", 330, 240, S("cause-1") + 1.0, 26, "middle", sh.hide(S("name-1")))

        # a real customer, mostly turned away
        sh.person(*USER, -2, "CUSTOMER", PEN, size=0.8)
        tgt = (EDGE[0] - 10, 700) if edge else (x - 40, y + r * dy - 40)
        lane = Lane((USER[0] + 60, USER[1] - 30), tgt)
        for k in range(30):
            s = S("hook-1") + 0.8 + k * 1.5
            if s > S("where-1"):
                break
            ok = edge or s < self.fill0 + 1.0
            sh.travel(lane, s, 0.6, "dot", PEN, size=0.8)
            if not ok:
                sh.travel(lane, s + 0.6, 0.5, "ticket", reverse=True, mark="FULL", col=ACCENT, size=1.0)
        sh.title_block(S("cause-1") + 0.4, self.number, "DDoS protection")

        # naming it; the edge holds slow connections and passes complete requests
        sh.title("DDOS PROTECTION", S("name-1") + 0.15)
        if edge:
            ex, ey, ew, eh = EDGE
            sh.marker(rect(ex, ey, ew, eh, 10), MK1, self.edge, 0.4)
            sh.ink(rect(ex, ey, ew, eh, 10), PEN, 6, self.edge, 0.5)
            sh.label("EDGE", ex + ew / 2, ey - 26, self.edge + 0.2, 28, col=PEN, bold=1.0)
            for k in range(6):
                s0 = self.edge + 1.0 + k * 0.7
                s = s0 + 4.2 * max(0, (t - s0) // 4.2)
                sx, sy = slot_xy(k)
                sh.travel(Lane((ex + ew + 10, ey + 60 + k * 70), (sx - 30, sy + 30)), s, 0.6, "ticket", mark="OK",
                          size=1.0)
            sh.note("SERVER ADDRESS: HIDDEN", ex + ew / 2, ey + eh + 50, S("how-2") + 0.4, 24, "middle",
                    sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("6%", ACCENT), ("  VS  ", GRAPHITE), ("100%", PEN)], 1460, 860, 52, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("REAL REQUESTS SERVED, IN OUR SIMULATION", 1460, 900, S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("ANY PUBLIC APP; EDGE OFTEN FREE", True), ("A SPENDING CAP", True)),
                     1100, 760, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Ddos)
