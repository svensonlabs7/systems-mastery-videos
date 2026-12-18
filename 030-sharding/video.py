"""Skill 30 · Sharding — "One machine on fire". Orders split by date all land on today's machine; hashing the key
spreads them across all four, searches that carry the key ask one machine, and a hash ring keeps growth cheap.
See ../engine/sketch.py."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SX, SY, SW, SH = [420, 760, 1100, 1440], 600, 150, 170
DATES = ("2023", "2024", "2025", "TODAY")
ROUTER = (880, 300, 160, 80)
DROP = [Lane((960, 390), (x + SW / 2, SY - 70)) for x in SX]
RING = (1640, 300, 90)
BAR_MAX = 150


class Sharding(Video):
    start_cam = (930, 620, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        rng = random.Random(30)
        self.a = [(S("hook-1") + 0.5 + i * 0.25, 3) for i in range(int((S("name-1") - S("hook-1") - 1.0) / 0.25))]
        self.b = [(S("how-1") + 0.4 + i * 0.18, rng.randrange(4)) for i in range(int((S("how-2") - S("how-1")) / 0.18))]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the router and four machines, each with a load bar
        x, y, w, h = ROUTER
        sh.fill(rect(x, y, w, h, 10), WHITE, -2)
        sh.ink(rect(x, y, w, h, 10), GRAPHITE, 5, -2)
        sh.label("ROUTER", x + w / 2, y + h / 2 + 6, -2, 28, bold=1.0)
        phase_b = t >= S("how-1")
        writes = self.b if phase_b else self.a
        load = [sum(1 for s, k in writes if k == i and t >= s + 0.5) for i in range(4)]
        hot = not phase_b and t >= S("hook-1") + 2
        for i, sx in enumerate(SX):
            sh.server(sx, SY, -2, None, SW, SH, lights=(ACCENT if hot and i == 3 else GRAPHITE,) * 3)
            sh.label(f"SHARD {i + 1}", sx + SW / 2, SY + SH + 36, -2, 26)
            sh.note(DATES[i], sx + SW / 2, SY + SH + 72, -2, 24, "middle", sh.hide(S("how-1")))
            sh.dotted(DROP[i].path(), at=-2)
            bh = min(BAR_MAX, load[i] * (6 if not phase_b else 9))
            bx = sx + SW + 40
            sh.ink(rect(bx, SY + SH - BAR_MAX, 18, BAR_MAX, 3), MK2, 2, -2, double=False)
            if bh:
                sh.fill(rect(bx, SY + SH - bh, 18, bh, 3), ACCENT if hot and i == 3 else PEN, alpha=0.85)
        for s, k in writes:
            sh.travel(DROP[k], s, 0.5, "ticket", mark=None, size=0.8)
        sh.stamp("ON FIRE", SX[3] + SW / 2, SY - 110, S("hook-2") + 0.8, ACCENT, 28, alpha=sh.hide(S("how-1")))
        sh.note("IDLE", (SX[0] + SX[2] + SW) / 2, SY - 26, S("hook-2") + 1.6, 30, "middle", sh.hide(S("how-1")))
        sh.note("SPLIT BY DATE: TODAY = ONE MACHINE", 120, 450, S("cause-1") + 1.6, 24, "start",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Sharding")

        # naming it; then a hashed key spreads the writes
        sh.title("SHARDING", S("name-1") + 0.15)
        sh.note("SPLIT BY HASH(ORDER ID)", 120, 450, S("how-1") + 0.4, 24, "start", sh.hide(S("how-2")))

        # a search without the key asks everyone; with the key, one machine
        for i, start in ((i, S("how-2") + 1.6) for i in range(4)):
            sh.travel(DROP[i], start, 0.5, "dot", ACCENT, size=0.8)
        sh.note("NO KEY: ASKS ALL FOUR", 120, 450, S("how-2") + 1.4, 24, "start", sh.hide(S("how-2") + 3.4))
        sh.travel(DROP[1], S("how-2") + 3.6, 0.5, "dot", PEN, size=0.9)
        sh.note("WITH THE KEY: ONE", 120, 450, S("how-2") + 3.5, 24, "start", sh.hide(S("grow-1")))

        # growth: a fifth machine on a hash ring takes only its slice
        cx, cy, r = RING
        at = S("grow-1") + 0.3
        ring = sh.hide(S("payoff-1"))
        sh.ink(circle(cx, cy, r), GRAPHITE, 4, at, 0.5, ring, double=False)
        for i in range(4):
            a = math.radians(-90 + i * 90)
            sh.fill(circle(cx + r * math.cos(a), cy + r * math.sin(a), 10), PEN, at + 0.4, alpha=ring)
        a5 = math.radians(-90 + 45)
        sh.ink(arc(cx, cy, r, -90, 45), ACCENT, 9, S("grow-1") + 4.0, 0.4, ring, double=False)
        sh.fill(circle(cx + r * math.cos(a5), cy + r * math.sin(a5), 12), ACCENT, S("grow-1") + 3.8, alpha=ring)
        sh.text([("DIVISION: 80% MOVES", ACCENT)], cx, cy + r + 50, 24, "middle", at=S("grow-1") + 1.4, alpha=ring,
                bold=0.8)
        sh.text([("RING: 20% MOVES", PEN)], cx, cy + r + 86, 24, "middle", at=S("grow-1") + 4.2, alpha=ring, bold=0.8)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("1 MACHINE", ACCENT), ("  VS  ", GRAPHITE), ("ALL 4", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("10,000 NEW ORDERS, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("ONE DATABASE TRULY CAN'T KEEP UP", True), ("TRY BIGGER, REPLICAS, CACHE FIRST", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Sharding)
