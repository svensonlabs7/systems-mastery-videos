"""Skill 77 · CSRF — "The hidden form on the forum". A forum page submits a hidden "transfer $100" form to your app
and the browser attaches the user's login cookie; a secret token in your own forms rejects the forged one, and
same-site cookies stay home. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

BROWSER = (160, 300, 700, 520)
APP = (1420, 440, 240, 200)
SEND = Lane((880, 560), (1410, 540))
BAL = (1540, 760)


def cookie(sh, x, y, s=1.0, col=MK2, alpha=1.0):
    sh.fill(circle(x, y, 22 * s), col, alpha=alpha)
    sh.ink(circle(x, y, 22 * s), GRAPHITE, 3, alpha=alpha, double=False)
    for dx, dy in ((-7, -5), (6, 3), (-2, 9)):
        sh.fill(circle(x + dx * s, y + dy * s, 3 * s), GRAPHITE, alpha=alpha)


class Csrf(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.f1 = S("hook-2") + 1.4
        self.f2 = S("how-1") + 2.2

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        safe = t >= S("how-1")

        # the browser on the forum page, logged in to your app
        x, y, w, h = BROWSER
        sh.fill(rect(x, y, w, h, 14), WHITE, -2)
        sh.ink(rect(x, y, w, h, 14), GRAPHITE, 5, -2)
        sh.ink(lines((x, y + 60, x + w, y + 60)), GRAPHITE, 3, -2, double=False)
        sh.text([("funny-forum.site", ACCENT)], x + 30, y + 42, 28, at=-2, bold=0.8)
        cookie(sh, x + w - 50, y + 30, 0.9)
        sh.note("LOGIN COOKIE FOR YOUR APP", x + w - 90, y - 18, -2, 20, "end")
        sh.text("LOL, LOOK AT THIS CAT", x + 40, y + 130, 30, at=S("hook-1") + 0.8, bold=0.8)
        fx, fy = x + 40, y + 220
        sh.dotted(rect(fx, fy, w - 80, 200, 10), ACCENT, 3, S("hook-2") + 0.3, 0.4, sh.hide(S("where-1")))
        sh.note("HIDDEN FORM: TRANSFER $100", fx + 20, fy + 40, S("hook-2") + 0.5, 24, alpha=sh.hide(S("where-1")))

        # your app, and the balance
        ax, ay, aw, ah = APP
        sh.app(ax, ay, -2, w=aw, h=ah)
        bal = 500 - (100 if (not safe and t >= self.f1 + 1.0) else 0)
        if safe:
            bal = 500
        sh.text([(f"BALANCE: ${bal}", ACCENT if bal < 500 else GRAPHITE)], *BAL, 30, "middle", alpha=1.0, bold=1.0)

        # the forged request, with the cookie riding along
        sh.dotted(SEND.path(), at=-2)
        s = self.f2 if safe else self.f1
        p = prog(t, s, 1.0)
        if 0 < p < 1:
            px, py = SEND.at(SEND.len * p)
            sh.ticket(px, py, 1.4, mark="$100")
            if not safe or t < S("how-2"):
                cookie(sh, px + 30, py - 34, 0.6)
        if not safe:
            sh.stamp("TRANSFER DONE", ax + aw / 2, ay - 120, s + 1.0, ACCENT, 26, alpha=sh.hide(S("name-1")))
        else:
            sh.stamp("REJECTED: NO TOKEN", ax + aw / 2, ay - 120, s + 1.0, PEN, 24, alpha=sh.hide(S("payoff-1")))
        sh.note("THE BROWSER SENDS THE COOKIE ANYWAY", 1140, 470, S("cause-1") + 0.6, 22, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "CSRF")

        # naming it; the token, same-site cookies
        sh.title("CROSS-SITE REQUEST FORGERY", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if safe:
            sh.ticket(ax + aw + 110, ay + 80, 1.4, late, "TOKEN 9F2", w=130)
            sh.note("YOUR FORMS ONLY", ax + aw + 110, ay + 150, S("how-1") + 1.2, 20, "middle", late)
            sh.note("COOKIE: SAME-SITE ONLY", x + w - 30, y + h - 40, S("how-2") + 1.2, 22, "end", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO MARK: SENT", ACCENT), ("  VS  ", GRAPHITE), ("SAME-SITE: NOT SENT", PEN)], x + w / 2, y + h + 70,
                36, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("THE COOKIE ON A FORGED FORM, IN OUR TEST", x + w / 2, y + h + 110, S("payoff-1") + 1.0, 20,
                "middle", fade)
        sh.checklist((("COOKIE LOGINS + CHANGES", True), ("TOKEN IN A HEADER: ALREADY SAFE", True)),
                     200, 560, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Csrf)
