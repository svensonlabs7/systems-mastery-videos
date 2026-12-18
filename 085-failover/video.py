"""Skill 85 · Failover — "Two mains". A cable blip makes the standby take over while the main is still alive, so
both accept orders and disagree; a lease the main must keep renewing means the standby promotes only after it has
expired: a blip changes nothing, a real crash switches cleanly. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

MAIN, STBY = (700, 440), (1400, 440)
APP = (240, 760)
LINK = (840, 1260, 420)


class Failover(Video):
    start_cam = (960, 560, 1.0)

    def setup(self):
        S = self.S
        self.blip = (S("hook-2") + 0.4, S("cause-1") + 3.0)
        self.promote1 = S("hook-2") + 2.4
        self.blip2 = (S("how-2") + 0.6, S("how-2") + 3.0)
        self.crash = S("how-2") + 4.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # main, standby, the link between them
        main_dead = phase2 and t >= self.crash
        stby_main = (not phase2 and t >= self.promote1) or (phase2 and t >= self.crash + 2.0)
        sh.db(*MAIN, -2, None, rx=120, h=180, alpha=0.4 if main_dead else 1)
        sh.db(*STBY, -2, None, rx=120, h=180)
        sh.label("MAIN" if not main_dead else "MAIN (CRASHED)", MAIN[0], MAIN[1] + 230, -2, 28,
                 col=ACCENT if main_dead else GRAPHITE, bold=1.0)
        sh.label("MAIN TOO" if (stby_main and not phase2) else "NEW MAIN" if stby_main else "STANDBY",
                 STBY[0], STBY[1] + 230, -2, 28, col=ACCENT if (stby_main and not phase2) else PEN if stby_main
                 else GRAPHITE, bold=1.0)
        if main_dead:
            sh.cross(MAIN[0], MAIN[1] + 90, self.crash, ACCENT, 2.0)
        x0, x1, ly = LINK
        blip = self.blip if not phase2 else self.blip2
        if blip[0] <= t < blip[1]:
            sh.dotted(lines((x0, ly, 1010, ly), (1090, ly, x1, ly)))
            sh.ink(poly((1030, ly - 40), (1060, ly - 10), (1032, ly + 10), (1066, ly + 40), closed=False), ACCENT, 6,
                   double=False)
            sh.note("CAN'T REACH", 1050, ly - 64, None, 24, "middle")
        else:
            sh.dotted(lines((x0, ly, x1, ly)), at=-2)

        # orders from the app; with two mains, they split
        sh.app(APP[0] - 110, APP[1] - 40, -2, w=220, h=150)
        to_m = Lane((APP[0] + 160, APP[1] + 20), (MAIN[0] - 130, MAIN[1] + 110))
        to_s = Lane((APP[0] + 160, APP[1] + 60), (STBY[0] - 130, STBY[1] + 150))
        for k in range(30):
            s = S("hook-1") + 0.8 + k * 0.8
            if s > S("where-1"):
                break
            two = (not phase2) and s >= self.promote1
            to_new = phase2 and s >= self.crash + 2.0
            if to_new or (two and k % 2):
                sh.travel(to_s, s, 0.9, "ticket", size=1.1)
            elif not (phase2 and self.crash <= s < self.crash + 2.0):
                sh.travel(to_m, s, 0.7, "ticket", size=1.1)
        if not phase2:
            sh.stamp("THEY DISAGREE", 1050, 880, self.promote1 + 2.0, ACCENT, 28, alpha=sh.hide(S("name-1")))
            sh.note("DEAD, OR JUST UNREACHABLE?", 1050, 790, S("cause-1") + 0.6, 28, "middle", sh.hide(S("name-1")) *
                    sh.show(S("cause-1") + 0.6))
        sh.title_block(S("cause-1") + 0.4, self.number, "Failover")

        # naming it; the lease
        sh.title("FAILOVER", S("name-1") + 0.15)
        if phase2:
            late = sh.hide(S("where-1"))
            renew = (t - S("how-1")) % 1.2 < 0.15 and not main_dead
            left = 1.0 if not main_dead else max(0.0, 1 - (t - self.crash) / 2.0)
            lx, ly2 = MAIN[0], MAIN[1] - 130
            sh.ink(rect(lx - 100, ly2 - 16, 200, 32, 6), GRAPHITE, 3, S("how-1") + 0.4, 0.3, late, double=False)
            sh.fill(rect(lx - 98, ly2 - 14, 196 * left, 28, 5), PEN if left > 0.2 else ACCENT, S("how-1") + 0.6,
                    alpha=late * (1.0 if not renew else 0.6))
            sh.label("LEASE", lx, ly2 - 36, S("how-1") + 0.6, 24, alpha=late)
            if self.blip2[0] <= t < self.blip2[1]:
                sh.note("LEASE STILL VALID: WAIT", STBY[0], STBY[1] - 130, None, 24, "middle")
            if self.crash + 2.0 <= t:
                sh.note("LEASE EXPIRED: TAKE OVER", STBY[0], STBY[1] - 130, self.crash + 2.0, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("SIMPLE: 2 MAINS", ACCENT), ("  VS  ", GRAPHITE), ("LEASE: 1 MAIN", PEN)], 1050, 880, 40, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.checklist((("THE MAIN GOING DOWN MUST NOT TAKE YOU DOWN", True), ("PRACTISE THE SWITCH", True)),
                     560, 820, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Failover)
