"""Skill 10 · Circuit Breakers — "The frozen weather widget". A hung service makes every page wait and pile up; a
switch on the wire counts five failures, flips open so calls fail at once with a fallback, waits, lets one test call
through, and closes when it works. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

WIRE_Y = 615
TO_SWITCH = Lane((400, WIRE_Y), (790, WIRE_Y))
TO_SERVICE = Lane((890, WIRE_Y), (1490, WIRE_Y))
SWITCH = (760, 520, 160, 190)
PIVOT, LEVER = (790, WIRE_Y), 100
HANG = 2.0                                    # how long a call waits on the hung service before failing


class CircuitBreakers(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.hung = (S("hook-2") + 0.2, S("how-2") + 0.5)
        self.open_at = S("how-1") + 2.5
        self.test_at = S("how-2") + 1.5
        self.close_at = self.test_at + 2.1
        self.calls = []
        t = S("hook-2") + 0.1
        while t < S("where-1"):
            if t < self.open_at:
                kind = "hang" if self.hung[0] <= t + 0.9 < self.hung[1] else "ok"
            elif t < self.close_at:
                kind = "fast-fail"
            else:
                kind = "ok"
            if not (self.test_at - 0.3 < t < self.test_at + 2.2):
                self.calls.append((t, kind))
            t += 0.3

    def end(self, t0, kind):
        return t0 + {"hang": 0.9 + HANG, "ok": 1.8, "fast-fail": 0.8}[kind]

    def angle(self, t):
        shut = ease_in_out(prog(t, self.close_at, 0.2))
        up = ease_in_out(prog(t, self.open_at, 0.2))
        test = ease_in_out(prog(t, self.test_at, 0.2))
        return -62 * up * (1 - shut) + 34 * test * (1 - shut)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, the weather service, the wire between them
        sh.app(140, 500, -2, w=240, h=200)
        sh.server(1500, 520, -2, None, 150, 190, lights=(ACCENT if self.hung[0] <= t < self.hung[1] else GRAPHITE,) * 3)
        sh.label("WEATHER SERVICE", 1575, 760, -2, 28)
        sh.ink(lines((390, WIRE_Y, 790, WIRE_Y), (890, WIRE_Y, 1500, WIRE_Y)), GRAPHITE, 4, -2, double=False)
        sh.ink(lines((790, WIRE_Y, 890, WIRE_Y)), GRAPHITE, 4, -2, alpha=sh.hide(S("name-2") + 0.4, 0.1),
               double=False)
        waiting = sum(1 for t0, kind in self.calls if t0 <= t < self.end(t0, kind))
        fold = sh.hide(S("payoff-1"))
        sh.text([(f"WAITING: {waiting}", ACCENT if waiting > 4 else PEN)], 260, 400, 32, "middle",
                at=S("hook-2") + 0.4, alpha=fold, bold=0.8)
        sh.note("WEATHER: UNAVAILABLE", 260, 350, self.open_at + 0.6, 26, "middle", fold * sh.hide(self.close_at))
        sh.stamp("FROZEN", 260, 770, S("hook-2") + 2.0, ACCENT, 32, alpha=sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Circuit breakers")
        sh.dimension(890, 1490, 520, "2 s WAIT, THEN FAIL", S("cause-1") + 0.6, sh.hide(S("name-1")))

        # calls: through to the service and back; hung ones sit and fail; once open, they bounce off the switch
        for t0, kind in self.calls:
            if kind == "fast-fail":
                sh.travel(TO_SWITCH, t0, 0.4)
                sh.travel(TO_SWITCH, t0 + 0.4, 0.4, "ticket", reverse=True, mark="N/A")
                continue
            sh.travel(TO_SWITCH, t0, 0.4)
            sh.travel(TO_SERVICE, t0 + 0.4, 0.5)
            if kind == "hang" and t0 + 0.9 <= t < t0 + 0.9 + HANG:
                sh.dot(1470, WIRE_Y - 30 + 12 * ((t0 * 10) % 6), 9, GRAPHITE, 0.6)
            if kind == "ok":
                sh.travel(TO_SERVICE, t0 + 0.9, 0.5, "ticket", reverse=True)
                sh.travel(TO_SWITCH, t0 + 1.4, 0.4, "ticket", reverse=True)

        # naming it: the switch, its lever, its count of failures
        sh.title("CIRCUIT BREAKER", S("name-1") + 0.15)
        at = S("name-2")
        x, y, w, h = SWITCH
        sh.fill(rect(x, y, w, h, 10), PAPER, at)
        sh.marker(poly((x + w, y + 8), (x + w + 24, y + 28), (x + w + 24, y + h), (x + w, y + h)), MK1, at + 0.5)
        sh.ink(rect(x, y, w, h, 10), GRAPHITE, 6, at, 0.4)
        for cx in (PIVOT[0], PIVOT[0] + LEVER):
            sh.fill(circle(cx, WIRE_Y, 10), GRAPHITE, at + 0.3)
        if t >= at + 0.4:
            a = self.angle(t)
            sh.c.save()
            sh.c.rotate(a, *PIVOT)
            sh.ink(lines((PIVOT[0], WIRE_Y, PIVOT[0] + LEVER, WIRE_Y)), ACCENT if a < -5 else GRAPHITE, 10,
                   double=False, alpha=sh.show(at + 0.4))
            sh.c.restore()
        state = "OPEN" if self.open_at <= t < self.test_at else "TESTING" if self.test_at <= t < self.close_at \
            else "CLOSED"
        sh.text([(state, ACCENT if state == "OPEN" else GRAPHITE)], x + w / 2, y - 26, 34, "middle", at=at + 0.6,
                bold=1.2, alpha=1.0)
        fails = sum(1 for i in range(5) if t >= S("how-1") + 0.3 + i * 0.45)
        tally = sh.hide(self.close_at + 0.5)
        if fails:
            sh.text(f"FAILURES IN A ROW: {fails}", x + w / 2, y + h + 44, 26, "middle", alpha=tally, bold=0.6)
        if self.open_at <= t < self.test_at:
            p = prog(t, self.open_at, self.test_at - self.open_at)
            sh.ink(arc(x + w / 2, y + h / 2, 118, -90, 360 * (1 - p)), PEN, 3, double=False)
            sh.note("PAUSE", x + w + 50, y + 30, None, 24)

        # the one test call, and its answer
        sh.travel(TO_SWITCH, self.test_at + 0.1, 0.4, "dot", PEN)
        sh.travel(TO_SERVICE, self.test_at + 0.5, 0.5, "dot", PEN)
        sh.travel(TO_SERVICE, self.test_at + 1.0, 0.5, "ticket", reverse=True, mark="OK")
        sh.travel(TO_SWITCH, self.test_at + 1.5, 0.4, "ticket", reverse=True, mark="OK")
        sh.check(x + w / 2, y + h + 100, self.close_at, PEN, 1.0, sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("30× LESS WAITING", PEN)], 120, 330, 60, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("DURING THE OUTAGE, IN OUR TEST", 124, 392, S("payoff-1") + 1.0, 26, alpha=fade)
        sh.checklist((("MANY VISITORS, ONE SHAKY SERVICE", True), ("A FALLBACK TO SHOW", True),
                      ("ONE JOB AT A TIME: TIMEOUT + RETRY", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, CircuitBreakers)
