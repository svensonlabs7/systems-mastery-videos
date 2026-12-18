"""Skill 58 · Monitoring — "Found out from a customer". The app is down for hours while a dashboard nobody watches
sits idle and an outside check is answered by the login page in front; a probe that reaches the real app, inside
signals, and an alert that pages a person (tested by breaking it once). See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

GATE = (720, 420, 90, 200)
APP = (1100, 420, 220, 200)
PROBE = (200, 520)
SHORT = Lane((280, 520), (710, 520))
LONG = Lane((280, 560), (1090, 560))
PHONE_X, PHONE_Y = 1540, 110


class Monitoring(Video):
    start_cam = (900, 520, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.down = S("hook-1") + 1.0
        self.email = S("hook-2") + 2.2
        self.page = S("how-2") + 5.0
        self.test = S("test-1") + 1.4
        self.up = S("name-1")

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        down = self.down <= t < self.up

        # the login gate in front, your app behind it
        x, y, w, h = GATE
        sh.fill(rect(x, y, w, h, 8), MK1, -2)
        sh.ink(rect(x, y, w, h, 8), GRAPHITE, 5, -2)
        sh.label("LOGIN", x + w / 2, y - 24, -2, 24)
        ax, ay, aw, ah = APP
        sh.app(ax, ay, -2, w=aw, h=ah)
        if down:
            sh.cross(ax + aw / 2, ay + ah / 2 + 20, self.down, ACCENT, 1.6)
            sh.note("DOWN", ax + aw / 2, ay - 110, None, 30, "middle")

        # the clock: four hours pass
        if S("hook-1") <= t < S("name-1"):
            hrs = 9 + 4 * clamp((t - self.down) / (self.email - self.down))
            sh.text(f"SATURDAY {int(hrs):02d}:{int(hrs * 60) % 60:02d}", 960, 300, 34, "middle", alpha=1.0, bold=1.0)
        sh.stamp("A CUSTOMER EMAILED", 960, 820, self.email, ACCENT, 26, alpha=sh.hide(S("name-1")))

        # the outside check that only reaches the gate
        sh.person(*PROBE, -2, "OUTSIDE CHECK", GRAPHITE, size=0.8)
        early = sh.hide(S("how-1") + 1.0)
        sh.dotted(SHORT.path(), at=-2, alpha=early)
        for k in range(10):
            s = S("hook-1") + 0.4 + k * 1.4
            if s > S("how-1"):
                break
            sh.travel(SHORT, s, 0.5, "dot", PEN, size=0.7)
            sh.travel(SHORT, s + 0.5, 0.5, "ticket", reverse=True, mark="LOGIN", size=1.0)
        sh.check(PROBE[0] + 70, PROBE[1] - 60, S("hook-1") + 1.4, PEN, 0.9, early)
        sh.note("GREEN, BUT ONLY THE DOOR ANSWERED", 500, 420, S("cause-1") + 4.2, 22, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Monitoring")

        # naming it; a check that reaches the app, inside signals, a page to a person
        sh.title("MONITORING", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        sh.dotted(LONG.path(), PEN, 4, S("how-1") + 1.0, 0.6, late)
        for k in range(6):
            s = S("how-1") + 1.6 + k * 1.4
            sh.travel(LONG, s, 0.8, "dot", PEN, size=0.7)
        sh.note("REACHES THE REAL APP", 700, 620, S("how-1") + 1.8, 24, "middle", sh.hide(S("how-2")))
        sh.note("INSIDE: QUEUE, ERRORS, LAST HEARTBEAT", ax + aw / 2, ay + ah + 60, S("how-2") + 0.6, 22, "middle",
                late)

        def screen(sh, px, py):
            pg = t >= self.page and t < S("where-1")
            card = rect(px + 12, py + 178, 216, 98, 16)
            if pg:
                sh.fill(card, WHITE)
                sh.ink(card, GRAPHITE, 3, double=False)
                sh.fill(circle(px + 34, py + 204, 8), ACCENT)
                sh.text("ALERT", px + 50, py + 205, 17)
                sh.text("TEST: APP DOWN" if t >= self.test else "APP: ERRORS UP", px + 26, py + 242, 19, bold=0.6)
        if t >= S("how-2"):
            sh.phone("10:02", "", "", x=PHONE_X, y=PHONE_Y, screen=screen,
                     buzz=3 * (1 if int(t * 20) % 2 else -1) if self.page <= t < self.page + 0.8 else 0)
        sh.stamp("BROKE IT ON PURPOSE: FIRED", PHONE_X + 120, PHONE_Y + 500, self.test + 0.4, PEN, 20, rot=-4,
                 alpha=sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("REAL PAGE = MADE-UP PAGE", ACCENT)], 120, 840, 40, at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("SAME ANSWER, BYTE FOR BYTE, IN OUR TEST", 124, 884, S("payoff-1") + 1.0, 20, alpha=fade)
        sh.checklist((("SOMEONE RELIES ON IT", True), ("ONE OUTSIDE CHECK + ONE ALERT", True)),
                     100, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Monitoring)
