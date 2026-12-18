"""Skill 71 · TLS — "Checking switched off". Certificate checking is turned off to silence an error, and on café wifi a
fake server is accepted and handed a password; with checking on, an expired, wrong-name or self-signed certificate is
refused, and the server allows only modern versions and always-https. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (180, 480, 220, 190)
REAL = (1560, 330)
FAKE = (960, 660)
TO_FAKE = Lane((420, 570), (900, 690))
TO_REAL = Lane((420, 540), (1490, 420))
BAD = ("EXPIRED", "WRONG NAME", "SELF-SIGNED")


def lock(sh, x, y, s, col, closed=True, alpha=1.0):
    sh.ink(arc(x, y - 14 * s, 14 * s, 180, 180 if closed else 140), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 20 * s, y - 14 * s, 40 * s, 32 * s, 5), col, alpha=alpha)


class Tls(Video):
    start_cam = (960, 540, 1.05)

    def setup(self):
        S = self.S
        self.off = S("hook-1") + 2.6
        self.send = S("hook-2") + 2.8
        self.refuse = S("how-1") + 0.8

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # your app, the real server, the café wifi and a fake server
        x, y, w, h = APP
        sh.app(x, y, -2, w=w, h=h)
        sh.server(REAL[0] - 70, REAL[1], -2, None, 140, 170)
        sh.label("YOUR SERVER", REAL[0], REAL[1] + 200, -2, 24)
        lock(sh, REAL[0], REAL[1] - 30, 1.0, PEN)
        sh.dotted(TO_REAL.path(), at=-2)
        cafe = sh.show(S("hook-2")) * sh.hide(S("where-1"))
        sh.server(FAKE[0] - 60, FAKE[1], S("hook-2") + 0.6, None, 120, 150, alpha=cafe, col=ACCENT)
        sh.label("FAKE SERVER", FAKE[0], FAKE[1] + 180, S("hook-2") + 0.8, 24, col=ACCENT, alpha=cafe)
        sh.note("CAFÉ WIFI".replace("É", "E"), 700, 860, S("hook-2") + 0.4, 26, "middle", cafe)
        sh.dotted(TO_FAKE.path(), ACCENT, 4, S("hook-2") + 1.0, 0.4, cafe)

        # the switch: certificate checking
        on = phase2 or t < self.off
        sx, sy = x + w / 2, y - 140
        sh.fill(rect(sx - 70, sy - 26, 140, 52, 26), PEN if on else WHITE, alpha=0.85 if on else 1)
        sh.ink(rect(sx - 70, sy - 26, 140, 52, 26), GRAPHITE, 4, double=False)
        kx = sx + 40 if on else sx - 40
        sh.fill(circle(kx, sy, 20), WHITE)
        sh.ink(circle(kx, sy, 20), GRAPHITE, 3, double=False)
        sh.label("CHECK CERTIFICATES: " + ("ON" if on else "OFF"), sx, sy - 50, -2, 22,
                 col=PEN if on else ACCENT)

        # the password goes to the fake server, unchecked
        if not phase2:
            sh.travel(TO_FAKE, self.send, 0.8, "ticket", mark="PASSWORD", col=MK1, size=1.2)
            sh.stamp("ACCEPTED A FAKE", FAKE[0] + 160, FAKE[1] - 40, self.send + 0.8, ACCENT, 24,
                     alpha=sh.hide(S("name-1")))
        sh.note("CAN'T TELL REAL FROM FAKE", 960, 360, S("cause-1") + 0.4, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "TLS")

        # naming it; checking on refuses the fake; the server side
        sh.title("TLS", S("name-1") + 0.15)
        if phase2:
            sh.travel(TO_FAKE, self.refuse - 0.6, 0.6, "dot", PEN, size=0.8)
            sh.cross(FAKE[0], FAKE[1] - 40, self.refuse, ACCENT, 1.0, sh.hide(S("where-1")))
            for i, b in enumerate(BAD):
                sh.note(f"{b}: REFUSED", 1180, 640 + i * 40, S("how-1") + 2.4 + i * 0.8, 24,
                        alpha=sh.hide(S("how-2")))
            rows = ("ONLY TLS 1.2 AND 1.3", "ALWAYS HTTPS (HSTS)")
            for i, r in enumerate(rows):
                sh.note(r, REAL[0], REAL[1] + 250 + i * 40, S("how-2") + 1.6 + i * 2.0, 24, "middle",
                        sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("ON: 3 REFUSED", PEN), ("  ·  ", GRAPHITE), ("OFF: 3 CONNECTED", ACCENT)], 960, 330, 40, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("BROKEN TEST CERTIFICATES, IN OUR TEST", 960, 375, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("EVERY CONNECTION OVER A NETWORK", True), ("AUTO-RENEW + ALERT IF IT FAILS", True)),
                     560, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Tls)
