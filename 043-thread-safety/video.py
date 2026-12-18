"""Skill 43 · Thread Safety — "The tidy-up". Eight workers read the shared total, add one and write it back; it held
by luck until a helper function gave the interpreter a place to switch mid-update, and most sales vanished. A lock
around read-add-write fixes it; so does giving each worker its own tally. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

WX, WY = 260, [320 + i * 70 for i in range(8)]
TOTAL = (820, 440, 340, 200)
LANES = [Lane((WX + 70, y), (TOTAL[0] - 10, TOTAL[1] + 30 + i * 20)) for i, y in enumerate(WY)]
RATE = 40                                     # sales a second, across all workers, on screen


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


class ThreadSafety(Video):
    start_cam = (900, 560, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.a0, self.tidy = S("hook-1") + 0.6, S("hook-2") + 1.0
        self.l0, self.own0, self.sum = S("how-1") + 0.8, S("how-2") + 0.4, S("how-2") + 3.8

    def counts(self, t):
        """(sales made, total shown)."""
        S = self.S
        if t < S("name-1"):
            made = int(max(0, t - self.a0) * RATE)
            lost = int(max(0, t - self.tidy) * RATE * 0.75)
            return made, made - lost
        if t < S("how-1"):
            return 0, 0
        made = int(max(0, min(t, S("payoff-1")) - self.l0) * RATE)
        return made, made

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # eight workers, and the one shared total
        for i, y in enumerate(WY):
            sh.fill(rect(WX - 70, y - 24, 140, 48, 8), WHITE, -2)
            sh.ink(rect(WX - 70, y - 24, 140, 48, 8), GRAPHITE, 3, -2, double=False)
            sh.label(f"WORKER {i + 1}", WX, y + 6, -2, 22)
        x, y, w, h = TOTAL
        shared = sh.hide(self.own0 + 0.2) + sh.show(self.sum, 0.3)
        sh.board(x, y, w, h, -2, "SHARED TOTAL")
        made, shown = self.counts(t)
        if t < S("how-2") + 0.4 or t >= self.sum:
            sh.text([(f"{shown:,}", ACCENT if shown < made else GRAPHITE)], x + w / 2, y + 150, 56, "middle",
                     alpha=1.0, bold=1.6)
        sh.text(f"SALES MADE: {made:,}", 1500, 500, 30, "middle", alpha=1.0, bold=0.9)
        sh.text([(f"LOST: {made - shown:,}", ACCENT)], 1500, 556, 30, "middle", at=self.tidy,
                 alpha=sh.hide(S("name-1")), bold=0.9)

        # updates flowing in from every worker
        busy = (self.a0 <= t < S("name-1")) or (self.l0 <= t < self.own0)
        if busy:
            for i, lane in enumerate(LANES):
                period = 0.8 if t < S("name-1") else 0.8
                s = t - ((t + i * 0.1) % period)
                sh.travel(lane, s, 0.5, "dot", PEN, size=0.6)
        sh.stamp("TIDIED INTO A HELPER", WX, WY[0] - 70, self.tidy, PEN, 22, rot=-4, alpha=sh.hide(S("name-1")))

        # the mechanism: two workers read the same number
        at = S("cause-1") + 0.6
        mech = sh.hide(S("name-2"))
        for k, (dy, txt) in enumerate(((0, "READ 41 · WRITE 42"), (1, "READ 41 · WRITE 42"))):
            sh.note(txt, 1500, 660 + k * 40, at + k * 0.4, 24, "middle", mech)
        sh.note("TWO SALES, ONE COUNTED", 1500, 760, at + 1.4, 26, "middle", mech)
        sh.title_block(S("cause-1") + 0.4, self.number, "Thread safety")

        # naming it; then a lock around the update
        sh.title("THREAD SAFETY", S("name-1") + 0.15)
        late = sh.hide(self.own0)
        if self.l0 - 0.4 <= t < self.own0:
            padlock(sh, x + w - 30, y + 30, 1.1, alpha=late)
        sh.note("READ, ADD, WRITE: ONE AT A TIME", x + w / 2, y + h + 50, self.l0, 26, "middle", late)

        # or no sharing: each worker keeps its own tally, summed at the end
        own = sh.show(self.own0) * sh.hide(S("payoff-1"))
        for i, wy in enumerate(WY):
            n = int(max(0, min(t, self.sum) - self.own0) * RATE / 8)
            sh.text([(f"{n}", PEN)], WX + 110, wy + 8, 24, alpha=own, bold=0.9)
        if t >= self.sum - 0.6:
            for i, lane in enumerate(LANES):
                sh.travel(lane, self.sum - 0.6, 0.5, "dot", PEN, size=0.6)
        sh.note("EACH WORKER: ITS OWN TALLY", x + w / 2, y + h + 50, self.own0 + 0.2, 26, "middle", own)
        sh.note("ADD THEM UP AT THE END", x + w / 2, y + h + 90, self.sum, 26, "middle", own)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("3 IN 4 LOST", ACCENT), ("  VS  ", GRAPHITE), ("0", PEN)], 820, 330, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("1.2M OF 1.6M UPDATES, IN OUR TEST", 824, 380, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("CHANGED BY SEVERAL WORKERS", True), ("READ-ONLY, OR ONE OWNER: SAFE", False)),
                     1180, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, ThreadSafety)
