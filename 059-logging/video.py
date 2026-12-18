"""Skill 59 · Logging — "No time, and a forged refund". Thousands of plain lines with no time stamps, and a line
break typed into a customer's name writes a fake "refunded" entry; one structured line per event, with time, ID and
result, keeps the line break inside its field. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LOG = (300, 300, 760, 500)
PLAIN = ("GET /orders 200", "new order 41", "payment ok", "new order 42 from: Ana", "order 42: REFUNDED",
         "GET /orders 200", "payment ok", "GET /health 200")
JSON = ('{"time":"02:14:07","order":41,"event":"paid"}',
        '{"time":"02:14:09","order":42,"event":"new",',
        '  "name":"Ana\\norder 42: REFUNDED"}',
        '{"time":"02:14:10","order":42,"event":"paid"}')
NAME = (1300, 540)


class Logging(Video):
    start_cam = (700, 560, 1.2)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = LOG

        # the log file
        sh.board(x, y, w, h, -2, "APP LOG")
        phase2 = t >= S("how-1")
        if not phase2:
            off = 30 * ((t - S("hook-2")) * 4 % 8) if S("hook-2") <= t < S("cause-1") else 0
            for i, line in enumerate(PLAIN):
                yy = y + 100 + i * 52 - (off % 52 if off else 0)
                if yy < y + 70 or yy > y + h - 20:
                    continue
                forged = "REFUNDED" in line
                sh.text([(line, ACCENT if forged and t >= S("cause-1") else GRAPHITE)], x + 30, yy, 26,
                        alpha=1.0, bold=0.6)
            sh.text([("5,874 LINES · 0 TIME STAMPS", ACCENT)], x + w / 2, y + h + 50, 28, "middle",
                    at=S("hook-2") + 0.4, alpha=sh.hide(S("name-1")), bold=0.9)
            if t >= S("cause-1") + 0.4:
                sh.ink(loop(x + 180, y + 100 + 4 * 52 - 8, 170, 26, grow=0.04), ACCENT, 5, S("cause-1") + 0.4, 0.4,
                       sh.hide(S("name-1")), double=False)
        else:
            for i, line in enumerate(JSON):
                sh.text([(line, PEN if i in (1, 2) else GRAPHITE)], x + 24, y + 120 + i * 70, 27,
                        at=S("how-1") + 0.8 + i * 0.4, bold=0.6)
            sh.ink(loop(x + 380, y + 120 + 2 * 70 - 8, 370, 30, grow=0.03), PEN, 4, S("how-1") + 5.4, 0.4,
                   sh.hide(S("payoff-1")), double=False)
            sh.note("THE LINE BREAK STAYS INSIDE THE NAME", x + w / 2, y + h + 50, S("how-1") + 5.6, 24, "middle",
                    sh.hide(S("how-2")))
            for i, s in enumerate(("NO PASSWORDS OR TOKENS", "ROTATE OLD LOGS")):
                sh.note(s, x + w / 2, y + h + 50 + i * 36, S("how-2") + 0.4 + i * 2.4, 24, "middle",
                        sh.hide(S("payoff-1")))

        # the customer's name, with a line break typed into it
        nx, ny = NAME
        at = S("cause-2") + 0.3
        early = sh.hide(S("how-1"))
        sh.person(nx + 150, ny - 120, at, "A CUSTOMER", size=0.8, alpha=early)
        sh.fill(rect(nx, ny, 360, 120, 10), WHITE, at, alpha=early)
        sh.ink(rect(nx, ny, 360, 120, 10), GRAPHITE, 4, at, 0.3, early, double=False)
        sh.note("NAME:", nx + 20, ny + 40, at, 22, alpha=early)
        sh.text("Ana", nx + 110, ny + 42, 26, at=at + 0.3, alpha=early, bold=0.8)
        sh.text([("[LINE BREAK]", ACCENT)], nx + 160, ny + 42, 20, at=at + 0.8, alpha=early, bold=0.8)
        sh.text("order 42: REFUNDED", nx + 20, ny + 90, 24, at=at + 1.2, alpha=early, bold=0.8)
        sh.title_block(S("cause-1") + 0.4, self.number, "Logging")

        # naming it
        sh.title("LOGGING", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("FORGED", ACCENT), ("  VS  ", GRAPHITE), ("ONE EVENT", PEN)], 1200, 500, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("PLAIN VS STRUCTURED LOG, IN OUR TEST", 1204, 544, S("payoff-1") + 1.0, 20, alpha=fade)
        sh.checklist((("FROM DAY ONE: WHAT, WHEN, WHICH", True), ("KEEP ONLY AS LONG AS NEEDED", True)),
                     1160, 420, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Logging)
