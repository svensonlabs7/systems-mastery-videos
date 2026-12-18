"""Skill 8 · Kubernetes — "The weekend crash". Three copies started once decay to zero; a manager reads the note
("want: 3"), counts what runs, and starts a copy whenever the count falls short, and scales when the note changes.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SLOT_X = [1000 + i * 150 for i in range(5)]   # the copies' slots, left to right
SLOT_Y, SLOT_W, SLOT_H = 500, 110, 140
NOTE = (190, 470, 230, 160)                   # the note: what you want
BOT = (640, 470)                              # the manager
LOOP = (870, 570)                             # its never-ending check


class Kubernetes(Video):
    start_cam = (1205, 560, 1.9)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        h2, m = S("hook-2"), S("how-1") + 1.0
        self.pods = [dict(slot=i, born=-2, died=h2 + 0.3 + i * 0.7, gone=S("name-2") + 0.3) for i in range(3)]
        crash, heal = S("how-2") + 0.3, S("how-2") + 2.2
        self.pods += [dict(slot=i, born=m + i * 0.4, died=crash if i == 1 else 999,
                           gone=heal if i == 1 else 999) for i in range(3)]
        self.pods += [dict(slot=1, born=heal, died=999, gone=999)]
        self.pods += [dict(slot=3 + i, born=S("scale-1") + 1.8 + i * 0.5, died=999, gone=999) for i in range(2)]
        self.want_5 = S("scale-1") + 0.5

    def running(self, t):
        return sum(1 for p in self.pods if p["born"] <= t < p["died"])

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the copies: started, crashed (orange lights, a cross), cleared away when replaced
        for p in self.pods:
            if not p["born"] <= t < p["gone"]:
                continue
            x, dead = SLOT_X[p["slot"]], t >= p["died"]
            a = 0.55 if dead else 1.0
            sh.server(x, SLOT_Y, p["born"], None, SLOT_W, SLOT_H, lights=(ACCENT if dead else GRAPHITE,) * 3, alpha=a)
            if dead:
                sh.cross(x + SLOT_W / 2, SLOT_Y + SLOT_H / 2, p["died"], ACCENT, 1.4)
        sh.text(f"RUNNING: {self.running(t)}", 1355, 730, 34, "middle", alpha=1.0, bold=0.8)
        sh.note("FRIDAY", 1205, 420, S("hook-1") + 0.4, 34, "middle", sh.hide(S("hook-2") + 2.2))
        sh.note("MONDAY", 1205, 420, S("hook-2") + 2.3, 34, "middle", sh.hide(S("name-1")))

        # you start them once, and walk away
        at = S("cause-1") + 0.2
        once = sh.hide(S("name-1"))
        sh.person(300, 560, at, "YOU", alpha=once)
        sh.arrow(lines((380, 600, 960, 600)), at + 0.4, 0.4, alpha=once)
        sh.note("START 3, ONCE", 670, 570, at + 0.7, 28, "middle", once)
        sh.title_block(at + 0.8, self.number, "Kubernetes")

        # naming it: the note, the manager, and its loop
        sh.title("KUBERNETES", S("name-1") + 0.15)
        at = S("name-2") + 0.4
        x, y, w, h = NOTE
        sh.sticky(x, y, w, h, at)
        sh.c.save()
        sh.c.rotate(-4, x + w / 2, y + h / 2)
        sh.text("WANT:", x + 24, y + 56, 34, at=at + 0.5, bold=1.0)
        sh.text("3", x + 70, y + 130, 64, at=at + 0.7, bold=2.0)
        sh.ink(lines((x + 60, y + 104, x + 110, y + 112)), PEN, 6, self.want_5, 0.25, double=False)
        sh.text([("5", PEN)], x + 130, y + 130, 64, at=self.want_5 + 0.3, bold=2.0)
        sh.c.restore()
        sh.robot(BOT[0], BOT[1], at + 0.3, "MANAGER")
        sh.arrow(lines((x + w + 20, y + 70, BOT[0] - 90, BOT[1] + 50)), at + 0.8, 0.3, GRAPHITE)
        if t >= S("how-1"):
            cx, cy = LOOP
            a = sh.show(S("how-1"), 0.3)
            sh.c.save()
            sh.c.rotate((t - S("how-1")) * 140, cx, cy)
            sh.ink(arc(cx, cy, 46, 0, 290), ACCENT, 7, alpha=a, double=False)
            sh.ink(lines((cx + 46, cy - 2, cx + 36, cy - 22), (cx + 46, cy - 2, cx + 62, cy - 16)), ACCENT, 7,
                   alpha=a, double=False)
            sh.c.restore()
            sh.note("COUNT, COMPARE, FIX", cx - 10, cy + 90, S("how-1") + 0.8, 22, "middle", sh.hide(S("payoff-1")))
        sh.note("SEES 2, WANTS 3: START ONE", 1355, 430, S("how-2") + 1.2, 26, "middle", sh.hide(S("scale-1")))
        sh.note("WANTS 5: START TWO", 1355, 430, S("scale-1") + 1.2, 26, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("MANAGER: 3 RUNNING", PEN)], 120, 320, 46, at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.text([("STARTED ONCE: 0", ACCENT)], 120, 382, 46, at=S("payoff-1") + 2.8, alpha=fade, bold=1.4)
        sh.note("RANDOM CRASHES, IN OUR TEST", 124, 430, S("payoff-1") + 1.2, 24, alpha=fade)
        sh.checklist((("MANY APPS, MANY MACHINES", True), ("ONE APP, ONE SERVER: A RESTART SETTING", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 30)


if __name__ == "__main__":
    run(__file__, Kubernetes)
