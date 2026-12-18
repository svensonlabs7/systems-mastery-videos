"""Skill 6 · CI/CD — "Two greens, one broken app". Two changes each pass against yesterday's app and break it
together; a belt carries each change through a test station on top of today's app, sends the broken one back, and
ships green ones by script. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

HOME = {"A": (260, 380), "B": (260, 560)}     # each change, sitting on its copy of yesterday's app
BELT_Y, BELT = 720, (160, 1400)               # the belt's top surface and its ends
STATION = (620, 520, 200, 200)                # the test station over the belt
DOOR = 1550                                   # the app's front door, where the belt ends
RIDE = BELT_Y - 36                            # a parcel's centre while it rides


def keys(t, pts):
    """Where a thing is at time t, given (time, x, y) keyframes eased between; None outside them."""
    if t < pts[0][0] or t >= pts[-1][0]:
        return None
    for (t0, x0, y0), (t1, x1, y1) in zip(pts, pts[1:]):
        if t < t1:
            p = ease_in_out(prog(t, t0, t1 - t0))
            return lerp(x0, x1, p), lerp(y0, y1, p)


def ride(t0, name, fail=False):
    """A change's trip: down onto the belt, into the station, then on into the app or back home."""
    hx, hy = HOME[name]
    pts = [(t0, hx, hy), (t0 + 0.5, 220, RIDE), (t0 + 1.7, 720, RIDE), (t0 + 2.9, 720, RIDE)]
    if fail:
        return pts + [(t0 + 4.1, 220, RIDE), (t0 + 4.6, hx, hy)]
    return pts + [(t0 + 4.3, DOOR, RIDE)]


class CiCd(Video):
    start_cam = (520, 460, 2.0)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.a = S("how-1") + 0.2
        self.b = self.a + 4.6
        self.b2 = S("deploy-1") + 0.4
        self.trips = [ride(self.a, "A"), ride(self.b, "B", fail=True), ride(self.b2, "B")]

    def parcel(self, sh, x, y, name, alpha=1.0, check=None):
        r = rect(x - 40, y - 34, 80, 68, 6)
        sh.fill(r, WHITE, alpha=alpha)
        sh.marker(r, MK1, alpha=alpha)
        sh.ink(r, GRAPHITE, 4, alpha=alpha, double=False)
        sh.label(name, x, y + 4, size=40, bold=1.4, alpha=alpha)
        if check is not None:
            sh.check(x + 58, y - 30, check, PEN, 0.7, alpha)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the two changes on yesterday's app, each with its own green check
        slabs = sh.hide(S("payoff-1"))
        for name, (x, y) in HOME.items():
            sh.ink(box(x - 90, y + 40, 180, 20, over=6), GRAPHITE, 4, -2, alpha=slabs)
            sh.marker(rect(x - 90, y + 40, 180, 20), MK2, -2, alpha=slabs)
            sh.note("YESTERDAY'S APP", x, y + 90, -2, 22, "middle", slabs)
        moving = any(keys(t, trip) for trip in self.trips) or S("hook-2") <= t < S("name-2")
        for name, (x, y) in HOME.items():
            busy = [keys(t, trip) for trip, n in zip(self.trips, "ABB") if n == name and keys(t, trip)]
            home = t < S("hook-2") + 0.2 or (S("cause-1") <= t < self.a + (0 if name == "A" else 4.6))
            home = home or (name == "B" and self.b + 4.6 <= t < self.b2)
            if busy:
                self.parcel(sh, *busy[0], name)
            elif home:
                self.parcel(sh, x, y, name, check=-2 if t < S("name-2") else None)

        # the hook's merge: both changes slide straight into the app, and it breaks
        for name, (x, y) in HOME.items():
            p = keys(t, [(S("hook-2") + 0.2, x, y), (S("hook-2") + 1.4, DOOR, RIDE)])
            if p:
                self.parcel(sh, *p, name)
        sh.app(1430, 500, -2, w=240, h=220)
        sh.stamp("BROKEN", DOOR, 610, S("hook-2") + 1.5, ACCENT, 30, alpha=sh.hide(S("name-2")))
        sh.note("\"SAVE\"? NOT FOUND", DOOR, 384, S("cause-2") + 2.4, 26, "middle", sh.hide(S("name-2")))
        sh.note("RENAMES SAVE TO STORE", 345, 360, S("cause-2") + 0.3, 24, alpha=sh.hide(S("name-1")))
        sh.note("STILL USES SAVE", 345, 540, S("cause-2") + 1.4, 24, alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "CI / CD")

        # naming it: the belt and the test station
        sh.title("CONTINUOUS INTEGRATION", S("name-1") + 0.15)
        at = S("name-2")
        l, r = BELT
        sh.guide(lines((l - 30, BELT_Y, r + 60, BELT_Y)), at, 0.3)
        sh.marker(rect(l, BELT_Y, r - l, 40), MK1, at + 0.5)
        sh.ink(box(l, BELT_Y, r - l, 40, over=10), GRAPHITE, 5, at + 0.1, 0.5)
        for i in range(12):
            sh.ink(circle(l + 40 + i * 104, BELT_Y + 20, 11), GRAPHITE, 3, at + 0.3 + i * 0.03, 0.2, double=False)
        x, y, w, h = STATION
        sh.marker(poly((x + w, y + 8), (x + w + 26, y + 30), (x + w + 26, BELT_Y), (x + w, BELT_Y)), MK1, at + 0.8)
        sh.ink(lines((x, BELT_Y, x, y), (x, y, x + w, y), (x + w, y, x + w, BELT_Y), over=8), GRAPHITE, 6, at + 0.3)
        sh.label("TESTS", x + w / 2, y + 44, at + 0.6, 34, bold=1.2)
        sh.ink(circle(x + w / 2, y - 26, 16), GRAPHITE, 4, at + 0.6, 0.3, double=False)
        testing = any(trip[2][0] <= t < trip[3][0] for trip in self.trips)
        if testing:
            sh.fill(circle(x + w / 2, y - 26, 13), ACCENT)
        sh.note("ON TOP OF TODAY'S APP", x + w / 2, y - 66, S("how-1") + 1.0, 24, "middle", sh.hide(S("payoff-1")))
        for trip, ok in zip(self.trips, (True, False, True)):
            at = trip[2][0] + 0.8
            (sh.check if ok else sh.cross)(x + w / 2, y + 100, at, PEN if ok else ACCENT, 1.0, sh.hide(trip[3][0]))
        sh.note("FIX IT FIRST", 345, 548, self.b + 4.4, 24, alpha=sh.hide(self.b2))

        # pinned versions, and shipping by script
        sh.note("PINNED: SAME VERSIONS AS LIVE", x + w / 2, BELT_Y + 90, S("how-2") + 0.8, 24, "middle",
                sh.hide(S("where-1")))
        sh.stamp("SHIPPED BY SCRIPT", DOOR, 380, self.trips[2][-1][0], PEN, 22, rot=-5, alpha=sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("CAUGHT BEFORE MERGE", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("THE APP STAYED GREEN, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 28, alpha=fade)
        sh.checklist((("A TEST RUN ON EVERY CHANGE", True), ("REQUIRED BEFORE MERGE", True),
                      ("MERGE QUEUES, STAGED ROLLOUTS: LATER", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 30)


if __name__ == "__main__":
    run(__file__, CiCd)
