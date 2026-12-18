"""Skill 96 · Clock Skew — "Timed out after zero seconds". A wait timed on the wall clock gives up instantly when
the machine corrects its clock forward; a steady clock that only counts forward is unaffected, and events from
different machines are ordered by cause, not by their slightly-off timestamps. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

WALL = (520, 520, 150)
STEADY = (1300, 520, 150)
LOG = (300, 330, 1300, 300)


def clock(sh, cx, cy, r, minutes, label, col, alpha=1.0):
    sh.fill(circle(cx, cy, r), WHITE, alpha=alpha)
    sh.ink(circle(cx, cy, r), GRAPHITE, 6, alpha=alpha, double=False)
    for i in range(12):
        a = math.radians(i * 30)
        sh.ink(lines((cx + (r - 18) * math.sin(a), cy - (r - 18) * math.cos(a),
                      cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a))), GRAPHITE, 3, alpha=alpha,
               double=False)
    a = math.radians(minutes * 6)
    sh.ink(lines((cx, cy, cx + (r - 30) * math.sin(a), cy - (r - 30) * math.cos(a))), col, 7, alpha=alpha,
           double=False)
    sh.fill(circle(cx, cy, 8), GRAPHITE, alpha=alpha)
    sh.label(label, cx, cy + r + 46, None, 26, alpha=alpha, col=col)


class ClockSkew(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.jump = S("cause-1") + 4.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-2")
        early = sh.hide(S("how-2"))

        # two clocks: the wall clock jumps; the steady one only counts forward
        start = S("hook-1") + 0.6
        elapsed = max(0.0, t - start) * 0.3
        wall = elapsed + (22 * ease_out(prog(t, self.jump, 0.3)) if t >= self.jump else 0)
        clock(sh, *WALL, wall, "WALL CLOCK", ACCENT if t >= self.jump else GRAPHITE, early)
        if t >= S("how-1"):
            clock(sh, *STEADY, elapsed, "STEADY CLOCK", PEN, early * sh.show(S("how-1")))
            sh.note("ONLY COUNTS FORWARD", STEADY[0], STEADY[1] - STEADY[2] - 30, S("how-1") + 1.0, 24, "middle",
                    early)
        sh.text([("WAITED: " + ("20 MIN?" if t >= self.jump else f"{elapsed:.0f} MIN"), ACCENT if t >= self.jump
                  else GRAPHITE)], WALL[0], WALL[1] - WALL[2] - 40, 30, "middle", at=start, alpha=early * sh.hide(
                      S("how-1")), bold=1.0)
        if t >= self.jump:
            sh.stamp("+22 MIN: CLOCK CORRECTED", WALL[0] + 330, WALL[1] - 60, self.jump, ACCENT, 22,
                     alpha=sh.hide(S("how-1")))
        sh.stamp("TIMED OUT", WALL[0], WALL[1] + WALL[2] + 110, S("hook-2") + 0.6, ACCENT, 28,
                 alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Clock skew")

        # naming it; ordering across machines
        sh.title("CLOCK SKEW", S("name-1") + 0.15)
        if phase2:
            late = sh.hide(S("where-1"))
            x, y, w, h = LOG
            sh.board(x, y, w, h, S("how-2") + 0.4, "MERGED LOG, SORTED BY TIMESTAMP", late)
            rows = (("10:00:01  SERVER B", "REQUEST RECEIVED", ACCENT), ("10:00:02  SERVER B", "REPLY SENT", ACCENT),
                    ("10:00:04  SERVER A", "REQUEST SENT", GRAPHITE), ("10:00:05  SERVER A", "REPLY RECEIVED",
                                                                      GRAPHITE))
            for i, (ts, ev, col) in enumerate(rows):
                sh.text([(ts + "   ", GRAPHITE), (ev, col)], x + 40, y + 100 + i * 46, 28,
                        at=S("how-2") + 0.8 + i * 0.4, alpha=late, bold=0.7)
            sh.note("A'S CLOCK IS AHEAD: THE REPLY COMES BEFORE ITS REQUEST", x + w / 2, y + h + 46,
                    S("how-2") + 3.0, 24, "middle", late)
            sh.note("FIX: COUNTERS THAT FOLLOW CAUSE AND EFFECT", x + w / 2, y + h + 86, S("how-2") + 6.0, 24,
                    "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("20-MIN WAIT: TIMED OUT IN 0 s", ACCENT)], 960, 860, 36, "middle", at=S("payoff-1") + 0.4,
                alpha=fade * sh.show(S("payoff-1")), bold=1.2)
        sh.checklist((("EVERY TIMEOUT, EVERY MIXED LOG", True), ("SLACK IN FRESHNESS CHECKS", True)),
                     300, 400, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ClockSkew)
