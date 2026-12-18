"""Skill 78 · SQL Injection — "Or one equals one". The typed password is pasted into the query and its quote breaks
out, turning the question into "blank, or one equals one"; with parameters the query and the value travel apart and
the input is only ever a value. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

FORM = (160, 320, 520, 300)
Q = (780, 380)
BAD = "' OR '1'='1"


class SqlInjection(Video):
    start_cam = (700, 500, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.typed = S("hook-1") + 1.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        safe = t >= S("how-1")

        # the login form
        x, y, w, h = FORM
        sh.board(x, y, w, h, -2, "LOG IN")
        sh.note("USER:", x + 30, y + 110, -2, 26)
        sh.text("admin", x + 150, y + 110, 34, at=-2, bold=0.8)
        sh.note("PASSWORD:", x + 30, y + 190, -2, 26)
        n = int(clamp((t - self.typed) / 1.2) * len(BAD)) if t >= self.typed else 0
        sh.text([(BAD[:n], ACCENT)], x + 220, y + 190, 36, bold=1.0, alpha=1.0)
        if not safe:
            sh.stamp("LOGGED IN AS ADMIN", x + w / 2, y + h + 60, S("hook-2") + 0.8, ACCENT, 26,
                     alpha=sh.hide(S("name-1")))

        # the query the app builds
        qx, qy = Q
        sh.note("THE APP'S QUESTION TO THE DATABASE:", qx, qy - 40, S("cause-1") + 0.2, 28,
                alpha=sh.hide(S("payoff-1")))
        if not safe:
            a = sh.show(S("cause-1") + 0.4) * sh.hide(S("how-1"))
            sh.text([("... WHERE password = '", GRAPHITE), ("' OR '1'='1", ACCENT), ("'", GRAPHITE)], qx, qy + 30, 40,
                    alpha=a, bold=0.8)
            sh.note("THE QUOTE BREAKS OUT", qx + 420, qy + 90, S("cause-1") + 3.0, 26, alpha=a)
            sh.text([("PASSWORD IS BLANK  OR  1 = 1", ACCENT)], qx, qy + 170, 42, at=S("cause-2") + 0.8, alpha=a,
                    bold=1.0)
            sh.stamp("ALWAYS YES", qx + 320, qy + 260, S("cause-2") + 3.4, ACCENT, 30, alpha=a)
        else:
            a = sh.hide(S("payoff-1"))
            sh.text([("... WHERE password = ", GRAPHITE), ("?", PEN)], qx, qy + 30, 44, at=S("how-1") + 0.4, alpha=a,
                    bold=1.0)
            sh.ticket(qx + 220, qy + 130, 2.0, a * sh.show(S("how-1") + 1.6), BAD, w=170)
            sh.note("THE VALUE, SENT SEPARATELY", qx + 220, qy + 200, S("how-1") + 1.8, 22, "middle", a)
            sh.note("SORT BY: ONLY name, date OR price", qx, qy + 300, S("how-2") + 0.6, 30, alpha=a)
        sh.title_block(S("cause-1") + 0.4, self.number, "SQL injection")

        # naming it
        sh.title("SQL INJECTION", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("PASTED: LOGGED IN", ACCENT), ("  VS  ", GRAPHITE), ("PARAMETERS: NO ONE", PEN)], 960, 820, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("THE SAME TYPED PASSWORD, IN OUR TEST", 960, 862, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("EVERY QUERY WITH USER INPUT", True), ("SHELL COMMANDS TOO: DATA OUT OF INSTRUCTIONS", True)),
                     780, 400, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, SqlInjection)
