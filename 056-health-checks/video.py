"""Skill 56 · Health Checks — "All green, all failing". The status page says healthy because the app is running,
while its payment login has expired and every order fails; a check of what the job needs shows it, and a deep check
alerts a person instead of pulling every server. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PANEL = (140, 300, 470, 380)
APP = (860, 420, 220, 190)
PAY = (1500, 420)
ORD = Lane((1080, 520), (1440, 520))
CHECKS = ("APP RUNNING", "PAYMENT LOGIN", "DISK SPACE", "VERSION 1.8")


class HealthChecks(Video):
    start_cam = (700, 540, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.deep = S("how-1") + 0.6
        self.alert = S("how-2") + 6.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the status page
        x, y, w, h = PANEL
        sh.board(x, y, w, h, -2, "STATUS PAGE")
        deep = t >= self.deep
        rows = CHECKS if deep else CHECKS[:1]
        for i, row in enumerate(rows):
            ok = row != "PAYMENT LOGIN"
            at = -2 if i == 0 else self.deep + i * 0.5
            yy = y + 100 + i * 60
            (sh.check if ok else sh.cross)(x + 50, yy, at, PEN if ok else ACCENT, 0.9)
            sh.text([(row, GRAPHITE if ok else ACCENT)], x + 90, yy + 8, 28, at=at + 0.1, bold=0.8)
        if not deep:
            sh.text([("ALL HEALTHY", PEN)], x + w / 2, y + h - 50, 40, "middle", alpha=1.0, bold=1.4)

        # your app and the payment service; every order fails at payment
        ax, ay, aw, ah = APP
        sh.app(ax, ay, -2, w=aw, h=ah)
        sh.server(PAY[0] - 60, PAY[1], -2, None, 120, 170)
        sh.label("PAYMENTS", PAY[0], PAY[1] + 200, -2, 26)
        sh.dotted(ORD.path(), at=-2)
        failed = 0
        for k in range(40):
            s = S("hook-1") + 0.6 + k * 0.6
            if s > S("name-1"):
                break
            sh.travel(ORD, s, 0.5, "ticket", size=0.8)
            sh.travel(ORD, s + 0.5, 0.4, "ticket", reverse=True, mark="NO", col=ACCENT, size=1.0)
            failed += t >= s + 0.9
        sh.text([(f"ORDERS FAILED: {failed}", ACCENT)], 1260, 380, 30, "middle", at=S("hook-2"),
                alpha=sh.hide(S("name-1")), bold=1.0)
        sh.note("LOGIN EXPIRED", 1260, 640, S("cause-1") + 2.6, 26, "middle", sh.hide(S("how-1")))
        sh.note("\"IS IT RUNNING?\" YES", x + w / 2, y + h + 50, S("cause-1") + 0.6, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Health checks")

        # naming it; a deep check that alerts a person instead of pulling servers
        sh.title("HEALTH CHECKS", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        sh.note("DON'T PULL EVERY SERVER", 1260, 740, S("how-2") + 1.4, 28, "middle", late)
        sh.stamp("ALERT A PERSON", 1260, 810, self.alert, PEN, 26, rot=-4, alpha=late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("70%", PEN), ("  VS  ", GRAPHITE), ("0%", ACCENT)], 1180, 760, 56, "middle",
                at=S("payoff-1") + 3.0, alpha=fade, bold=1.6)
        sh.note("SERVED: SIMPLE CHECK VS PULLING SERVERS ON A DEEP ONE", 1180, 810, S("payoff-1") + 3.4, 20,
                "middle", fade)
        sh.checklist((("AUTOMATIC CHECK: KEEP IT SIMPLE", True), ("DEEP CHECKS: DASHBOARD + ALERT", True)),
                     860, 700, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, HealthChecks)
