"""Skill 111 · Postmortems — "March, May, July". The same outage repeats because each review blamed a person and
changed nothing; a blameless review asks what let it happen and why nothing caught it, and its fixes have owners and
dates and are tracked to done. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CAL = [(320 + i * 230, 360) for i in range(6)]
MONTHS = ("MAR", "APR", "MAY", "JUN", "JUL", "AUG")
DOC = (180, 560, 760, 330)
TRACK = (1060, 560, 680, 330)
FIXES = (("ALERT ON FAILED CHECKOUTS", "ANA", "MAY 3"), ("CONFIG CHECKED BEFORE DEPLOY", "BEN", "MAY 10"),
         ("ROLLBACK BUTTON TESTED", "SAM", "MAY 17"))


class Postmortems(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.outs = [S("hook-1") + 0.6, S("hook-1") + 2.0, S("hook-1") + 3.4]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the calendar of outages
        for i, ((cx, cy), m) in enumerate(zip(CAL, MONTHS)):
            sh.ink(rect(cx - 90, cy - 50, 180, 100, 8), GRAPHITE, 3, -2, double=False)
            sh.label(m, cx, cy - 18, -2, 26)
            idx = {0: 0, 2: 1, 4: 2}.get(i)
            if idx is not None and t >= self.outs[idx] and not (phase2 and idx > 0):
                sh.stamp("DOWN", cx, cy + 20, self.outs[idx], ACCENT, 24)
            if phase2 and i > 0:
                sh.check(cx, cy + 20, S("how-2") + 4.0 + i * 0.2, PEN, 0.8)

        # the review document
        x, y, w, h = DOC
        sh.board(x, y, w, h, -2, "THE REVIEW", sh.hide(S("where-1")))
        if not phase2:
            sh.text([("CAUSE: \"HUMAN ERROR\"", ACCENT)], x + 30, y + 110, 32, at=S("hook-2") + 0.4, bold=1.0)
            sh.text([("ACTION: \"BE MORE CAREFUL\"", ACCENT)], x + 30, y + 170, 32, at=S("hook-2") + 2.2, bold=1.0)
            sh.note("THE SYSTEM DIDN'T CHANGE", x + w / 2, y + h - 40, S("cause-1") + 0.6, 26, "middle",
                    sh.hide(S("name-1")))
        else:
            late = sh.hide(S("where-1"))
            sh.text([("WHAT LET IT HAPPEN?", PEN)], x + 30, y + 110, 32, at=S("how-1") + 0.6, alpha=late, bold=1.0)
            sh.text([("WHY DIDN'T ANYTHING CATCH IT?", PEN)], x + 30, y + 170, 32, at=S("how-1") + 2.0, alpha=late,
                    bold=1.0)
            sh.note("NOT: WHO DID IT", x + 30, y + 230, S("how-1") + 3.4, 26, alpha=late)

            # tracked fixes, each with an owner and a date
            tx, ty, tw, th = TRACK
            sh.board(tx, ty, tw, th, S("how-2") + 0.2, "FIXES: OWNER · DATE", late)
            for i, (fix, who, when) in enumerate(FIXES):
                at = S("how-2") + 0.8 + i * 0.6
                sh.text(fix, tx + 70, ty + 110 + i * 60, 24, at=at, alpha=late, bold=0.7)
                sh.note(f"{who} · {when}", tx + tw - 20, ty + 110 + i * 60, at + 0.2, 22, "end", late)
                sh.check(tx + 36, ty + 102 + i * 60, S("how-2") + 4.0 + i * 0.4, PEN, 0.7, late)
        sh.title_block(S("cause-1") + 0.4, self.number, "Postmortems")
        sh.title("POSTMORTEMS", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO FIXES: 40 INCIDENTS", ACCENT), ("  VS  ", GRAPHITE), ("FIXES DONE: 8", PEN)], 960, 480, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("8 HIDDEN FAULTS, IN OUR MODEL", 960, 520, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("AFTER EVERY INCIDENT THAT HURT USERS", True), ("SHARE IT WITH THE TEAM", True)),
                     x + 30, y + 80, S("where-1") + 0.2, E("where-2") - S("where-1"), 60, 30)


if __name__ == "__main__":
    run(__file__, Postmortems)
