"""Skill 89 · Cold Starts — "Nine seconds, first thing". An app that sleeps to save money makes the first visitor wait
while it starts the machine, loads every library and connects to everything; load only what is used and connect when
first needed, or keep one copy warm when the wait really hurts. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (860, 420, 260, 220)
TL = (300, 1620, 820)
STAGES = (("START MACHINE", 1.5), ("LOAD LIBRARIES", 4.0), ("CONNECT", 1.5), ("ANSWER", 0.5))
LIGHT = (("START", 1.5), ("LOAD WHAT'S USED", 1.2), ("ANSWER", 0.5))


class ColdStarts(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        self.knock = S("hook-2") + 0.4
        self.light = S("how-1") + 1.0
        self.warm = S("how-2") + 0.6

    def timeline(self, sh, stages, at, scale, y, alpha):
        x0 = TL[0]
        for i, (name, sec) in enumerate(stages):
            w = sec * scale
            p = prog(sh.t, at, 0.4)
            col = PEN if name == "ANSWER" else ACCENT if "LIBRAR" in name else MK2
            sh.fill(rect(x0, y, w * p, 50, 4), col, alpha=alpha * 0.85)
            sh.ink(rect(x0, y, w, 50, 4), GRAPHITE, 2.5, at, 0.3, alpha, double=False)
            sh.label(name, x0 + w / 2, y + 86, at + 0.2, 20, alpha=alpha)
            x0 += w
            at += 0.4
        return x0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the app, asleep or awake
        x, y, w, h = APP
        warm = t >= self.warm
        awake = (self.knock + 3.0 <= t < S("how-1")) or warm or (self.light + 1.6 <= t < self.warm)
        sh.app(x, y, -2, w=w, h=h)
        if not awake:
            for i, (dx, dy, sz) in enumerate(((60, -40, 34), (100, -90, 42), (150, -150, 52))):
                sh.text([("Z", MK3)], x + w + dx, y + dy, sz, alpha=sh.show(-2) * (0.6 + 0.2 * i), bold=1.0)
        sh.person(360, 520, -2, "FIRST VISITOR", size=0.9)
        if self.knock <= t < S("name-2"):
            secs = min(9.0, (t - self.knock) * 1.6)
            sh.text([(f"WAITING: {secs:.1f} s", ACCENT)], 360, 700, 30, "middle", alpha=1.0, bold=1.0)

        # the cold path, step by step
        early = sh.hide(S("how-1"))
        sh.label("WHAT WAKING UP COSTS", 1020, 720, S("cause-1") + 0.2, 26, alpha=early)
        if t >= S("cause-1"):
            self.timeline(sh, STAGES, S("cause-1") + 0.4, 160, 760, early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Cold starts")

        # naming it; lighter waking, or one copy kept warm
        sh.title("COLD START", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        if t >= self.light:
            sh.label("LIGHTER WAKE-UP", 560, 720, self.light, 26, alpha=late * sh.hide(self.warm))
            self.timeline(sh, LIGHT, self.light, 200, 760, late * sh.hide(self.warm))
        if warm:
            sh.text([("ONE COPY ALWAYS WARM: NO WAIT", PEN)], 960, 780, 32, "middle", at=self.warm, alpha=late,
                    bold=1.0)
            sh.note("BUT IT COSTS MONEY WHILE IDLE", 960, 830, self.warm + 1.6, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("8.8 s", ACCENT), ("  VS  ", GRAPHITE), ("4.1 s", PEN)], 960, 790, 52, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("LOADING ONE TOOL'S LIBRARIES: FIRST TIME VS CACHED, IN OUR TEST", 960, 840, S("payoff-1") + 1.0, 20,
                "middle", fade)
        sh.checklist((("SCALES TO ZERO, OR SPIKES", True), ("ALWAYS RUNNING: NO COLD STARTS", False)),
                     1240, 420, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, ColdStarts)
