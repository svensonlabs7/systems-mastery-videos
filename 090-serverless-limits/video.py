"""Skill 90 · Serverless Limits — "Twenty minutes of work, a fifteen-minute limit". Every run is stopped at the time
limit and its in-memory progress lost, so retries never finish; long work split into checkpointed steps picks up where
the last run stopped. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

X0, W = 300, 1100                             # 20 minutes of work across W pixels
LIMIT = 15 / 20
ROWS_A = [440, 530, 620]
ROWS_B = [440, 530]


class Serverless(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.a = [S("hook-2") + 0.6, S("cause-1") + 0.2, S("cause-1") + 2.2]
        self.b = [S("how-1") + 0.6, S("how-1") + 3.4]

    def run_bar(self, sh, y, t0, start_frac, end_frac, alpha, cut, col):
        p = prog(sh.t, t0, 1.4)
        if p <= 0:
            return
        a, b = X0 + W * start_frac, X0 + W * (start_frac + (end_frac - start_frac) * p)
        sh.fill(rect(a, y, b - a, 50, 4), col, alpha=alpha * 0.85)
        if cut and p >= 1:
            sh.ink(poly((b - 10, y - 14), (b + 6, y + 10), (b - 8, y + 30), (b + 8, y + 64), closed=False), ACCENT,
                   5, alpha=alpha, double=False)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the job, and the time limit
        sh.ink(rect(X0, 360, W, 340, 6), MK3, 2, -2, double=False)
        sh.label("THE BIG EXPORT: 20 MINUTES OF WORK", X0 + W / 2, 330, -2, 28)
        lx = X0 + W * LIMIT
        sh.ink(lines((lx, 350, lx, 720)), ACCENT, 6, -2, alpha=sh.hide(S("how-1")), double=False)
        sh.label("LIMIT: 15 MIN PER RUN", lx, 750, -2, 26, col=ACCENT, bold=1.0, alpha=sh.hide(S("how-1")))

        # straight through: every run cut at the limit, starting again from zero
        early = sh.hide(S("how-1"))
        for i, (y, t0) in enumerate(zip(ROWS_A, self.a)):
            self.run_bar(sh, y, t0, 0, LIMIT, early, True, MK2)
            sh.label(f"RUN {i + 1}", X0 - 70, y + 34, t0, 26, alpha=early)
        sh.note("PROGRESS LOST, START AGAIN FROM ZERO", X0 + W / 2, 800, S("cause-1") + 3.4, 26, "middle", early)

        # checkpoints: each run continues from the last save
        late = sh.hide(S("where-1"))
        if phase2:
            spans = [(0, LIMIT * 0.95), (LIMIT * 0.95, 1.0)]
            for i, ((a, b), y, t0) in enumerate(zip(spans, ROWS_B, self.b)):
                self.run_bar(sh, y, t0, a, b, late, False, PEN if i else MK2)
                sh.label(f"RUN {i + 1}", X0 - 70, y + 34, t0, 26, alpha=late)
            for k in range(1, 6):
                cx = X0 + W * LIMIT * 0.95 * k / 5
                if t >= self.b[0] + 1.4 * k / 5:
                    sh.fill(poly((cx, 420), (cx - 12, 400), (cx + 12, 400)), PEN, alpha=late)
            sh.note("CHECKPOINTS: SAVED PROGRESS", X0 + 20, 392, self.b[0] + 0.6, 22, alpha=late)
            sh.stamp("FINISHED", X0 + W + 130, 560, self.b[1] + 1.4, PEN, 28, rot=-6, alpha=late)
            sh.note("EACH RUN STAYS UNDER 15 MIN. ALSO: MEMORY · REQUEST SIZE · HOW MANY AT ONCE", X0 + W / 2, 760, S("how-2") + 0.6, 24,
                    "middle", sh.hide(S("payoff-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Serverless limits")
        sh.title("SERVERLESS LIMITS", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("4 RUNS, NOTHING KEPT", ACCENT), ("  VS  ", GRAPHITE), ("FINISHED IN 2", PEN)], X0 + W / 2, 860, 36,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("SHORT, BURSTY WORK", True), ("LONG JOBS: A SMALL ALWAYS-ON SERVER", False)),
                     X0 + 40, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Serverless)
