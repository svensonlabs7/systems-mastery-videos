"""Skill 40 · Deadlocks — "Two transfers, frozen". Ana's transfer locks her account and waits for Ben's while Ben's
locks his and waits for Ana's: a circle of waiting. Locking accounts lowest number first breaks the circle, and a
timeout on every wait turns a mistake into an error. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ACC = {1: (520, 360, 240, 170, "ANA #1"), 2: (1160, 360, 240, 170, "BEN #2")}
WRK = {1: (420, 780, "ANA TO BEN"), 2: (1500, 780, "BEN TO ANA")}
COLS = {1: PEN, 2: GRAPHITE}


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


def bottom(k):
    x, y, w, h, _ = ACC[k]
    return x + w / 2, y + h + 6


class Deadlocks(Video):
    start_cam = (960, 560, 1.2)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        t1 = S("hook-2") + 0.8
        # phase one: each grabs its own account, then wants the other's
        self.a = {"hold": {1: (1, t1), 2: (2, t1 + 0.2)}, "want": t1 + 0.9}
        p = S("how-1") + 1.4
        self.b = dict(w1_l1=p, w2_wait=p + 0.2, w1_l2=p + 0.6, move1=p + 1.0, free1=p + 1.8, w2_l1=p + 2.0,
                      w2_l2=p + 2.4, move2=p + 2.8, free2=p + 3.6)

    def holders(self, t):
        """{account: worker} holding it at time t."""
        S = self.S
        if t < S("name-1"):
            return {acc: w for w, (acc, at) in self.a["hold"].items() if t >= at}
        if t < S("how-1"):
            return {}
        b, out = self.b, {}
        if b["w1_l1"] <= t < b["free1"]:
            out[1] = 1
        if b["w1_l2"] <= t < b["free1"]:
            out[2] = 1
        if b["w2_l1"] <= t < b["free2"]:
            out[1] = 2
        if b["w2_l2"] <= t < b["free2"]:
            out[2] = 2
        return out

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        b = self.b

        # the two accounts and their balances
        ana, ben = 50, 50
        if t >= S("how-1"):
            if t >= b["move1"] + 0.6:
                ana, ben = 40, 60
            if t >= b["move2"] + 0.6:
                ana, ben = 45, 55
        for k, (x, y, w, h, name) in ACC.items():
            sh.fill(rect(x, y, w, h, 12), WHITE, -2)
            sh.marker(rect(x + 12, y + 12, w, h, 12), MK1, -2)
            sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
            sh.label(name, x + w / 2, y + 50, -2, 30, bold=1.0)
            sh.text(f"${ana if k == 1 else ben}", x + w / 2, y + 116, 40, "middle", bold=1.4, alpha=1.0)

        # the two transfers, and the locks they hold
        for k, (x, y, label) in WRK.items():
            sh.fill(rect(x - 130, y - 36, 260, 72, 10), WHITE, -2)
            sh.ink(rect(x - 130, y - 36, 260, 72, 10), COLS[k], 4, -2, double=False)
            sh.label(label, x, y + 8, -2, 26, col=COLS[k], bold=0.9)
        held = self.holders(t)
        for acc, wk in held.items():
            x, y, w, h, _ = ACC[acc]
            padlock(sh, x + w - 30, y + 30, 1.0, COLS[wk])
            wx, wy, _ = WRK[wk]
            sh.ink(lines((wx, wy - 40, *bottom(acc))), COLS[wk], 5, double=False)

        # phase one: each wants the other's account: a circle
        early = sh.hide(S("name-2") + 2.0)
        if self.a["want"] <= t < S("name-2") + 2.2:
            for wk, acc in ((1, 2), (2, 1)):
                wx, wy, _ = WRK[wk]
                sh.arrow(lines((wx, wy - 40, *bottom(acc))), self.a["want"], 0.4, ACCENT, 5, early)
            sh.note("WANTS", 720, 640, self.a["want"] + 0.3, 24, "middle", early)
            sh.note("WANTS", 1200, 640, self.a["want"] + 0.3, 24, "middle", early)
        sh.stamp("FROZEN", 960, 300, S("hook-2") + 2.4, ACCENT, 34, alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Deadlocks")

        # naming it: the circle of waiting
        sh.title("DEADLOCK", S("name-1") + 0.15)
        sh.ink(loop(960, 610, 330, 120, grow=0.06), ACCENT, 6, S("name-2") + 0.4, 0.7, sh.hide(S("how-1")),
               double=False)

        # the rule: lowest number first; transfer two waits on account one, then goes
        sh.note("RULE: LOCK #1 BEFORE #2", 960, 300, S("how-1") + 0.6, 30, "middle", sh.hide(S("payoff-1")))
        if b["w2_wait"] <= t < b["w2_l1"]:
            wx, wy, _ = WRK[2]
            sh.dotted(lines((wx, wy - 40, *bottom(1))), GRAPHITE, 4)
            sh.ink(arc(wx, wy - 70, 22, -90, 360 * prog(t, b["w2_wait"], b["w2_l1"] - b["w2_wait"])), PEN, 4,
                   double=False)
            sh.note("WAITS A MOMENT", wx, wy + 70, None, 24, "middle")
        mv = Lane((ACC[1][0] + ACC[1][2], 445), (ACC[2][0], 445))
        sh.travel(mv, b["move1"], 0.6, "coin")
        sh.travel(mv, b["move2"], 0.6, "coin", reverse=True)
        for k, at in ((1, b["free1"]), (2, b["free2"])):
            sh.check(WRK[k][0] + 150, WRK[k][1] - 30, at, PEN, 0.9, sh.hide(S("payoff-1")))
        sh.note("EVERY WAIT HAS A TIMEOUT", 960, 700, S("how-2") + 3.0, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("BOTH FROZE", ACCENT), ("  VS  ", GRAPHITE), ("BOTH DONE", PEN)], 960, 300, 48, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("OPPOSITE ORDER VS SAME ORDER, IN OUR TEST", 960, 250, S("payoff-1") + 1.0, 24, "middle", fade)
        sh.checklist((("MORE THAN ONE LOCK PER TASK", True), ("ONE LOCK AT A TIME: NO CIRCLE", False)),
                     700, 260, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 28)


if __name__ == "__main__":
    run(__file__, Deadlocks)
