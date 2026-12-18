"""Skill 64 · SLIs — "Six of eight, by whose count?". The app counts builds that completed; users care about builds
that shipped, and the two disagree on which runs were good. Good events over valid events, measured from the user's
side. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

RUNS = ((True, True), (False, True), (False, True), (True, True), (True, True), (True, True), (True, False),
        (True, True))                         # (app says completed, user got it shipped)
CX, CY, DX = 420, 420, 150
COL1, COL2 = 560, 700                         # rows for the two verdicts


class Slis(Video):
    start_cam = (960, 560, 1.05)

    def setup(self):
        S = self.S
        self.a = S("hook-2") + 0.4
        self.b = S("how-1") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # eight build requests
        for i in range(8):
            x = CX + i * DX
            sh.ticket(x, CY, 1.4, mark=f"#{i + 1}")
        sh.label("8 REQUESTS", CX + 3.5 * DX, CY - 70, -2, 26)

        # the app's own verdict: did my job finish?
        sh.label("APP: FINISHED?", 110, COL1 + 8, S("hook-1") + 0.6, 24, "start")
        for i, (done, _) in enumerate(RUNS):
            at = self.a + i * 0.15
            (sh.check if done else sh.cross)(CX + i * DX, COL1, at, GRAPHITE if done else ACCENT, 0.9)
        app_n = sum(1 for d, _ in RUNS if d)
        sh.text([(f"{app_n} OF 8 = 75%", GRAPHITE)], CX + 8 * DX - 40, COL1 + 10, 30, at=self.a + 1.4, bold=1.0)

        # the user's verdict: did it ship?
        sh.label("USER: SHIPPED?", 110, COL2 + 8, self.b - 0.4, 24, "start", col=PEN)
        for i, (_, got) in enumerate(RUNS):
            at = self.b + i * 0.15
            (sh.check if got else sh.cross)(CX + i * DX, COL2, at, PEN if got else ACCENT, 0.9)
        user_n = sum(1 for _, g in RUNS if g)
        sh.text([(f"{user_n} OF 8 = 88%", PEN)], CX + 8 * DX - 40, COL2 + 10, 30, at=self.b + 1.4, bold=1.0)

        # the disagreements
        for i, (done, got) in enumerate(RUNS):
            if done != got:
                x = CX + i * DX
                sh.ink(rect(x - 40, COL1 - 40, 80, COL2 - COL1 + 80, 12), ACCENT, 4, S("cause-1") + 0.6 if
                       t < S("how-1") else self.b + 1.6, 0.4, sh.hide(S("where-1")), double=False)
        sh.note("THE APP GRADING ITSELF", 960, 820, S("cause-1") + 0.4, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "SLIs")

        # naming it; good over valid, from the user's side
        sh.title("SERVICE LEVEL INDICATOR", S("name-1") + 0.15)
        sh.text([("GOOD EVENTS ÷ VALID EVENTS".replace("÷", "/"), PEN)], 960, 820, 34, "middle",
                at=S("how-1") + 0.4, alpha=sh.hide(S("payoff-1")), bold=1.2)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("75%", GRAPHITE), ("  VS  ", GRAPHITE), ("88%", PEN), ("  · NOT THE SAME 8", ACCENT)], 960, 820, 36,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("ONE OR TWO, FOR WHAT USERS CARE ABOUT", True), ("AN SLO IS A TARGET FOR ONE", True)),
                     560, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Slis)
