"""Skill 13 · Exponential Backoff — "Fifty copies at once". Retries land as waves taller than the service can take,
first at once and then on the same doubling schedule; doubling plus a random extra spreads them below the line, and
a "come back in 60 s" beats any formula. See ../engine/sketch.py."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

AXIS_Y, X0, X1 = 800, 380, 1760              # the chart of arrivals over time
CAP_Y = AXIS_Y - 60                           # what the service can take at one moment (12 arrivals)
STEP, BUCKET = 5, 12                          # a stacked arrival's height, and the width of one moment
N = 50


def waves(xs):
    return [(x, i) for x in xs for i in range(N)]


def jittered(seed=13):
    """Each client waits random(0, cap) with the cap doubling each round; a moment that stays under the line is served."""
    rng, left, out, base = random.Random(seed), list(range(N)), [], X0 + 40
    for n in range(5):
        cap = 200 * 2 ** n
        spots = {c: base + rng.uniform(0, cap) for c in left}
        counts = {}
        for c, x in sorted(spots.items(), key=lambda kv: kv[1]):
            b = int(x // BUCKET)
            counts[b] = counts.get(b, 0) + 1
            out.append((b * BUCKET + BUCKET / 2, counts[b] - 1))
        left = [c for c, x in spots.items() if counts[int(x // BUCKET)] > 12]
        base += cap
        if not left:
            break
    return out


class ExponentialBackoff(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.phases = [
            (S("hook-2"), S("cause-2") - 0.2, waves(range(X0 + 60, X1 - 40, 120))),
            (S("cause-2"), S("name-2") - 0.2, waves([X0 + 60, X0 + 120, X0 + 240, X0 + 480, X0 + 960])),
            (S("how-2"), S("where-1"), jittered()),
        ]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # fifty copies of your app, the payment service, and the chart of when retries arrive
        for i in range(N):
            sh.dot(120 + (i % 10) * 24, 560 + (i // 10) * 24, 6, PEN)
        sh.note("50 COPIES OF YOUR APP", 228, 720, -2, 26, "middle")
        over = any(s <= t < e for s, e, _ in self.phases[:2])
        sh.server(1560, 270, -2, None, 130, 160, lights=(ACCENT if over else GRAPHITE,) * 3)
        sh.label("PAYMENT SERVICE", 1625, 470, -2, 26)
        at = S("hook-1") + 0.8
        sh.ink(lines((X0, AXIS_Y, X1, AXIS_Y)), GRAPHITE, 5, at, 0.5)
        sh.arrow(lines((X1 - 20, AXIS_Y, X1 + 20, AXIS_Y)), at + 0.5, col=GRAPHITE, width=5)
        sh.note("TIME", X1, AXIS_Y + 40, at + 0.6, 26, "middle")
        sh.dotted(lines((X0, CAP_Y, X1, CAP_Y)), ACCENT, 4, at + 0.8, 0.5)
        sh.note("WHAT IT CAN TAKE AT ONCE", X1, CAP_Y - 18, at + 1.0, 22, "end")
        sh.title_block(S("cause-1") + 0.4, self.number, "Exponential backoff")

        # each phase's arrivals drop onto the chart left to right, then clear for the next
        labels = ("RETRY AT ONCE", "DOUBLE THE WAIT", "DOUBLE + RANDOM EXTRA")
        for (s, e, arrivals), label in zip(self.phases, labels):
            if not s <= t < e + 0.4:
                continue
            a = sh.hide(e, 0.4)
            span = (e - s) * 0.8
            for x, k in arrivals:
                if t >= s + (x - X0) / (X1 - X0) * span:
                    y = AXIS_Y - 8 - k * STEP
                    sh.dot(x, y, 3.2, ACCENT if y < CAP_Y and label != labels[2] else PEN if k < 12 else GRAPHITE, a)
            sh.note(label, X0 + 10, 520, s + 0.2, 28, alpha=a)

        # naming it: the waits, doubling, each with an orange random extra
        sh.title("EXPONENTIAL BACKOFF", S("name-1") + 0.15)
        bars = sh.hide(S("payoff-1"))
        rng = random.Random(4)
        for n in range(4):
            y, wlen = 330 + n * 40, 40 * 2 ** n
            at = S("name-2") + 0.4 + n * 0.3
            sh.ink(lines((720, y, 720 + wlen, y)), GRAPHITE, 8, at, 0.3, bars, double=False)
            extra = rng.uniform(0.2, 1.0) * wlen
            sh.ink(lines((724 + wlen, y, 724 + wlen + extra, y)), ACCENT, 8, S("name-2") + 2.4 + n * 0.2, 0.3, bars,
                   double=False)
            sh.note(f"×{2 ** n}", 700, y + 8, at, 22, "end", bars)
        sh.note("WAIT", 720, 300, S("name-2") + 0.3, 24, alpha=bars)
        sh.note("+ RANDOM", 1060, 300, S("name-2") + 2.4, 24, alpha=bars)

        # when the service says when, do that
        sh.note("\"COME BACK IN 60 s\"", 1625, 220, S("told-1") + 0.4, 26, "middle", sh.hide(S("where-1")))
        sh.check(1460, 330, S("told-1") + 2.4, PEN, 1.0, sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO JITTER: NEVER", ACCENT)], 120, 330, 46, at=S("payoff-1") + 0.6, alpha=fade, bold=1.4)
        sh.text([("JITTER: 0.3 s", PEN)], 120, 392, 46, at=S("payoff-1") + 3.4, alpha=fade, bold=1.4)
        sh.note("50 CLIENTS, IN OUR TEST", 124, 440, S("payoff-1") + 1.2, 24, alpha=fade)
        sh.checklist((("MANY CLIENTS, ONE SERVICE", True), ("ONE CALLER, ONE RETRY: FIXED WAIT", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ExponentialBackoff)
