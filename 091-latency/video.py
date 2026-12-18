"""Skill 91 · Latency — "The outage made us faster". A third of checkouts fail fast, so one average drops from 120 ms
to 85 ms; time successes and failures separately, then find where the time goes: memory is nanoseconds, one trip
across the ocean is 150 ms. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DASH = (200, 320, 640, 420)
STEPS = (("READ MEMORY", 0.0001), ("READ A SMALL FILE", 0.014), ("LOCAL HEALTH CHECK", 0.43), ("DNS LOOKUP", 1.0),
         ("NEW SECURE CONNECTION", 147.0), ("ACROSS THE OCEAN", 150.0))
LADDER = (960, 330, 620)


class Latency(Video):
    start_cam = (520, 540, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2") + 0.4, 1.0)
        self.split = S("how-1") + 1.4
        self.ladder = S("how-2") + 0.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the dashboard: one average, then split by outcome
        x, y, w, h = DASH
        sh.board(x, y, w, h, -2, "DASHBOARD")
        if t < self.split:
            avg = 120 if t < S("hook-2") + 2.4 else 85
            sh.text("AVERAGE RESPONSE", x + w / 2, y + 120, 28, "middle", alpha=1.0, bold=0.8)
            sh.text([(f"{avg} ms", PEN)], x + w / 2, y + 230, 80, "middle", alpha=1.0, bold=2.0)
            if avg == 85:
                sh.note("\"FASTER!\"", x + w / 2, y + 300, S("hook-2") + 2.6, 30, "middle", sh.hide(S("how-1")))
        else:
            sh.text([("SUCCESSES: 120 ms", PEN)], x + 40, y + 140, 36, at=self.split, bold=1.2)
            sh.text([("ERRORS: 2 ms", ACCENT)], x + 40, y + 210, 36, at=self.split + 0.4, bold=1.2)
            sh.text([("ERROR RATE: 30%", ACCENT)], x + 40, y + 280, 36, at=self.split + 0.8, bold=1.2)
        sh.note("FAST ERRORS PULL THE AVERAGE DOWN", x + w / 2, y + h + 50, S("cause-1") + 0.6, 26, "middle",
                sh.hide(S("name-1")))
        sh.stamp("1 IN 3 CHECKOUTS FAILING", x + w / 2, y - 40, S("hook-1") + 0.6, ACCENT, 22,
                 alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Latency")

        # naming it; the ladder of where time goes, on a log scale
        sh.title("LATENCY", S("name-1") + 0.15)
        lx, ly, lw = LADDER
        late = sh.hide(S("where-1"))
        if t >= self.ladder - 0.2:
            sh.label("WHERE THE TIME GOES (LOG SCALE)", lx + lw / 2, ly, self.ladder, 28, alpha=late)
            for i, (name, ms) in enumerate(STEPS):
                at = self.ladder + 0.5 + i * 0.5
                yy = ly + 60 + i * 80
                ln = lw * (math.log10(ms) + 4.2) / 6.6
                slow = ms > 100
                sh.label(name, lx, yy - 12, at, 26, "start", alpha=late)
                sh.fill(rect(lx, yy, ln * prog(t, at, 0.5), 34, 4), ACCENT if slow else MK2, alpha=late * 0.85)
                label = f"{ms:g} ms" if ms >= 0.01 else "100 ns"
                sh.note(label, lx + ln + 14, yy + 26, at + 0.4, 26, alpha=late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0.43 ms", PEN), ("  VS  ", GRAPHITE), ("147 ms", ACCENT)], x + w / 2, y + h + 70, 44, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("LOCAL CHECK VS ONE NEW SECURE CONNECTION, IN OUR TEST", x + w / 2, y + h + 110,
                S("payoff-1") + 1.0, 20, "middle", fade)
        sh.checklist((("ANYTHING A USER WAITS ON", True), ("REUSE CONNECTIONS, BATCH CALLS FIRST", True)),
                     980, 420, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Latency)
