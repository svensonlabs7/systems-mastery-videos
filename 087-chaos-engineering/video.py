"""Skill 87 · Chaos Engineering — "The fallback nobody tried". The team believes the shop hides the recommendations box
if that service dies; on Black Friday the whole shop goes down. State what healthy looks like, switch the service off
on purpose for five percent of traffic with an off switch ready, and watch the number. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PAGE = (200, 300, 640, 560)
REC = (1300, 420)
GAUGE = (1500, 760, 120)


class Chaos(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.down = S("hook-2") + 0.4
        self.inject = S("how-1") + 4.4

    def success(self, t):
        S = self.S
        if t < S("how-1"):
            return 0 if t >= self.down + 1.2 else 100
        if t >= self.inject + 0.6:
            return 95
        return 100

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the shop page with a recommendations box
        x, y, w, h = PAGE
        dead = (not phase2 and t >= self.down + 1.2)
        sh.fill(rect(x, y, w, h, 14), WHITE, -2)
        sh.ink(rect(x, y, w, h, 14), ACCENT if dead else GRAPHITE, 5, -2)
        sh.text("SHOP", x + 30, y + 50, 30, at=-2, bold=1.0)
        for i in range(3):
            sh.marker(rect(x + 30 + i * 200, y + 90, 180, 160, 8), MK1, -2)
            sh.ink(rect(x + 30 + i * 200, y + 90, 180, 160, 8), GRAPHITE, 3, -2, double=False)
        rb = rect(x + 30, y + 300, w - 60, 200, 10)
        sh.dotted(rb, PEN, 3, -2)
        sh.note("RECOMMENDED FOR YOU", x + 50, y + 340, -2, 24)
        if dead:
            sh.fill(rect(x + 4, y + 4, w - 8, h - 8, 12), PAPER, alpha=0.75)
            sh.stamp("WHOLE SHOP DOWN", x + w / 2, y + h / 2, self.down + 1.2, ACCENT, 34)

        # the recommendations service
        sh.server(REC[0] - 70, REC[1] - 90, -2, None, 140, 180,
                  lights=(ACCENT if (t >= self.down and not phase2) or t >= self.inject else GRAPHITE,) * 3)
        sh.label("RECOMMENDATIONS", REC[0], REC[1] + 120, -2, 24)
        if (not phase2 and t >= self.down) or t >= self.inject:
            sh.cross(REC[0], REC[1], self.down if not phase2 else self.inject, ACCENT, 1.6)
        sh.note("\"IT JUST HIDES THE BOX\"", REC[0], REC[1] - 140, S("hook-1") + 2.2, 26, "middle",
                sh.hide(S("hook-2") + 1.6))
        sh.note("NEVER ACTUALLY TRIED", REC[0], REC[1] - 140, S("cause-1") + 0.4, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Chaos engineering")

        # naming it; the hypothesis, the gauge, the 5% slice and the off switch
        sh.title("CHAOS ENGINEERING", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if phase2:
            sh.text([("HEALTHY: 99% OF PAGES LOAD", PEN)], REC[0], REC[1] - 150, 28, "middle", at=S("how-1") + 0.6,
                    alpha=late, bold=1.0)
            gx, gy, r = GAUGE
            v = self.success(t)
            sh.ink(arc(gx, gy, r, 180, 180), GRAPHITE, 6, S("how-1") + 1.0, 0.4, late, double=False)
            sh.ink(arc(gx, gy, r, 180, 180 * v / 100), PEN if v >= 99 else ACCENT, 12, S("how-1") + 1.2, 0.3, late,
                   double=False)
            sh.text(f"{v}%", gx, gy - 20, 40, "middle", at=S("how-1") + 1.2, alpha=late, bold=1.4)
            sh.note("ONLY 5% OF VISITORS", 1110, 610, S("how-2") + 0.6, 24, "middle", late)
            sh.note("WEEKDAY · WATCHED · OFF SWITCH READY", 1110, 650, S("how-2") + 2.4, 22, "middle", late)
            sh.stamp("WEAKNESS FOUND, CHEAPLY", 1220, 880, self.inject + 2.4, PEN, 24, rot=-4, alpha=sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO FALLBACK: 0%", ACCENT), ("  ·  ", GRAPHITE), ("5% SLICE: WORST CASE 5%", PEN)], 1300, 880,
                30, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("SAFETY NETS + MONITORING EXIST", True), ("START SMALL, IN A TEST ENVIRONMENT", True)),
                     960, 620, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Chaos)
