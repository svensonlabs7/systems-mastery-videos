"""Skill 51 · Feature Flags — "One switch, eight servers" (Knight Capital, 2012). The switch reuses an old flag's name;
the one server that missed the deploy wakes its dead code and floods orders. A fresh name, both paths tested, and
deleting the flag and its old code once it is fully on. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SX = [560 + i * 150 for i in range(8)]
SY, SW, SH = 400, 110, 150
SWITCH = (240, 470)
MARKET = (960, 820)


def toggle(sh, x, y, on, label, at, col=PEN, alpha=1.0):
    r = rect(x - 60, y - 26, 120, 52, 26)
    sh.fill(r, col if on else WHITE, at, alpha=alpha * (0.85 if on else 1))
    sh.ink(r, GRAPHITE, 4, at, 0.3, alpha, double=False)
    kx = x + 34 if on else x - 34
    sh.fill(circle(kx, y, 20), WHITE, at, alpha=alpha)
    sh.ink(circle(kx, y, 20), GRAPHITE, 3, at, 0.3, alpha, double=False)
    sh.label(label, x, y + 60, at, 24, alpha=alpha, bold=0.9)


class FeatureFlags(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.flip = S("hook-1") + 2.2
        self.fresh = S("how-1") + 1.6
        self.cleanup = S("how-2") + 2.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # eight servers; the eighth missed the update
        for i, x in enumerate(SX):
            old = i == 7 and not phase2
            sh.server(x, SY, -2, None, SW, SH, lights=(ACCENT if old and t >= self.flip else GRAPHITE,) * 3)
            sh.label("OLD CODE" if old else "NEW CODE", x + SW / 2, SY + SH + 30, -2, 20,
                     col=ACCENT if old else GRAPHITE)
        sh.dotted(lines((SWITCH[0] + 70, SWITCH[1], SX[0] - 20, SWITCH[1])), at=-2)

        # the switch, reused; then a fresh one
        early = sh.hide(S("how-1"))
        toggle(sh, *SWITCH, t >= self.flip, "\"POWER_PEG\"", -2, ACCENT, early)
        toggle(sh, *SWITCH, t >= self.fresh, "\"NEW_ROUTER\"", S("how-1") + 0.4, PEN, sh.show(S("how-1") + 0.4))

        # orders out to the market: steady from seven, a flood from the eighth
        mx, my = MARKET
        sh.label("THE MARKET", mx, my + 50, -2, 26)
        sh.ink(lines((560, my, 1760, my)), GRAPHITE, 4, -2, double=False)
        on = t >= (self.flip if not phase2 else self.fresh)
        if on and t < S("where-1"):
            for i, x in enumerate(SX):
                flood = i == 7 and not phase2
                period = 0.06 if flood else 0.8
                lane = Lane((x + SW / 2, SY + SH + 50), (x + SW / 2 + (60 if flood else 0), my - 10))
                for k in range(int(0.5 / period) + 1):
                    s = t - ((t + i * 0.13) % period) - k * period
                    sh.travel(lane, s, 0.5, "dot", ACCENT if flood else PEN, size=0.6)
        sent = 0
        if t >= self.flip and not phase2:
            sent = int(212 + (t - self.flip) / (S("name-1") - self.flip) * (26186 - 212))
        elif phase2 and t >= self.fresh:
            sent = 212
        if sent:
            sh.text([(f"ORDERS SENT: {min(sent, 26186):,}", ACCENT if sent > 212 else PEN)], 960, 300, 34,
                    "middle", alpha=sh.hide(S("where-1")), bold=1.0)
        sh.stamp("$460M LOST", SX[7] + SW / 2, SY - 70, S("hook-2") + 0.4, ACCENT, 28, alpha=sh.hide(S("name-1")))
        sh.note("THE NAME OF AN OLD SWITCH", SWITCH[0], SWITCH[1] - 70, S("cause-1") + 0.4, 22, "middle",
                sh.hide(S("name-1")))
        sh.note("MISSED THE UPDATE", SX[7] + SW / 2, SY + SH + 62, S("cause-1") + 4.4, 24, "middle",
                sh.hide(S("name-1")) * sh.show(S("cause-1") + 4.4) if t >= S("hook-2") + 4 else 0)
        sh.title_block(S("cause-1") + 0.4, self.number, "Feature flags")

        # naming it; a fresh name; then, once fully on, delete the flag and the old code behind it
        sh.title("FEATURE FLAGS", S("name-1") + 0.15)
        sh.note("ON AND OFF: BOTH TESTED", SWITCH[0], SWITCH[1] - 70, S("how-1") + 3.0, 22, "middle",
                sh.hide(self.cleanup))
        if t >= self.cleanup:
            p = prog(t, self.cleanup, 0.6)
            sh.ink(lines((SWITCH[0] - 80, SWITCH[1] - 40, SWITCH[0] + 80, SWITCH[1] + 40),
                         (SWITCH[0] - 80, SWITCH[1] + 40, SWITCH[0] + 80, SWITCH[1] - 40)), ACCENT, 6, self.cleanup,
                   0.4, sh.hide(S("payoff-1")), double=False)
            sh.note("DONE: FLAG AND OLD CODE DELETED", SWITCH[0], SWITCH[1] - 70, self.cleanup + 0.4, 22, "middle",
                    sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("26,186", ACCENT), ("  VS  ", GRAPHITE), ("212", PEN)], 100, 690, 48, "start",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("ORDERS SENT: REUSED VS FRESH FLAG, IN OUR MODEL", 104, 734, S("payoff-1") + 1.0, 20, "start", fade)
        sh.checklist((("SHIP UNFINISHED WORK SAFELY", True), ("SWITCH OFF A RISKY FEATURE FAST", True),
                      ("AN OWNER AND A REMOVAL DATE", True)), 100, 640, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, FeatureFlags)
