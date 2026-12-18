"""Skill 54 · Rolling Deployments — "An error every release". Restarting everything leaves a gap where nothing runs;
replacing servers one at a time keeps the rest serving, and each comes back only once it reports ready, because
started is not ready. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LB = (500, 540)
SX, SY, SW, SH = 1200, [300, 450, 600, 750], 140, 150
USERS = (180, 540)
IN = Lane((260, 540), (460, 540))
OUT = [Lane((540, 540), (SX - 10, y + SH / 2 - 40)) for y in SY]
STEP = 2.6                                     # one server's turn: drain, replace, start, ready


class Rolling(Video):
    start_cam = (900, 540, 1.0)

    def setup(self):
        S = self.S
        self.restart = (S("hook-2"), S("hook-2") + 2.2)
        self.roll0 = S("how-1") + 0.4

    def state(self, i, t):
        """'up', 'drain', 'down', 'starting' or 'ready-new' for server i."""
        S = self.S
        if t < S("name-1"):
            a, b = self.restart
            return "down" if a <= t < b else "up"
        if t < self.roll0:
            return "up"
        s = self.roll0 + i * STEP
        if t < s:
            return "up"
        if t < s + 0.6:
            return "drain"
        if t < s + 1.2:
            return "down"
        if t < s + 2.0:
            return "starting"
        return "ready-new"

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # users, the load balancer, four servers
        sh.person(*USERS, -2, "VISITORS", size=0.9)
        sh.dotted(IN.path(), at=-2)
        sh.fill(circle(*LB, 40), WHITE, -2)
        sh.ink(circle(*LB, 40), GRAPHITE, 5, -2, double=False)
        sh.label("LB", LB[0], LB[1] + 8, -2, 26, bold=1.0)
        states = [self.state(i, t) for i in range(4)]
        for i, y in enumerate(SY):
            st = states[i]
            col = {"up": GRAPHITE, "drain": MK3, "down": ACCENT, "starting": MK2, "ready-new": PEN}[st]
            sh.server(SX, y, -2, None, SW, SH * 0.7, lights=(col,) * 3, alpha=0.4 if st in ("down", "drain") else 1)
            label = {"up": "OLD", "drain": "FINISHING", "down": "REPLACING", "starting": "STARTED, NOT READY",
                     "ready-new": "NEW, READY"}[st]
            sh.label(label, SX + SW + 30, y + SH * 0.35 + 8, None, 22, "start", col=col)
            sh.dotted(OUT[i].path(), alpha=1.0 if st in ("up", "ready-new") else 0.2)

        # traffic goes only to servers in rotation; during the restart there are none
        failed = 0
        for k in range(80):
            s = S("hook-1") + 0.3 + k * 0.35
            if s > S("where-1"):
                break
            sh.travel(IN, s, 0.3, "dot", PEN, size=0.6)
            live = [i for i in range(4) if self.state(i, s + 0.3) in ("up", "ready-new")]
            if live:
                sh.travel(OUT[live[k % len(live)]], s + 0.3, 0.4, "dot", PEN, size=0.6)
            else:
                failed += t >= s + 0.3
                sh.travel(IN, s + 0.3, 0.3, "ticket", reverse=True, mark="ERROR", col=ACCENT, size=1.0)
        sh.stamp("ALL DOWN", SX + SW / 2, SY[0] - 60, self.restart[0], ACCENT, 26, alpha=sh.hide(self.restart[1]))
        sh.note("STOP ALL, START ALL: A GAP", 500, 380, S("cause-1") + 0.4, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Rolling deployments")

        # naming it; one at a time, back in rotation only when ready
        sh.title("ROLLING DEPLOYMENTS", S("name-1") + 0.15)
        sh.note("ONE AT A TIME", 500, 380, S("name-2") + 0.4, 26, "middle", sh.hide(S("how-2")))
        sh.note("STARTED ISN'T READY", 500, 380, S("how-2") + 1.0, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("44", ACCENT), ("  ·  ", GRAPHITE), ("22", ACCENT), ("  ·  ", GRAPHITE), ("0", PEN)], 120, 760, 52,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("RESTART · ROLLING · ROLLING + READY CHECK, IN OUR TEST", 124, 808, S("payoff-1") + 1.0, 20,
                alpha=fade)
        sh.checklist((("TWO OR MORE COPIES", True), ("OLD AND NEW CAN RUN SIDE BY SIDE", True)),
                     100, 720, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Rolling)
