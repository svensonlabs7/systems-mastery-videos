"""Skill 62 · Alerts — "Eighteen pages, then silence". Paging every failed job trains you to mute the phone, and a
dead app produces no failures to page on; page on three failures in a row, and on a missing heartbeat.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

TL_X0, TL_X1, TL_Y = 160, 1260, 640           # the timeline of jobs
N = 34
FAILS = {3, 7, 11, 12, 16, 19, 22, 23, 26, 29}
DEAD = 30                                     # the app stops after this job
BEAT_Y = 760


def xpos(i):
    return TL_X0 + (TL_X1 - TL_X0) * i / (N - 1)


class Alerts(Video):
    start_cam = (1100, 520, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.a = (S("hook-1") + 0.4, S("hook-2") + 2.2)
        self.b = (S("how-1") + 0.4, S("how-2") + 4.6)

    def screen_for(self, pages, muted):
        def screen(sh, x, y):
            if muted:
                sh.text([("MUTED", ACCENT)], x + 120, y + 250, 30, "middle", bold=1.2)
            elif pages:
                card = rect(x + 12, y + 178, 216, 98, 16)
                sh.fill(card, WHITE)
                sh.ink(card, GRAPHITE, 3, double=False)
                sh.fill(circle(x + 34, y + 204, 8), ACCENT)
                sh.text("ALERT" if isinstance(pages, str) else f"ALERTS: {pages}", x + 50, y + 205, 17)
                sh.text(pages if isinstance(pages, str) else "JOB FAILED", x + 26, y + 242, 18, bold=0.6)
        return screen

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        t0, t1 = self.b if phase2 else self.a
        k = int(clamp((t - t0) / (t1 - t0)) * N) if t >= t0 else 0

        # the timeline: each job a tick, failures orange; after the app dies, nothing at all
        sh.ink(lines((TL_X0 - 20, TL_Y, TL_X1 + 20, TL_Y)), GRAPHITE, 3, -2, double=False)
        sh.label("JOBS OVER TWO WEEKS", (TL_X0 + TL_X1) / 2, TL_Y + 60, -2, 22)
        pages = 0
        for i in range(min(k, N)):
            if i > DEAD:
                continue
            fail = i in FAILS
            sh.dot(xpos(i), TL_Y, 9 if fail else 6, ACCENT if fail else MK3)
            if not phase2 and fail:
                pages += 1
        if k > DEAD + 1:
            sh.ink(lines((xpos(DEAD) + 20, TL_Y - 40, xpos(DEAD) + 20, TL_Y + 40)), ACCENT, 4, double=False)
            sh.note("APP DIES: NO MORE JOBS", xpos(DEAD) + 30, TL_Y - 54, None, 22, "middle")

        # phase two: three in a row, and the heartbeat line under the timeline
        page2 = None
        if phase2:
            sh.ink(loop((xpos(22) + xpos(23)) / 2, TL_Y, 60, 26, grow=0.05), PEN, 4, S("how-1") + 2.2, 0.4,
                   sh.hide(S("where-1")), double=False)
            sh.note("2 IN A ROW: NOT YET", (xpos(22) + xpos(23)) / 2, TL_Y - 50, S("how-1") + 2.4, 20, "middle",
                    sh.hide(S("how-2")))
            if t >= S("how-2"):
                for i in range(min(k, DEAD + 1)):
                    sh.ink(lines((xpos(i), BEAT_Y - 10, xpos(i), BEAT_Y + 10)), PEN, 3, double=False)
                sh.label("HEARTBEAT", TL_X0 - 70, BEAT_Y + 8, S("how-2"), 20, col=PEN)
                if k > DEAD + 3:
                    sh.ink(rect(xpos(DEAD) + 10, BEAT_Y - 24, xpos(DEAD + 3) - xpos(DEAD), 48, 6), ACCENT, 4,
                           double=False)
                    sh.note("SILENT 5 MIN", xpos(DEAD + 2), BEAT_Y + 60, None, 22, "middle")
                    page2 = "NO HEARTBEAT"

        # the phone
        muted = not phase2 and t >= S("hook-2") + 0.6
        sh.phone("9:41", "", "", screen=self.screen_for(page2 if phase2 else pages, muted and not phase2))
        sh.title_block(S("cause-1") + 0.4, self.number, "Alerts")
        sh.note("A DEAD APP FAILS NOTHING", 1650, 640, S("cause-1") + 2.8, 24, "middle", sh.hide(S("name-1")))

        # naming it
        sh.title("ALERTS", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("18 FALSE", ACCENT), ("  VS  ", GRAPHITE), ("0, DEAD APP IN 5 MIN", PEN)], 160, 880, 36,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.note("EVERY FAILURE VS BETTER RULES, IN OUR SIMULATION", 164, 916, S("payoff-1") + 1.0, 20, alpha=fade)
        sh.checklist((("3 IN A ROW + NO HEARTBEAT", True), ("NOT URGENT: A DASHBOARD", True)),
                     160, 330, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Alerts)
