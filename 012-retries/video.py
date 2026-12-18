"""Skill 12 · Retries — "One order in five". Saves hit brief blips and fail; trying again up to three times saves
almost all of them, refusals are never retried, and retrying at every layer multiplies calls to 27.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CALL = Lane((400, 615), (1455, 615))
DB = (1560, 520)
GO, BACK, GAP = 0.5, 0.5, 0.7                 # an attempt's trip out, the answer's trip back, the pause before a retry


def blip(k, a):
    """About one try in five hits a blip; fixed, so every render is the same."""
    return (k * 37 + a * 11) % 10 < 2


class Retries(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.calls, t, k = [], S("hook-1") + 0.6, 0
        while t < S("layer-1"):
            tries = 1 if t < S("how-1") else 3
            attempts = []
            for a in range(tries):
                bad = blip(k, a)
                attempts.append((t + a * (GO + GAP), bad))
                if not bad:
                    break
            self.calls.append(attempts)
            t, k = t + 0.55, k + 1
        self.refusal = S("how-2") + 0.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, the database, the line between
        sh.app(140, 500, -2, w=240, h=200)
        sh.db(DB[0], DB[1], -2, "DATABASE", rx=90, h=150)
        sh.ink(lines((390, 615, 1470, 615)), GRAPHITE, 4, -2, double=False)
        sh.title_block(S("cause-1") + 0.4, self.number, "Retries")

        # calls: out to the database; a blip flashes there and the next try (in ballpoint) follows; saved ones return
        saved = lost = 0
        for attempts in self.calls:
            for a, (t0, bad) in enumerate(attempts):
                sh.travel(CALL, t0, GO, "dot", PEN if a else GRAPHITE)
                if bad and t0 + GO <= t < t0 + GO + 0.4:
                    sh.ink(poly((1440, 570), (1460, 590), (1438, 608), (1462, 628), (1440, 650), closed=False),
                           ACCENT, 5, double=False)
                if not bad:
                    sh.travel(CALL, t0 + GO, BACK, "ticket", reverse=True)
            t_end, bad = attempts[-1]
            if t >= t_end + GO + (0 if bad else BACK):
                lost, saved = lost + bad, saved + (not bad)
        fold = sh.hide(S("payoff-1"))
        sh.text([(f"SAVED {saved}", PEN), ("   ", GRAPHITE), (f"LOST {lost}", ACCENT)], 260, 400, 32, "middle",
                at=S("hook-1") + 0.8, alpha=fold, bold=0.8)
        sh.note("ONE TRY ONLY", 920, 560, S("cause-1") + 0.5, 28, "middle", sh.hide(S("name-2")))

        # naming it: up to three tries, for blips only
        sh.title("RETRIES", S("name-1") + 0.15)
        tries = sh.hide(S("layer-1"))
        for i in range(3):
            x = 800 + i * 120
            sh.fill(circle(x, 520, 30), WHITE, S("name-2") + 0.3 + i * 0.2, alpha=tries)
            sh.ink(circle(x, 520, 30), PEN if i else GRAPHITE, 5, S("name-2") + 0.3 + i * 0.2, 0.3, tries, double=False)
            sh.label(str(i + 1), x, 524, S("name-2") + 0.4 + i * 0.2, 30, col=PEN if i else GRAPHITE, alpha=tries)
        sh.note("UP TO 3 TRIES, FOR BLIPS", 920, 430, S("how-1") + 0.4, 26, "middle", tries)
        sh.ink(loop(920, 520, 210, 60, grow=0.04), ACCENT, 6, S("how-1") + 0.8, 0.5, tries, double=False)

        # a refusal comes back once, and is not retried
        sh.travel(CALL, self.refusal, GO, "dot", GRAPHITE)
        sh.travel(CALL, self.refusal + GO, 0.8, "ticket", reverse=True, mark="NO", size=1.3)
        sh.stamp("BAD INPUT: DON'T RETRY", 920, 700, self.refusal + 1.0, ACCENT, 24, rot=-4, alpha=sh.hide(S("layer-1")))

        # retries at every layer multiply
        at = S("layer-1") + 0.8
        stack = sh.hide(S("payoff-1"))
        for i, name in enumerate(("PAGE", "API", "SERVICE")):
            x = 620 + i * 230
            sh.ink(box(x, 300, 160, 70, over=6), GRAPHITE, 5, at + i * 0.6, 0.3, stack)
            sh.label(name, x + 80, 340, at + i * 0.6 + 0.2, 26, alpha=stack)
            sh.arrow(lines((x + 166, 335, x + 234, 335)), at + i * 0.6 + 0.4, col=GRAPHITE, alpha=stack)
            sh.text([("×3", ACCENT)], x + 200, 306, 30, "middle", at + i * 0.6 + 0.5, alpha=stack, bold=1.2)
        sh.text([("27 CALLS", ACCENT)], 1330, 348, 44, at=at + 2.6, alpha=stack, bold=1.4)
        sh.note("TO A DEAD DATABASE, FOR ONE ORDER", 1330, 400, at + 3.2, 22, alpha=stack)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        w1 = text_width("80%", 60)
        sh.text([("80%", ACCENT)], 120, 330, 60, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.arrow(lines((140 + w1, 312, 214 + w1, 312)), S("payoff-1") + 0.9, col=GRAPHITE, width=4, alpha=fade)
        sh.text([("99.3%", PEN)], 236 + w1, 330, 60, at=S("payoff-1") + 1.2, alpha=fade, bold=1.6)
        sh.note("ORDERS SAVED, IN OUR TEST", 124, 390, S("payoff-1") + 1.6, 26, alpha=fade)
        sh.checklist((("NETWORK CALLS, SAFE TO RUN TWICE", True), ("CHARGES, EMAILS: MAKE THEM SAFE FIRST", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Retries)
