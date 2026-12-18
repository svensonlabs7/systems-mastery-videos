"""Skill 33 · Leader Election — "The newsletter, three times". Every copy sends the newsletter; one elected leader
sends it alone; when the leader goes quiet, identical waits split the vote but random waits let one ask first; and a
late-waking old leader checks before acting. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

COPIES = {"A": 620, "B": 1000, "C": 1380}
CY, CW, CH = 440, 150, 170
INBOX = (220, 540)
MAIL = {k: Lane(*Lane.quad((x + CW / 2, CY + CH + 60), ((x + INBOX[0]) / 2, 860), (INBOX[0] + 50, INBOX[1] + 70)))
        for k, x in COPIES.items()}


def crown(sh, x, y, at, alpha=1.0):
    p = poly((x - 28, y + 14), (x - 28, y - 12), (x - 14, y + 2), (x, y - 18), (x + 14, y + 2), (x + 28, y - 12),
             (x + 28, y + 14))
    sh.fill(p, ACCENT, at, alpha=alpha)
    sh.ink(p, ACCENT_DARK, 3, at, 0.2, alpha, double=False)


class LeaderElection(Video):
    start_cam = (700, 480, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.triple = [S("hook-1") + 1.2 + i * 0.3 for i in range(3)]
        self.a_dies = S("how-1") + 0.2
        h = S("how-1")
        self.split = [(h + 0.6, 1.2), (h + 2.6, 1.2)]           # both wait the same, both ask, the vote splits
        self.rand = {"B": (h + 4.6, 2.0), "C": (h + 4.6, 1.1)}  # random waits: C asks first
        self.c_leads = h + 6.6
        self.a_back = S("how-2") + 0.4
        self.c_sends = S("how-2") + 4.2

    def leader(self, t):
        S = self.S
        if S("name-2") + 0.5 <= t < self.a_dies:
            return "A"
        return "C" if t >= self.c_leads else None

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the customer's inbox, and three copies of your app
        sh.person(*INBOX, -2, "CUSTOMER", size=0.9)
        dead = self.a_dies <= t < self.a_back
        for k, x in COPIES.items():
            sh.server(x, CY, -2, None, CW, CH, lights=(ACCENT if k == "A" and dead else GRAPHITE,) * 3,
                      alpha=0.5 if k == "A" and dead else 1.0)
            sh.label(f"COPY {k}", x + CW / 2, CY + CH + 36, -2, 28)
        if dead:
            sh.cross(COPIES["A"] + CW / 2, CY + CH / 2, self.a_dies, ACCENT, 1.4)
        lanes = sh.hide(S("payoff-1"))
        for k, lane in MAIL.items():
            sh.dotted(lane.path(), at=-2, alpha=lanes)

        # every copy sends the newsletter
        for k, s in zip(COPIES, self.triple):
            sh.travel(MAIL[k], s, 0.9, "ticket", mark="NEWS", size=1.2)
        sent = sum(1 for s in self.triple if t >= s + 0.9) if t < S("name-1") else int(t >= self.c_sends + 0.9)
        sh.text([(f"NEWSLETTERS TODAY: {sent}", ACCENT if sent > 1 else PEN)], INBOX[0], INBOX[1] - 80, 26, "middle",
                at=S("hook-1") + 0.6, alpha=1.0, bold=0.8)
        sh.note("SOME JOBS: EXACTLY ONE COPY", 1100, 340, S("cause-1") + 0.4, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Leader election")

        # naming it: one leader, wearing the crown, with heartbeats to the others
        sh.title("LEADER ELECTION", S("name-1") + 0.15)
        lead = self.leader(t)
        if lead:
            crown(sh, COPIES[lead] + CW / 2, CY - 50, S("name-2") + 0.5 if lead == "A" else self.c_leads)
            src = COPIES[lead] + CW / 2
            for k, x in COPIES.items():
                if k != lead and int((t - S("name-2")) / 0.9) % 2 == 0:
                    p = ((t - S("name-2")) % 0.9) / 0.9
                    sh.dot(lerp(src, x + CW / 2, p), CY + CH + 70, 7, PEN)
        if S("name-2") + 1.0 <= t < self.a_dies:
            sh.note("HEARTBEAT", 810, CY + CH + 110, None, 22, "middle")

        # the vote: identical waits split it; random waits let one ask first
        def timer(x, s, dur, col):
            p = prog(t, s, dur)
            if 0 < p < 1:
                sh.ink(arc(x + CW / 2, CY + CH / 2, 100, -90, 360 * p), col, 5, double=False)
        for s, dur in self.split:
            for k in ("B", "C"):
                timer(COPIES[k], s, dur, PEN)
                if s + dur <= t < s + dur + 0.8:
                    sh.note("VOTE FOR ME", COPIES[k] + CW / 2, CY - 30, None, 24, "middle")
            if s + dur + 0.3 <= t < s + dur + 1.0:
                sh.stamp("SPLIT VOTE", 1190, CY - 90, s + dur + 0.3, ACCENT, 26)
        for k, (s, dur) in self.rand.items():
            timer(COPIES[k], s, dur, ACCENT if k == "C" else PEN)
        sh.note("RANDOM WAITS", 1190, 340, self.rand["B"][0], 26, "middle", sh.hide(S("how-2")))
        c_asks = self.rand["C"][0] + self.rand["C"][1]
        if c_asks <= t < self.c_leads + 0.4:
            sh.note("VOTE FOR ME", COPIES["C"] + CW / 2, CY - 30, None, 24, "middle")
        if c_asks + 0.4 <= t < self.c_leads + 0.4:
            sh.note("OK", COPIES["B"] + CW / 2, CY - 30, None, 24, "middle")

        # the old leader wakes up, checks, and stands down; the new one sends once
        sh.note("STILL THE LEADER? NO", COPIES["A"] + CW / 2, CY - 30, self.a_back + 0.4, 24, "middle",
                sh.hide(S("payoff-1")))
        sh.travel(MAIL["C"], self.c_sends, 0.9, "ticket", mark="NEWS", size=1.2)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("0 OF 1000", ACCENT), ("  VS  ", GRAPHITE), ("1000", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("LEADERS CHOSEN: SAME WAITS VS RANDOM, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("SEVERAL COPIES, ONE-ONLY JOB", True), ("ONE COPY: ALREADY THE LEADER", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, LeaderElection)
