"""Skill 76 · CORS — "Any site can read it". A setting that echoes back the asking site and allows logins lets a
stranger's page read a logged-in user's data through their browser; with no CORS the browser blocks the read, and a
needed exception names one exact site. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

BROWSER = (160, 300, 760, 520)
TAB = (200, 400, 680, 380)
APP = (1420, 440, 240, 200)
ASK = Lane((900, 560), (1410, 540))
SETTING = (1300, 760, 480, 120)


class Cors(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.ask1 = S("hook-2") + 0.4
        self.ask2 = S("how-1") + 0.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        safe = t >= S("how-1")

        # the user's browser, open on a stranger's page, still logged in to your app
        x, y, w, h = BROWSER
        sh.fill(rect(x, y, w, h, 14), WHITE, -2)
        sh.ink(rect(x, y, w, h, 14), GRAPHITE, 5, -2)
        sh.ink(lines((x, y + 60, x + w, y + 60)), GRAPHITE, 3, -2, double=False)
        sh.text([("stranger.site", ACCENT)], x + 30, y + 42, 28, at=-2, bold=0.8)
        sh.note("THE USER'S BROWSER", x + w / 2, y - 24, -2, 24, "middle")
        sh.note("LOGGED IN TO YOUR APP", x + w - 20, y + 42, -2, 20, "end")
        tx, ty, tw, th = TAB
        sh.dotted(rect(tx, ty, tw, th, 10), MK3, 3, -2)
        sh.note("A HIDDEN SCRIPT ON THE PAGE", tx + tw / 2, ty + 40, -2, 22, "middle")

        # your app, and its CORS setting
        ax, ay, aw, ah = APP
        sh.app(ax, ay, -2, w=aw, h=ah)
        sx, sy, sw, shh = SETTING
        sh.fill(rect(sx, sy, sw, shh, 10), WHITE, -2)
        sh.ink(rect(sx, sy, sw, shh, 10), GRAPHITE, 4, -2, double=False)
        sh.note("CORS SETTING:", sx + 20, sy + 40, -2, 22)
        txt = ("NONE (BLOCKED)" if t < S("hook-1") + 3.4 else "ALLOW WHOEVER ASKS + LOGINS") if not safe else \
            ("NONE (BLOCKED)" if t < S("how-2") + 1.6 else "ALLOW: partner.com ONLY")
        sh.text([(txt, ACCENT if "WHOEVER" in txt else PEN)], sx + 20, sy + 86, 26, alpha=1.0, bold=0.9)

        # the stranger's script asks your app for the user's data
        s = self.ask2 if safe else self.ask1
        sh.travel(ASK, s, 0.8, "ticket", mark="+ LOGIN", size=1.2)
        sh.travel(ASK, s + 0.9, 0.8, "ticket", reverse=True, mark="DATA", col=MK1, size=1.2)
        if not safe and t >= s + 1.7:
            for i, line in enumerate(("ANA · ana@mail.com", "ORDERS: 14", "ADDRESS: 12 ELM ST")):
                sh.text([(line, ACCENT)], tx + 40, ty + 120 + i * 50, 28, at=s + 1.7 + i * 0.3, bold=0.8,
                        alpha=sh.hide(S("how-1")))
            sh.stamp("READ BY A STRANGER", tx + tw / 2, ty + th - 40, s + 2.6, ACCENT, 24, alpha=sh.hide(S("how-1")))
        if safe and t >= s + 1.7:
            sh.ink(lines((ASK.pts[0][0] - 10, 520, ASK.pts[0][0] - 10, 600)), PEN, 8, s + 1.6, 0.3,
                   sh.hide(S("payoff-1")), double=False)
            sh.stamp("BROWSER: BLOCKED", tx + tw / 2, ty + th / 2, s + 1.8, PEN, 26, alpha=sh.hide(S("payoff-1")))
            sh.note("THE REQUEST STILL ARRIVED; ONLY THE ANSWER IS HIDDEN", 960, 900, s + 2.6, 22, "middle",
                    sh.hide(S("payoff-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "CORS")

        # naming it
        sh.title("CORS", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO CORS: BLOCKED", PEN), ("  VS  ", GRAPHITE), ("COPIED BACK: READ", ACCENT)], 540, 560, 34,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("A STRANGER'S PAGE, IN OUR TEST", 540, 600, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("ONLY IF ANOTHER SITE MUST READ IT", True), ("EXACT NAMES; NEVER * WITH LOGINS", True)),
                     220, 500, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Cors)
