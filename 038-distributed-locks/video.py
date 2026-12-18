"""Skill 38 · Distributed Locks — "Yesterday's report". Server one takes the lock and freezes past its lease, server
two takes it and writes, then server one wakes and overwrites with stale data; numbering every grant lets the storage
refuse any write lower than the highest number it has seen. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SRV = {1: (230, 420), 2: (1550, 420)}
SW_, SH_ = 140, 170
LOCK = (960, 360)
GRANT = {1: Lane((900, 380), (380, 460)), 2: Lane((1020, 380), (1540, 460))}
WRITE = {1: Lane((300, 600), (820, 720)), 2: Lane((1620, 600), (1100, 720))}
DB = (960, 590)
LEASE = 2.8


def padlock(sh, x, y, s=1.0, col=ACCENT, alpha=1.0):
    sh.ink(arc(x, y - 10 * s, 11 * s, 180, 180), col, 5 * s, alpha=alpha, double=False)
    sh.fill(rect(x - 16 * s, y - 10 * s, 32 * s, 26 * s, 4), col, alpha=alpha)


class DistributedLocks(Video):
    start_cam = (960, 520, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)

        def run(t1, fenced):
            return dict(g1=t1, freeze=t1 + 0.7, g2=t1 + 0.4 + LEASE, w2=t1 + 1.4 + LEASE, wake=t1 + 2.6 + LEASE,
                        w1=t1 + 3.0 + LEASE, fenced=fenced)
        self.a = run(S("hook-1") + 0.8, False)
        self.b = run(S("how-1") + 0.4, True)

    def phase(self, t):
        return self.b if t >= self.S("how-1") else self.a if t < self.S("name-1") else None

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        p = self.phase(t)

        # the two servers, the lock service, the storage
        for k, (x, y) in SRV.items():
            frozen = p and k == 1 and p["freeze"] <= t < p["wake"]
            sh.server(x, y, -2, None, SW_, SH_, alpha=0.45 if frozen else 1.0)
            sh.label(f"SERVER {k}", x + SW_ / 2, y + SH_ + 36, -2, 28)
            if frozen:
                sh.note("FROZEN", x + SW_ / 2, y - 30, None, 26, "middle")
        sh.fill(rect(LOCK[0] - 110, LOCK[1] - 50, 220, 100, 12), WHITE, -2)
        sh.ink(rect(LOCK[0] - 110, LOCK[1] - 50, 220, 100, 12), GRAPHITE, 5, -2)
        sh.label("LOCK", LOCK[0] - 30, LOCK[1] + 8, -2, 30, bold=1.0)
        padlock(sh, LOCK[0] + 50, LOCK[1] + 4, 1.0, GRAPHITE)
        for k in (1, 2):
            sh.dotted(GRANT[k].path(), at=-2)
            sh.dotted(WRITE[k].path(), at=-2)
        sh.db(DB[0], DB[1], -2, "STORAGE", rx=150, h=210)

        # the report on file, and the highest number seen
        report, highest = "TODAY'S", None
        if p:
            fenced = p["fenced"]
            if t >= p["w2"] + 0.6:
                report, highest = "TODAY'S", 34 if fenced else None
            if t >= p["w1"] + 0.6 and not fenced:
                report = "YESTERDAY'S"
        sh.text([(f"REPORT: {report}", ACCENT if report != "TODAY'S" else GRAPHITE)], DB[0], DB[1] + 128, 26,
                "middle", alpha=1.0, bold=0.9)
        if highest:
            sh.text([(f"HIGHEST SEEN: {highest}", PEN)], DB[0], DB[1] + 166, 26, "middle", alpha=1.0, bold=0.9)

        # the run: grant, freeze, lease expires, the other takes it and writes, the frozen one wakes and writes
        if p:
            fenced = p["fenced"]
            m1, m2 = ("LOCK 33", "LOCK 34") if fenced else ("LOCK", "LOCK")
            sh.travel(GRANT[1], p["g1"], 0.6, "ticket", mark=m1, size=1.3)
            sh.travel(GRANT[2], p["g2"], 0.6, "ticket", mark=m2, size=1.3)
            if p["g1"] + 0.6 <= t < p["g1"] + 0.6 + LEASE - 0.4:
                q = prog(t, p["g1"] + 0.6, LEASE - 0.4)
                sh.ink(arc(LOCK[0], LOCK[1], 82, -90, 360 * (1 - q)), ACCENT, 5, double=False)
            if p["g1"] + LEASE + 0.2 <= t < p["g2"] + 0.8:
                sh.note("EXPIRED", LOCK[0], LOCK[1] - 76, None, 26, "middle")
            sh.travel(WRITE[2], p["w2"], 0.6, "ticket", mark="#34" if fenced else "TODAY", size=1.3)
            sh.travel(WRITE[1], p["w1"], 0.6, "ticket", mark="#33" if fenced else "OLD", col=MK1, size=1.3)
            if fenced:
                sh.travel(WRITE[1], p["w1"] + 0.7, 0.6, "ticket", reverse=True, mark="33 < 34", col=ACCENT, size=1.3)
                sh.cross(DB[0] - 190, DB[1] + 40, p["w1"] + 0.6, ACCENT, 1.1, sh.hide(S("payoff-1")))
        sh.stamp("STALE REPORT", DB[0], DB[1] - 60, self.a["w1"] + 0.6, ACCENT, 28, alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Distributed locks")

        # naming it
        sh.title("DISTRIBUTED LOCK", S("name-1") + 0.15)
        sh.note("ONE AT A TIME, ACROSS MACHINES", DB[0], DB[1] - 60, S("name-2") + 0.4, 26, "middle",
                sh.hide(S("how-1")))
        sh.note("REFUSED: LOWER NUMBER", DB[0], DB[1] - 60, self.b["w1"] + 0.7, 26, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("STALE WON", ACCENT), ("  VS  ", GRAPHITE), ("STALE REFUSED", PEN)], 120, 880, 38,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("THE FROZEN SERVER'S WRITE, IN OUR TEST", 124, 930, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("AVOID DUPLICATE WORK: SIMPLE LOCK", True), ("PROTECT DATA: STORAGE CHECKS NUMBER", True)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, DistributedLocks)
