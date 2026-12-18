"""Skill 105 · Terraform — "The firewall it forgot". Two applies read the same state, each adds its own resource, and
the last write wins, so the record forgets one; a locked shared state makes the second wait, and reading the plan
catches a quiet destroy-and-recreate. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

STATE = (680, 360, 560, 300)
A, B = (260, 440), (1660, 440)
TO = {"A": Lane((340, 470), (670, 470)), "B": Lane((1580, 470), (1250, 470))}


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


class Terraform(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.read = S("hook-1") + 1.6
        self.wa, self.wb = S("hook-1") + 3.6, S("hook-1") + 4.2
        self.l0 = S("how-1") + 1.0
        self.plan = S("how-2") + 1.6

    def state(self, t):
        S = self.S
        if t < S("name-1"):
            if t >= self.wb + 0.6:
                return ["tunnel"]
            if t >= self.wa + 0.6:
                return ["firewall"]
            return []
        if t < S("how-1"):
            return []
        got = []
        if t >= self.l0 + 1.4:
            got.append("tunnel")
        if t >= self.l0 + 3.4:
            got.append("firewall")
        return got

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        x, y, w, h = STATE
        sh.board(x, y, w, h, -2, "STATE: WHAT TERRAFORM MADE")
        for i, r in enumerate(self.state(t)):
            sh.text([(r, PEN)], x + 40, y + 110 + i * 56, 38, alpha=1.0, bold=1.0)
        sh.person(*A, -2, "ADDS TUNNEL", size=0.9)
        sh.person(*B, -2, "ADDS FIREWALL", GRAPHITE, size=0.9)
        for lane in TO.values():
            sh.dotted(lane.path(), at=-2)

        if not phase2:
            for k in ("A", "B"):
                sh.travel(TO[k], self.read, 0.6, "ticket", reverse=True, mark="(EMPTY)", size=1.1)
            sh.travel(TO["B"], self.wa, 0.6, "ticket", mark="firewall", size=1.2)
            sh.travel(TO["A"], self.wb, 0.6, "ticket", mark="tunnel", size=1.2)
            sh.stamp("FIREWALL FORGOTTEN", x + w / 2, y + h + 60, self.wb + 1.0, ACCENT, 26,
                     alpha=sh.hide(S("name-1")))
            sh.note("LAST SAVE WINS", x + w / 2, y - 40, S("cause-1") + 3.4, 26, "middle", sh.hide(S("name-1")))
        else:
            late = sh.hide(S("how-2") + 0.8)
            if self.l0 <= t < self.l0 + 1.6:
                padlock(sh, x + w - 40, y + 30, 1.2, PEN)
                sh.note("LOCKED BY A", x + w / 2, y - 40, None, 26, "middle")
            if self.l0 + 2.0 <= t < self.l0 + 3.6:
                padlock(sh, x + w - 40, y + 30, 1.2, PEN)
                sh.note("LOCKED BY B", x + w / 2, y - 40, None, 26, "middle")
            sh.travel(TO["A"], self.l0 + 0.6, 0.6, "ticket", mark="tunnel", size=1.2)
            sh.travel(TO["B"], self.l0 + 2.6, 0.6, "ticket", mark="firewall", size=1.2)
            if self.l0 + 0.4 <= t < self.l0 + 2.0:
                sh.note("B WAITS", B[0], B[1] - 90, None, 26, "middle")
            if t >= self.plan:
                pl = sh.hide(S("payoff-1"))
                sh.board(x - 60, y + h + 30, w + 120, 140, self.plan, "THE PLAN", pl)
                sh.text([("- destroy database, + create database", ACCENT)], x - 30, y + h + 130, 28,
                        at=self.plan + 0.6, alpha=pl, bold=0.8)
        sh.title_block(S("cause-1") + 0.4, self.number, "Terraform")
        sh.title("TERRAFORM", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NO LOCK: 1 LOST", ACCENT), ("  ·  ", GRAPHITE), ("LOCK: BOTH KEPT", PEN)], x + w / 2, y + h + 80, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.checklist((("INFRA AT PROVIDERS WITH APIS", True), ("BACK UP STATE, NO SECRETS IN IT", True)),
                     x - 40, y + h + 50, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Terraform)
