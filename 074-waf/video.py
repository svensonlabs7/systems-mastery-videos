"""Skill 74 · WAF — "Blocked the customer, missed the attack". A pattern-matching firewall scores requests: a real
customer's message mentioning a script tag scores high and is blocked, a reworded attack scores zero and passes;
use it as a layer in front of an app that handles input safely. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

WALL = (900, 330, 60, 420)
APP = (1420, 440, 240, 200)
REQS = (("HOW DO I ADD A <script> TAG?", 7, False), ("'/**/OR/**/1=1--", 0, True))
IN = [Lane((150, 420), (890, 420)), Lane((150, 640), (890, 640))]
THROUGH = [Lane((970, 420), (1410, 520)), Lane((970, 640), (1410, 560))]


class Waf(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.r = [S("hook-2") + 0.3, S("hook-2") + 2.4]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the firewall wall and the app behind it
        x, y, w, h = WALL
        for i in range(7):
            sh.fill(rect(x, y + i * 60, w, 56, 4), MK1 if i % 2 else MK2, -2)
        sh.ink(rect(x, y, w, h, 4), GRAPHITE, 5, -2)
        sh.label("WAF", x + w / 2, y - 26, -2, 30, bold=1.2)
        ax, ay, aw, ah = APP
        sh.app(ax, ay, -2, w=aw, h=ah)
        for lane in IN + THROUGH:
            sh.dotted(lane.path(), at=-2)

        # two requests: a customer and a disguised attack
        early = sh.hide(S("how-1"))
        for k, ((text, score, attack), s) in enumerate(zip(REQS, self.r)):
            yy = IN[k].pts[0][1]
            sh.text([(text, ACCENT if attack else PEN)], 150, yy - 40, 26, at=s - 0.2, alpha=early, bold=0.8)
            sh.travel(IN[k], s, 0.8, "ticket", col=WHITE, size=1.3)
            sh.text([(f"SCORE: {score}", ACCENT if score >= 5 else GRAPHITE)], x - 30, yy + 48, 26, "end",
                    at=s + 0.8, alpha=early, bold=0.8)
            if attack:
                sh.travel(THROUGH[k], s + 1.0, 0.8, "ticket", col=ACCENT, size=1.3)
                sh.stamp("ATTACK GOT IN", ax + aw / 2, ay + ah + 60, s + 1.8, ACCENT, 24, alpha=early)
            else:
                sh.cross(x - 40, yy, s + 0.8, ACCENT, 0.9, early)
                sh.stamp("CUSTOMER BLOCKED", 470, yy + 90, s + 1.0, ACCENT, 22, alpha=early)
        sh.note("PATTERNS, NOT MEANING", x + w / 2, y + h + 50, S("cause-1") + 0.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "WAF")

        # naming it; a layer in front of a safe app; watch mode first
        sh.title("WEB APPLICATION FIREWALL", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        if t >= S("how-1"):
            sh.ink(rect(ax - 20, ay - 110, aw + 40, ah + 140, 14), PEN, 5, S("how-1") + 1.4, 0.5, late,
                   double=False)
            sh.note("THE APP HANDLES INPUT SAFELY", ax + aw / 2, ay + ah + 70, S("how-1") + 1.6, 24, "middle", late)
            sh.note("1  WATCH ONLY  ·  2  TUNE  ·  3  BLOCK", 520, 820, S("how-2") + 0.6, 26, "middle", late)
            sh.note("NO WAY AROUND IT", x + w / 2, y + h + 50, S("how-2") + 4.4, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5 OF 7 REAL BLOCKED", ACCENT), ("  ·  ", GRAPHITE), ("3 OF 6 ATTACKS MISSED", ACCENT)], 960,
                860, 40, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("SIMPLE PATTERN RULES, IN OUR TEST", 960, 900, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("PUBLIC SITES WITH BOTS AND SCANNERS", True), ("FIX THE APP FIRST", True)),
                     150, 740, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Waf)
