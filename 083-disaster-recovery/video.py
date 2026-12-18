"""Skill 83 · Disaster Recovery — "Stuck halfway". The data was backed up, but the rebuild stalls at the steps whose
inputs (secret keys, tunnel credentials) lived only on the dead disk; two targets, every step written down, every
input backed up off-machine, and a real drill. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

STEPS = ("NEW MACHINE", "INSTALL TOOLS", "RESTORE DATA", "RESTORE SECRET KEYS", "RESTORE TUNNEL", "START APP")
MISSING = {3, 4}
LIST = (620, 300, 620, 470)


class DisasterRecovery(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.dead = S("hook-1") + 0.8
        self.a = S("hook-2") + 0.4
        self.b = S("how-2") + 3.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        fixed = t >= self.b

        # the dead machine
        sh.server(200, 380, -2, None, 170, 210, lights=(ACCENT if t >= self.dead else GRAPHITE,) * 3,
                  alpha=0.5 if t >= self.dead else 1)
        if t >= self.dead:
            sh.cross(285, 485, self.dead, ACCENT, 2.0, sh.hide(S("how-1")))
        sh.label("THE ONE MACHINE", 285, 630, -2, 24)

        # the rebuild steps
        x, y, w, h = LIST
        sh.board(x, y, w, h, -2, "REBUILD STEPS")
        start = self.b if fixed else self.a
        for i, step in enumerate(STEPS):
            yy = y + 100 + i * 60
            done_at = start + (i + 1) * 0.8
            stuck = (not fixed) and i in MISSING
            sh.text([(step, GRAPHITE)], x + 80, yy, 28, at=-2, bold=0.7)
            if fixed or i < min(MISSING):
                sh.check(x + 40, yy - 8, done_at, PEN, 0.7)
            elif stuck and t >= start + (min(MISSING) + 1) * 0.8:
                sh.text([("?", ACCENT)], x + 40, yy, 36, "middle", at=start + (min(MISSING) + 1) * 0.8, bold=1.4)
                sh.note("ONLY ON THE DEAD DISK", x + w + 20, yy, start + 2.6, 22)
        clock = "40 MIN + UNKNOWN" if not fixed else "~50 MIN"
        sh.text([(f"TIME TO RECOVER: {clock}", ACCENT if not fixed else PEN)], x + w / 2, y + h + 60, 32, "middle",
                at=self.a + 3.0 if not fixed else self.b + 4.0, bold=1.0, alpha=sh.hide(S("payoff-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Recovery")

        # naming it; two targets, and an off-machine copy of every input
        sh.title("DISASTER RECOVERY", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= S("how-1"):
            for i, (k, v) in enumerate((("DATA YOU CAN LOSE", "1 HOUR"), ("TIME YOU CAN BE DOWN", "1 HOUR"))):
                sh.text([(k + ": ", GRAPHITE), (v, PEN)], 1300, 360 + i * 60, 28, at=S("how-1") + 1.4 + i * 2.0,
                        alpha=late, bold=0.8)
            sh.db(1600, 560, S("how-2") + 2.6, "OFF-MACHINE COPY", rx=100, h=120, alpha=late)
            sh.note("DATA + KEYS + SETTINGS", 1600, 760, S("how-2") + 3.0, 22, "middle", late)
            sh.stamp("DRILL: PRACTISED", 285, 720, S("how-2") + 5.6, PEN, 24, rot=-4, alpha=late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("40 MIN + UNKNOWN", ACCENT), ("  VS  ", GRAPHITE), ("~50 MIN", PEN)], 1300, 860, 30,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("KEYS NOT BACKED UP VS BACKED UP, IN OUR TEST", 1300, 896, S("payoff-1") + 1.0, 20,
                alpha=fade)
        sh.checklist((("A PLAN YOU'VE ACTUALLY TRIED", True), ("UNTESTED = UNKNOWN RECOVERY TIME", False)),
                     1300, 520, S("where-1") + 0.2, E("where-2") - S("where-1"), 60, 26)


if __name__ == "__main__":
    run(__file__, DisasterRecovery)
