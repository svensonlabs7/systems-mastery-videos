"""Skill 44 · Backpressure — "The line that never errors". Orders arrive a little faster than the worker finishes
them and join an endless line, so waits grow and outlast the rush; a line capped at twenty answers "busy, try again"
when full, and nobody waits more than two seconds. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

HEAD, QY, STEP = 1420, 600, 30                # the front of the line, its height, ticket spacing
SRC = (130, QY)
BOT = (1580, 470)
MAXV, CAP = 36, 20


class Backpressure(Video):
    start_cam = (900, 560, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.t0, self.rush_end = S("hook-1") + 0.5, S("cause-2")
        self.rate = MAXV / (self.rush_end - self.t0)
        self.q0 = S("how-1") + 0.5

    def depth(self, t):
        S = self.S
        if t < S("name-1"):
            if t < self.rush_end:
                return self.rate * max(0, t - self.t0)
            return max(0, MAXV - 2.5 * (t - self.rush_end))
        if t < S("how-1"):
            return 0
        return min(CAP, 8 * max(0, t - self.q0))

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the worker and its line
        sh.robot(*BOT, -2, "WORKER")
        sh.ink(lines((HEAD - MAXV * STEP - 20, QY + 34, HEAD + 40, QY + 34)), GRAPHITE, 3, -2, double=False)
        d = self.depth(t)
        n = int(d)
        for k in range(min(n, MAXV)):
            sh.ticket(HEAD - k * STEP, QY, 0.55)
        if n > MAXV:
            sh.note(f"+{n - MAXV}", HEAD - MAXV * STEP - 40, QY + 8, None, 26, "end")
        wait = d / 3 if t < S("name-1") else d / 10
        sh.text(f"IN LINE: {n}", 1180, 400, 32, "middle", alpha=1.0, bold=1.0)
        sh.text([(f"WAIT: {wait:.1f} s", ACCENT if wait > 3 else PEN)], 1180, 450, 32, "middle", alpha=1.0, bold=1.0)

        # arrivals join the tail of the line
        busy = self.t0 <= t < S("name-1") or t >= self.q0
        if busy:
            for k in range(3):
                s = t - ((t + k * 0.12) % 0.36)
                tail = HEAD - min(n, MAXV) * STEP
                lane = Lane(SRC, (max(tail, SRC[0] + 10), QY))
                if not (t >= self.q0 and n >= CAP):
                    sh.travel(lane, s, 0.36, "dot", PEN, size=0.7)
        sh.note("A LINE NEVER ERRORS", 860, 760, S("cause-1") + 1.6, 28, "middle", sh.hide(S("cause-2")))
        sh.note("RUSH OVER, LINE STILL LONG", 860, 760, self.rush_end + 0.4, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Backpressure")

        # naming it; then a line capped at twenty, which answers "busy" when full
        sh.title("BACKPRESSURE", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        gx = HEAD - CAP * STEP + 6
        sh.ink(lines((gx, QY - 60, gx, QY + 60)), ACCENT, 7, S("how-1") + 0.8, 0.3, late, double=False)
        sh.note("LIMIT: 20", gx, QY - 80, S("how-1") + 1.0, 26, "middle", late)
        if t >= self.q0 and n >= CAP and t < S("where-1"):
            for k in range(2):
                s = t - ((t + k * 0.5) % 1.0)
                lane = Lane(SRC, (gx - 30, QY))
                sh.travel(lane, s, 0.5, "dot", PEN, size=0.7)
                sh.travel(lane, s + 0.5, 0.5, "ticket", reverse=True, mark="BUSY", col=ACCENT, size=1.2)
        sh.note("\"BUSY, TRY AGAIN SHORTLY\"", 400, 520, S("how-1") + 3.4, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("11.8 s", ACCENT), ("  VS  ", GRAPHITE), ("2 s", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("SLOWEST WAITS: ENDLESS VS CAPPED LINE, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("WORK CAN ARRIVE FASTER THAN IT'S DONE", True), ("WATCH WAIT TIMES, NOT JUST ERRORS", True)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Backpressure)
