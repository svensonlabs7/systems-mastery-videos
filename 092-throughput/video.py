"""Skill 92 · Throughput — "A hundred percent busy, five percent useful". Past capacity the line grows until every
request waits longer than its user will, and the server works on abandoned requests; turning new requests away at the
door keeps every second spent on someone still waiting. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SERVER = (1380, 420, 170, 210)
HEAD, QY, STEP = 1310, 525, 46
GAUGES = ((640, 830, "BUSY"), (1100, 830, "USEFUL, IN TIME"))


class Throughput(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.surge = S("hook-1") + 3.0
        self.shed = S("how-1") + 2.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        shed = t >= self.shed

        # the server and its line
        x, y, w, h = SERVER
        sh.server(x, y, -2, None, w, h)
        sh.label("SERVER: 100 / SECOND", x + w / 2, y + h + 34, -2, 24)
        if t < self.surge:
            n = 3
        elif not shed:
            n = min(21, 3 + int((t - self.surge) * 2.4))
        else:
            n = max(5, 21 - int((t - self.shed) * 8))
        for k in range(n):
            gone = (not shed) and k > 6 and t >= self.surge + 2
            col = MK1 if gone else WHITE
            sh.ticket(HEAD - k * STEP, QY, 0.95, 0.5 if gone else 1.0, fill_col=col)
        if not shed and t >= self.surge + 2:
            sh.note("USERS ALREADY GAVE UP ON THESE", HEAD - 13 * STEP, QY - 60, self.surge + 2.4, 24, "middle",
                    sh.hide(S("how-1")))
        if shed and t < S("where-1"):
            for k in range(6):
                s = t - ((t + k * 0.17) % 1.0)
                lane = Lane((200, QY + 90), (HEAD - 6 * STEP, QY + 40))
                sh.travel(lane, s, 0.4, "dot", PEN, size=0.7)
                sh.travel(lane, s + 0.4, 0.4, "ticket", reverse=True, mark="BUSY", col=MK1, size=0.9)
            sh.note("TOO LONG TO ANSWER IN TIME: TURNED AWAY", 600, QY + 160, self.shed + 0.2, 24, "middle",
                    sh.hide(S("payoff-1")))
        sh.label("ARRIVING: 150 / SECOND" if t >= self.surge else "ARRIVING: 60 / SECOND", 400, 420, None, 28,
                 col=ACCENT if t >= self.surge else GRAPHITE)

        # two gauges: busy, and useful in time
        useful = 100 if t < self.surge + 1.5 else (5 if not shed else 100 if t >= self.shed + 1.0 else 50)
        for i, (gx, gy, label) in enumerate(GAUGES):
            v = 100 if i == 0 else useful
            sh.ink(arc(gx, gy, 90, 180, 180), GRAPHITE, 5, -2, double=False)
            sh.ink(arc(gx, gy, 90, 180, 180 * v / 100), PEN if v >= 90 else ACCENT, 12, -2, double=False)
            sh.text(f"{v}%", gx, gy - 14, 36, "middle", alpha=1.0, bold=1.4)
            sh.label(label, gx, gy + 44, -2, 24)
        sh.title_block(S("cause-1") + 0.4, self.number, "Throughput")
        sh.title("THROUGHPUT", S("name-1") + 0.15)
        sh.note("THE SLOWEST PART SETS THE LIMIT", x + w / 2, y - 40, S("how-2") + 3.4, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5%", ACCENT), ("  VS  ", GRAPHITE), ("100%", PEN)], 1460, 820, 52, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("USEFUL WORK AT 1.5x CAPACITY, IN OUR TEST", 1460, 870, S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("KNOW YOUR CAPACITY FIRST", True), ("COUNT ANSWERS IN TIME", True)),
                     200, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Throughput)
