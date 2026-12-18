"""Skill 11 · Timeouts — "Six hours in line". One call to the print shop never answers and the whole line of orders
waits behind it; a timer on the call rings, the app reports and moves on, and then stops the work it left running.
See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CALL = Lane((560, 615), (1490, 615))
CLOCK = (1000, 450, 58)                       # the timer: centre and radius
GEAR = (1575, 455, 26)                        # the work running at the print shop
LIMIT = 1.5                                   # the timer's run, on screen ("1 second")


class Timeouts(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.ring = S("how-1") + 0.2 + LIMIT
        self.next = [self.ring + 0.8 + k * 1.3 for k in range(5)]
        self.stop = S("how-2") + 4.0

    def gear(self, sh, at):
        cx, cy, r = GEAR
        a = sh.show(at, 0.3)
        if a <= 0:
            return
        sh.c.save()
        sh.c.rotate(min(sh.t, self.stop) * 160, cx, cy)
        sh.ink(circle(cx, cy, r), GRAPHITE, 5, alpha=a, double=False)
        for i in range(8):
            sh.c.save()
            sh.c.rotate(i * 45, cx, cy)
            sh.ink(lines((cx, cy - r, cx, cy - r - 12)), GRAPHITE, 7, alpha=a, double=False)
            sh.c.restore()
        sh.c.restore()
        sh.fill(circle(cx, cy, 8), GRAPHITE, alpha=a)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the line of orders, your app, the print shop and the wire between
        done = sum(1 for n in self.next if t >= n + 1.0)
        waiting = 6 - sum(1 for n in self.next if t >= n)
        for i in range(waiting):
            sh.ticket(290 - i * 48, 660, 0.8)
        sh.note(f"ORDERS WAITING: {waiting}", 170, 760, -2, 26, "middle")
        sh.app(330, 500, -2, w=220, h=200)
        sh.server(1500, 520, -2, None, 150, 190)
        sh.label("PRINT SHOP", 1575, 760, -2, 28)
        sh.ink(lines((560, 615, 1500, 615)), GRAPHITE, 4, -2, double=False)
        sh.title_block(S("cause-1") + 0.4, self.number, "Timeouts")

        # the hung call: it reaches the shop and sits; the app waits, hour after hour
        sh.travel(CALL, S("hook-1") + 0.8, 1.0)
        hung = S("hook-1") + 1.8 <= t < self.ring
        if hung:
            sh.dot(1470, 615, 12)
            sh.note("…", 1440, 590, None, 40, "end")
        span = (S("name-1") - S("hook-2")) or 1
        hours = 6 * clamp((t - S("hook-2")) / span) if t >= S("hook-2") else 0
        sh.text(f"WAITED: {int(hours)} h {int(hours * 60) % 60:02d} m", 1000, 560, 30, "middle",
                at=S("hook-2") + 0.2, alpha=sh.hide(S("name-2")), bold=0.8)
        self.gear(sh, S("hook-1") + 1.8)
        sh.cross(1575, 455, self.stop, ACCENT, 1.3)

        # naming it: the timer on the call
        sh.title("TIMEOUT", S("name-1") + 0.15)
        cx, cy, r = CLOCK
        at = S("name-2") + 0.2
        sh.fill(circle(cx, cy, r), WHITE, at)
        sh.ink(circle(cx, cy, r), GRAPHITE, 6, at, 0.4)
        sh.ink(lines((cx, cy - r - 4, cx, cy - r - 18), (cx - 14, cy - r - 20, cx + 14, cy - r - 20)), GRAPHITE, 5,
               at + 0.3, 0.2, double=False)
        sh.marker(circle(cx + 6, cy + 6, r), MK1, at + 0.4, alpha=0.5)
        p = prog(t, S("how-1") + 0.2, LIMIT)
        rang = t >= self.ring
        if p > 0 and t < self.ring + 1.2:
            sh.fill(parse(f"M{cx} {cy} L{cx} {cy - r + 6} A{r - 6} {r - 6} 0 {1 if p > 0.5 else 0} 1 "
                          f"{cx + (r - 6) * math.sin(p * 2 * math.pi)} {cy - (r - 6) * math.cos(p * 2 * math.pi)} Z"),
                    ACCENT, alpha=0.5 if not rang else 0.9)
        if at <= t:
            sh.c.save()
            sh.c.rotate(360 * p, cx, cy)
            sh.ink(lines((cx, cy, cx, cy - r + 12)), GRAPHITE, 5, double=False)
            sh.c.restore()
            sh.fill(circle(cx, cy, 6), GRAPHITE)
        sh.label("1 s", cx, cy + r + 34, at + 0.5, 30, bold=1.0)
        sh.stamp("TIME'S UP", cx, cy - r - 50, self.ring, ACCENT, 26, alpha=sh.hide(self.ring + 1.6))

        # time's up: the app gets "timed out" back, reports it, and moves on; later calls answer quickly
        sh.travel(CALL, self.ring, 0.8, "ticket", reverse=True, mark="TIMED OUT", size=1.4)
        sh.note("REPORTED, MOVING ON", 440, 396, self.ring + 0.8, 26, "middle", sh.hide(S("how-2") + 0.5))
        for n in self.next:
            sh.travel(CALL, n, 0.5)
            sh.travel(CALL, n + 0.5, 0.5, "ticket", reverse=True)

        # the work it left running, still costing; then stopped
        sh.ink(loop(1575, 455, 70, 62, grow=0.05), ACCENT, 5, S("how-2") + 1.6, 0.4, sh.hide(self.stop + 1.5),
               double=False)
        sh.note("STILL RUNNING, STILL COSTING", 1575, 340, S("how-2") + 2.0, 24, "middle", sh.hide(self.stop))
        sh.travel(CALL, self.stop - 0.6, 0.6, "dot", PEN)
        sh.note("STOPPED", 1575, 340, self.stop + 0.1, 26, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("1 SECOND, NOT NEVER", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("THE HUNG CALL, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 26, alpha=fade)
        sh.checklist((("EVERY CALL TO ANOTHER MACHINE", True), ("GENEROUS, FROM REAL DURATIONS", True),
                      ("TOO SHORT: NORMAL WORK FAILS", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Timeouts)
