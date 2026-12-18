"""Skill 109 · Production Incidents — "Three hours unnoticed, one hour hunting". Customers are hurt until the harm
stops, not until the cause is understood: the same bug costs 245, 67 or 7 minutes depending on detection and on
mitigating (roll back) before diagnosing. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

X0, SCALE = 520, 4.8                          # timeline: left edge, pixels per minute
ROWS = (("NOBODY NOTICED", 245, ACCENT, (("UNNOTICED", 180), ("HUNTING THE CAUSE", 65))),
        ("FOUND, THEN HUNTED", 67, ACCENT, (("ALERT", 2), ("HUNTING THE CAUSE", 65))),
        ("FOUND, ROLLED BACK", 7, PEN, (("ALERT", 2), ("ROLL BACK", 5))))
Y = [400, 540, 680]


class Incidents(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.rows_at = [S("hook-1") + 0.6, S("how-1") + 0.6, S("how-1") + 4.6]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        sh.label("MINUTES CUSTOMERS COULDN'T PAY", X0 + 245 * SCALE / 2, 320, -2, 26)
        for i, ((name, total, col, parts), y, at) in enumerate(zip(ROWS, Y, self.rows_at)):
            if t < at:
                continue
            sh.label(name, X0 - 30, y + 10, at, 32, "end", col=col if i == 2 else GRAPHITE)
            x = X0
            dur = 4.0 if i == 0 else 2.0
            p = prog(t, at, dur)
            for k, (part, mins) in enumerate(parts):
                w = mins * SCALE
                shown = max(0.0, min(w, total * SCALE * p - (x - X0)))
                if shown > 0:
                    sh.fill(rect(x, y - 24, shown, 48, 4), col, alpha=0.35 + 0.35 * k)
                    sh.ink(rect(x, y - 24, shown, 48, 4), GRAPHITE, 2, double=False)
                    if shown > 140:
                        sh.label(part, x + shown / 2, y + 9, None, 24)
                x += w
            if p >= 1:
                sh.text([(f"{total} MIN", col)], X0 + total * SCALE + 20, y + 10, 32, at=at + dur, bold=1.2)
        sh.note("HURT UNTIL IT STOPS, NOT UNTIL YOU UNDERSTAND", 960, 820, S("cause-1") + 0.4, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Incidents")
        sh.title("INCIDENT RESPONSE", S("name-1") + 0.15)
        steps = ("1 DETECT", "2 ONE PERSON IN CHARGE", "3 STOP THE HARM", "4 THEN FIND THE CAUSE", "5 KEEP A TIMELINE")
        for i, st in enumerate(steps):
            sh.note(st, 300 + i * 300, 820, S("how-1") + 0.8 + i * (1.4 if i < 3 else 2.0), 24, "middle",
                    sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("245", ACCENT), (" · ", GRAPHITE), ("67", ACCENT), (" · ", GRAPHITE), ("7 MINUTES", PEN)], 960, 830,
                44, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("THE SAME BUG, IN OUR MODEL", 960, 875, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("WRITE THE ROUTINE DOWN FIRST", True), ("PRACTISE THE ROLLBACK", True)),
                     700, 790, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 28)


if __name__ == "__main__":
    run(__file__, Incidents)
