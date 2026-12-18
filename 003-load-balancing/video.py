"""Skill 3 · Load Balancing — "Launch day". Three copies of the app; taking turns keeps feeding the one stuck on a huge
job; least-busy reads the open work and picks the shortest line, and a health check stops traffic to a dead copy."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SX, SW, SH = 1260, 130, 160                  # servers: x, width, height
SY = [200, 420, 640]                          # their tops
DESK = (640, 600, 180, 110)
IN = Lane((330, 655), (640, 655))             # users to the balancer
OUT = [Lane((820, 655), (SX - 20, y + SH / 2)) for y in SY]
TRAVEL_IN, TRAVEL_OUT, SERVE = 0.7, 0.6, 0.8


class LoadBalancing(Video):
    def setup(self):
        S, E = self.S, self.E
        self.down_at = S("health-2") + 0.3
        free = [S("cause-1"), 0.0, 0.0]           # copy one is busy with a huge job until mid-scene
        self.huge = (S("cause-1"), S("how-2") + 1.2)
        free[0] = self.huge[1]
        self.jobs, rr = [], 0
        t = S("cause-1") + 0.5
        while t < S("where-1"):
            at_desk = t + TRAVEL_IN
            if at_desk < S("how-1"):
                i = rr % 3
                rr += 1
            else:
                open_work = [sum(1 for j in self.jobs if j["srv"] == k and j["end"] > at_desk) +
                             (1 if k == 0 and self.huge[1] > at_desk else 0) for k in range(3)]
                ok = [k for k in range(3) if not (k == 1 and at_desk >= self.down_at)]
                i = min(ok, key=lambda k: (open_work[k], k))
            arrive = at_desk + TRAVEL_OUT
            start = max(arrive, free[i])
            free[i] = start + SERVE
            self.jobs.append(dict(spawn=t, desk=at_desk, srv=i, arrive=arrive, start=start, end=start + SERVE))
            t += 0.6

    def open_work(self, k, t):
        n = sum(1 for j in self.jobs if j["srv"] == k and j["desk"] <= t < j["end"])
        return n + (1 if k == 0 and self.huge[0] <= t < self.huge[1] else 0)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # three copies, drawn before the film starts
        for k, y in enumerate(SY):
            down = k == 1 and t >= self.down_at
            sh.server(SX, y, -2, None, SW, SH, lights=(ACCENT,) * 3 if down else (GRAPHITE,) * 3)
            sh.label(f"COPY {k + 1}", SX + SW + 105, y + SH / 2, -2, 32)
        sh.note("YOUR APP, × 3", SX + SW / 2, SY[0] - 50, -2, 30, "middle")

        # users, the balancer at the front, the routes
        at = S("hook-2")
        for i, (x, y) in enumerate(((200, 560), (290, 600), (210, 660))):
            sh.person(x, y, at + i * 0.1, size=0.7)
        sh.note("CUSTOMERS", 250, 780, at + 0.5, 30, "middle")
        sh.note("\"SO SLOW\"", 250, 470, at + 0.7, 34, "middle", sh.hide(S("payoff-1")))
        at = S("cause-1")
        x, y, w, h = DESK
        sh.guide(lines((x - 30, y, x + w + 30, y)), at, 0.3)
        sh.person(x + w / 2, y - 60, at, col=GRAPHITE, size=0.8)
        sh.marker(poly((x + w, y + 8), (x + w + 24, y + 26), (x + w + 24, y + h), (x + w, y + h)), MK1, at + 0.6)
        sh.fill(rect(x, y, w, h), PAPER, at + 0.2)
        sh.ink(box(x, y, w, h, over=8), GRAPHITE, 6, at + 0.2, 0.45)
        sh.label("BALANCER", x + w / 2, y + h + 34, at + 0.5, 30)
        sh.dotted(IN.path(), at=at + 0.2, dur=0.4)
        for i, lane in enumerate(OUT):
            sh.dotted(lane.path(), at=at + 0.4 + i * 0.1, dur=0.4)
        sh.title_block(at + 0.8, self.number, "Load balancing")
        sh.note("TURNS: 1, 2, 3, 1, 2, 3 …", 870, 440, at + 0.9, 30, alpha=sh.hide(S("name-1")))

        # copy one's huge job
        h0, h1 = self.huge
        sh.text([("HUGE JOB", ACCENT)], SX + SW / 2, SY[0] + SH / 2 + 6, 26, "middle", S("cause-2") + 0.3,
                alpha=sh.hide(h1, 0.3), bold=0.8)

        # naming it, and the hero: the open-work board on the desk
        sh.title("LOAD BALANCING", S("name-1") + 0.15)
        bx, by, bw, bh = 560, 300, 290, 210
        at = S("name-2") + 0.3
        gone = sh.hide(S("payoff-1"))
        sh.board(bx, by, bw, bh, at, "OPEN WORK", gone)
        if t >= at + 0.6 and gone > 0:
            counts = [self.open_work(k, t) for k in range(3)]
            for k in range(3):
                down = k == 1 and t >= self.down_at
                sh.text(f"COPY {k + 1}:  {'DOWN' if down else counts[k]}", bx + 34, by + 90 + k * 40, 30,
                        at=at + 0.6 + k * 0.15, bold=0.6, alpha=gone)
            if t >= S("how-1"):
                ok = [k for k in range(3) if not (k == 1 and t >= self.down_at)]
                k = min(ok, key=lambda i: (counts[i], i))
                sh.ink(loop(bx + 130, by + 88 + k * 40, 120, 20, grow=0.03), ACCENT, 6, alpha=gone, double=False)

        # the health check, and copy two going down
        at = S("health-1")
        for i in range(3):
            for s in (at + 0.3, at + 2.3, at + 4.3):
                sh.travel(OUT[i], s, 0.5, "dot", PEN, size=0.55)
        sh.note("ARE YOU OK?", 1000, 860, at + 0.3, 30, "middle", sh.hide(S("payoff-1")))
        sh.cross(1040, 560, self.down_at, ACCENT, 1.4)
        sh.stamp("DOWN", SX + SW / 2, SY[1] + SH / 2, self.down_at + 0.1, ACCENT, 30)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("4× SHORTER", PEN)], 120, 330, 72, at=S("payoff-1") + 0.4, alpha=fade, bold=1.8)
        sh.note("SLOWEST WAITS, IN OUR TEST", 124, 392, S("payoff-1") + 1.0, 28, alpha=fade)
        sh.checklist((("MORE THAN ONE COPY RUNNING", True), ("JUST ONE COPY? SKIP IT", False)), 100, 320,
                     S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 30)

        # requests: to the balancer, out to a copy, waiting in its line, then served
        for j in self.jobs:
            sh.travel(IN, j["spawn"], TRAVEL_IN)
            sh.travel(OUT[j["srv"]], j["desk"], TRAVEL_OUT)
            cy = SY[j["srv"]] + SH / 2
            if j["arrive"] <= t < j["start"]:
                k = sum(1 for o in self.jobs if o["srv"] == j["srv"] and o["arrive"] <= t < o["start"]
                        and o["arrive"] < j["arrive"])
                sh.dot(SX - 34 - 28 * k, cy, 12)
            elif j["start"] <= t < j["end"]:
                sh.dot(SX + 22, cy + 46, 10, GRAPHITE, 0.8)
        for k in range(3):
            waiting = sum(1 for o in self.jobs if o["srv"] == k and o["arrive"] <= t < o["start"])
            if waiting >= 3:
                sh.note(f"WAITING: {waiting}", SX - 34 - 14 * waiting, SY[k] + SH / 2 - 40, None, 26, "middle")


if __name__ == "__main__":
    run(__file__, LoadBalancing)
