"""Skill 88 · Cost Optimization — "The bill doubled". One total hides which step spends what; tagging every cost with
its step and measuring cost per shipped feature shows the design review running on changes with no design, which can
be skipped with no checks lost. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

BILL = (200, 320, 520, 560)
BARS = (900, 340, 840)
STEPS = (("BUILD", 0.38, PEN), ("CODE REVIEW", 0.22, MK2), ("SAFETY REVIEW", 0.14, MK2),
         ("DESIGN REVIEW", 0.18, ACCENT), ("ABANDONED WORK", 0.08, MK3))


class Cost(Video):
    start_cam = (460, 600, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.tag = S("how-1") + 1.4
        self.cut = S("how-2") + 2.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the bill
        x, y, w, h = BILL
        sh.fill(rect(x, y, w, h, 10), WHITE, -2)
        sh.ink(rect(x, y, w, h, 10), GRAPHITE, 5, -2)
        sh.text("AI BILL, THIS QUARTER", x + 30, y + 60, 28, at=-2, bold=0.9)
        total = 4800 if t < self.cut + 0.6 else 3940
        sh.text([(f"${total:,}", ACCENT if total > 4000 else PEN)], x + w / 2, y + 180, 72, "middle", alpha=1.0,
                bold=1.8)
        sh.text([("LAST QUARTER: $2,400", GRAPHITE)], x + w / 2, y + 250, 26, "middle", at=-2, bold=0.6)
        sh.note("(EXAMPLE NUMBERS)", x + w / 2, y + 290, -2, 20, "middle")
        sh.note("ONE TOTAL. NO DETAIL.", x + w / 2, y + 340, S("cause-1") + 0.4, 28, "middle", sh.hide(S("how-1")))
        sh.stamp("CUT THE SAFETY REVIEWS?", x + w / 2, y + h + 50, S("hook-2") + 1.0, ACCENT, 22,
                 alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Cost optimization")

        # naming it; the bill tagged by step
        sh.title("COST OPTIMIZATION", S("name-1") + 0.15)
        bx, by, bw = BARS
        late = sh.hide(S("where-1"))
        if t >= self.tag - 0.4:
            for i, (name, share, col) in enumerate(STEPS):
                yy = by + i * 90
                cut = name == "DESIGN REVIEW" and t >= self.cut
                full = bw * 0.9 * share / 0.38
                ln = full * (0.45 if cut else 1) * prog(t, self.tag + i * 0.3, 0.5)
                sh.label(name, bx, yy - 14, self.tag + i * 0.3, 26, "start", alpha=late)
                sh.fill(rect(bx, yy, ln, 34, 4), col, alpha=late * 0.85)
                if cut:
                    sh.dotted(rect(bx + ln, yy, full - ln, 34, 4), ACCENT, 3, alpha=late)
            sh.note("PER SHIPPED FEATURE: $117", bx, by + 5 * 90 + 10, S("how-1") + 4.0, 26, alpha=late)
            sh.note("ONLY WHERE SOMETHING VISUAL CHANGED", bx + bw * 0.9 * 0.18 / 0.38 + 20, by + 3 * 90 + 24,
                    self.cut + 0.4, 22, alpha=late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("31% OF REVIEWS SKIPPED", PEN)], x + w / 2, y + 420, 32, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("NO CHECKS LOST, IN OUR TEST", x + w / 2, y + 460, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("A BILL YOU CAN'T EXPLAIN", True), ("A SPENDING CAP", True)),
                     900, 380, S("where-1") + 0.2, E("where-2") - S("where-1"), 60, 30)


if __name__ == "__main__":
    run(__file__, Cost)
