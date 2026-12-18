"""Skill 80 · SSRF — "The profile picture from inside". A picture-from-URL feature is pointed at an internal cloud
address and the server fetches its own secret keys; allow only known sites, refuse internal addresses, don't follow
redirects, and block inside paths at the network too. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

USER = (180, 520)
SERVER = (720, 440)
NET = (600, 300, 1240, 560)
META = (1560, 380)
IMG = (1560, 700)
FORM_Y = 360
TO_META = Lane((870, 500), (1490, 440))
TO_IMG = Lane((870, 560), (1490, 740))


def key(sh, x, y, col, alpha=1.0):
    sh.ink(circle(x - 22, y, 14), col, 5, alpha=alpha, double=False)
    sh.ink(lines((x - 8, y, x + 30, y), (x + 20, y, x + 20, y + 10), (x + 30, y, x + 30, y + 12)), col, 5,
           alpha=alpha, double=False)


class Ssrf(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.ask = S("hook-2") + 0.8
        self.refuse = S("how-1") + 4.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        safe = t >= S("how-1")

        # your network: the server, an internal secrets service; a real image site outside
        x, y, w, h = NET
        sh.dotted(rect(x, y, w, h, 20), MK3, 3, -2)
        sh.note("INSIDE YOUR CLOUD", x + 20, y - 16, -2, 22)
        sh.server(SERVER[0], SERVER[1], -2, None, 140, 170)
        sh.label("YOUR SERVER", SERVER[0] + 70, SERVER[1] + 200, -2, 24)
        sh.db(META[0], META[1] - 60, -2, None, rx=80, h=110)
        sh.label("INTERNAL: SECRET KEYS", META[0], META[1] + 90, -2, 22)
        sh.fill(rect(IMG[0] - 70, IMG[1] - 50, 140, 100, 8), MK1, -2)
        sh.ink(rect(IMG[0] - 70, IMG[1] - 50, 140, 100, 8), GRAPHITE, 3, -2, double=False)
        sh.label("cats.com", IMG[0], IMG[1] + 80, -2, 22)
        sh.person(*USER, -2, "SOMEONE", ACCENT, size=0.9)

        # the profile-picture form
        url = "http://169.254.169.254/keys"
        sh.text([("PICTURE URL:", GRAPHITE)], 60, FORM_Y, 26, at=S("hook-1") + 0.6, bold=0.6)
        sh.text([(url, ACCENT)], 60, FORM_Y + 38, 24, at=self.ask - 0.6, bold=0.6, alpha=sh.hide(S("where-1")))
        sh.dotted(lines((260, 520, SERVER[0] - 10, 520)), at=-2)
        sh.travel(Lane((260, 520), (SERVER[0] - 10, 520)), self.ask, 0.5, "ticket", mark="URL", size=1.1)
        if not safe:
            sh.dotted(TO_META.path(), ACCENT, 3, self.ask + 0.4, 0.4)
            sh.travel(TO_META, self.ask + 0.6, 0.7, "dot", ACCENT, size=0.8)
            p = prog(t, self.ask + 1.4, 1.4)
            if 0 < p < 1:
                px, py = lerp(META[0], USER[0] + 60, p), lerp(META[1], USER[1] - 40, p)
                key(sh, px, py, ACCENT)
            if t >= self.ask + 2.8:
                key(sh, USER[0] + 90, USER[1] - 50, ACCENT, sh.hide(S("how-1")))
            sh.stamp("YOUR KEYS, SHOWN", USER[0] + 40, USER[1] + 190, self.ask + 3.0, ACCENT, 24,
                     alpha=sh.hide(S("name-1")))
        sh.note("IT GOES WHEREVER IT'S TOLD", SERVER[0] + 70, SERVER[1] - 40, S("cause-1") + 2.6, 24, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "SSRF")

        # naming it; allow-list, refuse internal, block at the network
        sh.title("SERVER-SIDE REQUEST FORGERY", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if safe:
            sh.dotted(TO_IMG.path(), PEN, 3, S("how-1") + 0.8, 0.4, late)
            sh.note("ALLOWED: cats.com", 1180, 700, S("how-1") + 1.0, 22, alpha=late)
            sh.cross(1180, 470, self.refuse, ACCENT, 1.0, late)
            sh.note("INTERNAL ADDRESS: REFUSED", 1180, 410, self.refuse + 0.2, 22, "middle", late)
            sh.ink(lines((1420, 330, 1420, 520)), PEN, 8, S("how-2") + 3.0, 0.3, late, double=False)
            sh.note("NETWORK BLOCK", 1420, 560, S("how-2") + 3.2, 22, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5 OF 6 BLOCKED", PEN), ("  ·  ", GRAPHITE), ("1 STILL CONNECTED", ACCENT)], 1100, 810, 34,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("IMAGES, WEBHOOKS, LINK PREVIEWS", True), ("AI AGENTS THAT BROWSE", True)),
                     960, 400, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Ssrf)
