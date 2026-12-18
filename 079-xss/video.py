"""Skill 79 · XSS — "The review with hidden code". A review is inserted into the page as code, so its hidden script
runs in every visitor's logged-in browser; inserted as text, the tag is only characters on screen, and a content
security policy blocks any stray script. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PAGE = (300, 300, 760, 560)
REVIEW = ("GREAT PRODUCT! ", '<img src=x onerror="steal()">')
VISITORS = [(1660, 360 + i * 170) for i in range(3)]


class Xss(Video):
    start_cam = (900, 560, 1.05)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.ran = S("hook-2") + 1.4
        self.text_mode = S("how-1") + 2.4
        self.csp = S("how-2") + 4.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        safe = t >= self.text_mode

        # the product page with a review
        x, y, w, h = PAGE
        sh.fill(rect(x, y, w, h, 14), WHITE, -2)
        sh.ink(rect(x, y, w, h, 14), GRAPHITE, 5, -2)
        sh.ink(lines((x, y + 60, x + w, y + 60)), GRAPHITE, 3, -2, double=False)
        sh.text("yourshop.com / product", x + 30, y + 42, 24, at=-2, bold=0.6)
        sh.marker(rect(x + 40, y + 100, 220, 180, 8), MK1, -2)
        sh.ink(rect(x + 40, y + 100, 220, 180, 8), GRAPHITE, 3, -2, double=False)
        sh.text("SUNNY MUG", x + 300, y + 150, 34, at=-2, bold=1.0)
        sh.text("$18", x + 300, y + 200, 30, at=-2, bold=0.8)
        sh.note("REVIEWS", x + 40, y + 340, -2, 26)
        ry = y + 400
        if not safe:
            sh.text([(REVIEW[0], GRAPHITE)], x + 40, ry, 30, at=S("hook-1") + 1.0, bold=0.8)
            sh.dotted(rect(x + 360, ry - 32, 200, 44, 6), ACCENT, 3, S("hook-1") + 3.0, 0.3)
            sh.note("(INVISIBLE CODE)", x + 460, ry + 50, S("hook-1") + 3.2, 22, "middle")
        else:
            sh.text([(REVIEW[0], GRAPHITE)], x + 40, ry, 30, alpha=1.0, bold=0.8)
            sh.text([(REVIEW[1], PEN)], x + 40, ry + 56, 26, at=self.text_mode, bold=0.6)
            sh.note("JUST CHARACTERS ON THE SCREEN", x + w / 2, ry + 110, self.text_mode + 0.6, 24, "middle",
                    sh.hide(S("payoff-1")))

        # visitors whose browsers run it
        for i, (vx, vy) in enumerate(VISITORS):
            hit = (not safe) and t >= self.ran + i * 0.4
            sh.person(vx, vy, -2, None, ACCENT if hit else PEN, size=0.8)
            if hit:
                sh.note("RAN steal()", vx + 70, vy + 10, self.ran + i * 0.4, 24, alpha=sh.hide(S("how-1")))
        sh.note("AS PAGE CODE, NOT TEXT", x + w / 2, y + h + 50, S("cause-1") + 0.6, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "XSS")

        # naming it; CSP
        sh.title("CROSS-SITE SCRIPTING", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        sh.note("LINKS: https ONLY", x + w + 60, y + 80, S("how-2") + 0.8, 24, alpha=late)
        if t >= self.csp:
            sh.ink(rect(x - 20, y - 20, w + 40, h + 40, 18), PEN, 5, self.csp, 0.5, late, double=False)
            sh.note("CONTENT SECURITY POLICY", x + w / 2, y + h + 50, self.csp + 0.3, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("AS CODE: RAN", ACCENT), ("  VS  ", GRAPHITE), ("AS TEXT: NOTHING", PEN)], 1450, 880, 34,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("THE SAME HOSTILE TEXT, IN OUR TEST", 1450, 918, S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("NAMES, REVIEWS, COMMENTS, TITLES", True), ("KEEP AUTO-ESCAPING ON", True)),
                     1120, 430, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Xss)
