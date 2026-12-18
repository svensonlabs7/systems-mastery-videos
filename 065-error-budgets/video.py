"""Skill 65 · Error Budgets — "Features or fixes?". With no shared number for acceptable failure, features always win;
a budget of the failure an SLO allows is spent by each miss, and a policy agreed in advance says what happens when it
runs out. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

TANK = (1300, 300, 160, 460)
CAUSES = ("GATE KEPT BLOCKING", "USAGE LIMIT", "SHIPPED A BROKEN CHANGE")
POLICY = (200, 560, 760, 260)


class ErrorBudgets(Video):
    start_cam = (700, 520, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.spends = [S("how-1") + 0.8, S("how-1") + 2.0, S("how-2") + 1.6]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the argument
        early = sh.hide(S("name-1"))
        sh.person(400, 420, -2, "FEATURES!", PEN, early, 0.9)
        sh.person(860, 420, -2, "FIX IT!", GRAPHITE, early, 0.9)
        for i in range(3):
            sh.ink(parse(f"M{540 + i * 30} {380 + (i % 2) * 20} Q{620} {350} {720 - i * 30} {380 + (i % 2) * 20}"),
                   MK3, 3, S("hook-1") + 0.6 + i * 0.3, 0.3, early, double=False)
        rel = 1 - 0.12 * clamp((t - S("hook-2")) / 4) if t >= S("hook-2") else 1
        sh.text([(f"RELIABILITY: {int(98 * rel)}%", ACCENT if rel < 1 else GRAPHITE)], 630, 680, 32, "middle",
                at=S("hook-2"), alpha=early, bold=1.0)
        sh.note("NO SHARED NUMBER, JUST OPINIONS", 630, 760, S("cause-1") + 0.4, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Error budgets")

        # naming it: the budget as a tank of allowed failure
        sh.title("ERROR BUDGET", S("name-1") + 0.15)
        x, y, w, h = TANK
        at = S("name-2") + 0.4
        sh.ink(rect(x, y, w, h, 14), GRAPHITE, 5, at, 0.5)
        spent = sum(1 for s in self.spends if t >= s)
        level = max(0.0, 1 - spent / 1.6)
        if t >= at + 0.4:
            fh = (h - 12) * level
            if fh > 0:
                sh.fill(rect(x + 6, y + h - 6 - fh, w - 12, fh, 10), PEN, alpha=0.7)
        sh.label("BUDGET: 20%", x + w / 2, y - 30, at + 0.4, 28, bold=1.0)
        sh.note(f"SPENT: {spent / 1.6:.0%}", x + w / 2, y + h + 44, self.spends[0], 28, "middle",
                sh.hide(S("where-1")))
        sh.note("SLO 80% · 100% − 80% = 20%".replace("−", "-"), x + w / 2, y + h + 84, at + 0.8, 22, "middle",
                sh.hide(S("how-1")))
        for i, s in enumerate(self.spends):
            sh.travel(Lane((x + w + 160, y + 80 + i * 120), (x + w + 10, y + 80 + i * 120)), s - 0.6, 0.6, "ticket",
                      mark="MISS", col=ACCENT, size=1.1)
            sh.note(CAUSES[i], x + w + 30, y + 130 + i * 120, s, 24, alpha=sh.hide(S("where-1")))
        if spent >= 2:
            sh.stamp("EMPTY", x + w / 2, y + h / 2, self.spends[1], ACCENT, 30)

        # the policy, agreed in advance
        px, py, pw, ph = POLICY
        at = S("how-2") + 0.2
        pol = sh.hide(S("where-1"))
        sh.board(px, py - 200, pw, ph, at, "AGREED IN ADVANCE", pol)
        rows = ("BUDGET LEFT: SHIP FREELY", "BUDGET GONE: FEATURES PAUSE, FIXES FIRST",
                "ONE CAUSE OVER A FIFTH: FIX IT FIRST")
        for i, r in enumerate(rows):
            sh.text(r, px + 30, py - 200 + 100 + i * 50, 26, at=at + 0.6 + i * 1.6, alpha=pol, bold=0.6)
        sh.stamp("FEATURES PAUSED", px + pw / 2, py + 120, S("payoff-1") + 3.2, ACCENT, 26, alpha=pol)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("3 MISSES OF 1.6 = 188%", ACCENT)], px + pw / 2, py + 220, 36, "middle", at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.2)
        sh.note("EIGHT RUNS, 80% TARGET, IN OUR TEST", px + pw / 2, py + 260, S("payoff-1") + 1.0, 20, "middle",
                fade)
        sh.checklist((("A TARGET + ENOUGH TRAFFIC", True), ("NOT A PUNISHMENT: A RULE AGREED FIRST", True)),
                     200, 400, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ErrorBudgets)
