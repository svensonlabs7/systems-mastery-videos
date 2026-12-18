"""Skill 69 · OAuth — "The stolen sign-in code". The calendar service trades a one-time code for access to anyone
holding it, so an intercepted code is redeemed first; with PKCE the app's own secret must accompany the code, and an
exact return address stops look-alikes. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (220, 460, 220, 190)
CAL = (1500, 430, 170, 220)
TOKENS = (920, 300)
BACK = Lane((1490, 560), (450, 560))
ATT = (900, 760)
TO_ATT = Lane((900, 580), (900, 700))
ATT_UP = Lane((960, 740), (1490, 640))


class Oauth(Video):
    start_cam = (960, 540, 1.05)

    def setup(self):
        S = self.S
        self.code1 = S("hook-2") + 0.4
        self.grab = S("hook-2") + 1.4
        self.given = S("cause-1") + 1.6
        self.code2 = S("how-2") + 0.0
        self.refuse = S("how-2") + 1.0
        self.secret = S("how-1") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # your app, the calendar service
        x, y, w, h = APP
        sh.app(x, y, -2, w=w, h=h)
        cx, cy, cw, ch = CAL
        sh.server(cx, cy, -2, None, cw, ch)
        sh.label("CALENDAR SERVICE", cx + cw / 2, cy + ch + 34, -2, 24)
        sh.dotted(BACK.path(), at=-2)
        sh.person(*ATT, -2, "SOMEONE ELSE", ACCENT, size=0.8)

        # the code on its way back, grabbed midway
        for s in ((self.code1,) if not phase2 else (self.code2,)):
            p = prog(t, s, 1.2)
            if 0 < p < 1:
                cut = 0.55
                if p < cut or phase2:
                    sh.ticket(*BACK.at(BACK.len * p), 1.3, mark="CODE")
            if not phase2 and t >= s + 0.66:
                q = prog(t, s + 0.66, 0.5)
                if q < 1:
                    sh.ticket(900, lerp(560, 700, q), 1.3, mark="CODE")
        if not phase2:
            sh.travel(ATT_UP, self.grab + 0.4, 0.8, "ticket", mark="CODE", size=1.3)
            sh.travel(ATT_UP, self.given, 0.8, "ticket", reverse=True, mark="ACCESS", col=ACCENT, size=1.3)
            sh.stamp("ACCESS GIVEN", 1200, 820, self.given + 0.8, ACCENT, 26, alpha=sh.hide(S("name-1")))
        else:
            sh.travel(ATT_UP, self.code2 + 0.6, 0.8, "ticket", mark="CODE", size=1.3)
            sh.travel(ATT_UP, self.refuse + 0.4, 0.8, "ticket", reverse=True, mark="NO SECRET", col=ACCENT,
                      size=1.3)
            sh.stamp("REFUSED", 1200, 820, self.refuse + 1.2, PEN, 28, alpha=sh.hide(S("payoff-1")))
        sh.note("ANYONE WITH THE CODE GETS IN", 960, 400, S("cause-1") + 0.6, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "OAuth")

        # naming it; PKCE: the app's own secret goes with the code
        sh.title("OAUTH", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if phase2:
            sh.fill(rect(x + 30, y - 170, 160, 60, 8), PEN, self.secret, alpha=late * 0.85)
            sh.label("SECRET", x + 110, y - 132, self.secret + 0.1, 24, col=WHITE, alpha=late, bold=1.0)
            sh.note("ONLY YOUR APP HAS THIS", x + 210, y - 132, self.secret + 0.3, 22, alpha=late)
        sh.note("EXACT RETURN ADDRESS ONLY", 960, 400, S("how-2") + 3.4, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("TOKEN GIVEN", ACCENT), ("  VS  ", GRAPHITE), ("REFUSED", PEN)], 960, 330, 48, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("STOLEN CODE, WITHOUT VS WITH PKCE, IN OUR TEST", 960, 380, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("CONNECTING TO ACCOUNTS ELSEWHERE", True), ("LEAST ACCESS; NO TOKENS IN LINKS OR LOGS", True)),
                     560, 300, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Oauth)
