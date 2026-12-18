"""Skill 66 · Observability — "Which order costs the most?". Logs, charts and alerts answer only the questions planned
for, and the cost was never recorded; one wide record per piece of work turns a new question into a filter and a sum.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

Q = (960, 270)
TOOLS = (("LOGS", 300), ("CHARTS", 760), ("ALERTS", 1220))
FIELDS = ("ORDER: 812", "CUSTOMER: ANA", "STEP: SUMMARY", "TIME: 4.2 s", "COST: $0.18", "RESULT: OK")
CARD = (240, 360, 520, 400)
ROWS = (("SUMMARY", 0.18, 14), ("TRANSLATE", 0.04, 30), ("IMAGE", 0.61, 6))


class Observability(Video):
    start_cam = (960, 480, 1.05)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.sum = S("how-2") + 1.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the question
        sh.text([("WHICH KIND OF ORDER COSTS THE MOST?", PEN)], Q[0], Q[1], 40, "middle", at=S("hook-1") + 0.8,
                bold=1.2, alpha=sh.hide(S("name-1")))

        # three tools, none of them can answer
        early = sh.hide(S("name-1"))
        for i, (name, x) in enumerate(TOOLS):
            at = S("hook-2") + i * 0.4
            sh.fill(rect(x, 420, 400, 220, 12), WHITE, at, alpha=early)
            sh.ink(rect(x, 420, 400, 220, 12), GRAPHITE, 4, at, 0.3, early)
            sh.label(name, x + 200, 460, at + 0.2, 28, alpha=early, bold=1.0)
            sh.cross(x + 200, 560, at + 0.4, ACCENT, 1.0, early)
        sh.text([("EVERY LINE: \"TOKENS: 0\"", ACCENT)], 960, 760, 34, "middle", at=S("cause-1") + 4.8,
                alpha=early, bold=1.0)
        sh.title_block(S("cause-1") + 0.4, self.number, "Observability")

        # naming it; one wide record per piece of work
        sh.title("OBSERVABILITY", S("name-1") + 0.15)
        x, y, w, h = CARD
        late = sh.hide(S("where-1"))
        at = S("how-1") + 0.4
        sh.board(x, y, w, h, at, "ONE RECORD PER ORDER", late)
        for i, f in enumerate(FIELDS):
            sh.text([(f, PEN if "COST" in f else GRAPHITE)], x + 40, y + 100 + i * 46, 28, at=at + 0.8 + i * 0.5,
                    alpha=late, bold=0.8)

        # a new question becomes a filter and a sum
        tx, ty = 900, 420
        at = self.sum
        sh.board(tx, ty - 60, 800, 320, at, "WHICH KIND COSTS THE MOST?", late)
        for i, (kind, cost, n) in enumerate(ROWS):
            yy = ty + 60 + i * 70
            total = cost * n
            sh.label(kind, tx + 120, yy + 8, at + 0.4 + i * 0.3, 24, alpha=late)
            bw = 420 * total / 4
            sh.fill(rect(tx + 240, yy - 16, bw * prog(t, at + 0.5 + i * 0.3, 0.5), 32, 4),
                    ACCENT if kind == "IMAGE" else MK2, alpha=late * 0.85)
            sh.note(f"${total:.2f}", tx + 260 + bw, yy + 8, at + 0.9 + i * 0.3, 24, alpha=late)
        sh.note("ALWAYS ZERO? THAT'S NOT DATA", x + w / 2, y + h + 50, S("how-2") + 5.0, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("3 OF 8", PEN)], 1300, 820, 56, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("NEW QUESTIONS FULLY ANSWERED, IN OUR TEST", 1300, 870, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("YOUR MOST COMMON WORK, RECORDED RICHLY", True), ("INCLUDE WHAT YOU PAY FOR", True)),
                     560, 400, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Observability)
