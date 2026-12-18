"""Skill 21 · Cron Jobs — "The lost points". A five-minute job that takes twelve overlaps itself three deep and loses
updates; a lock makes later runs skip while one is going, schedules run in UTC, and a missing run raises an alert.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

AX_Y, X0, X1 = 760, 300, 1700                 # the timeline: one tick every five minutes
TICK, RUN = 140, 336                          # five minutes, and one run's twelve minutes, in pixels
TICKS = [X0 + TICK * i for i in range(8)]
ROW = lambda r: AX_Y - 50 - r * 54           # noqa: E731
DST = (1250, 250, 560, 230)


def lanes(starts):
    """Rows for overlapping runs: each run takes the lowest row that is free when it starts."""
    ends, rows = [], []
    for s in starts:
        r = next((i for i, e in enumerate(ends) if e <= s), len(ends))
        if r < len(ends):
            ends[r] = s + RUN
        else:
            ends.append(s + RUN)
        rows.append(r)
    return rows


def locked(starts):
    """With the lock: a tick that finds a run still going is skipped."""
    ran, busy_until = [], -1
    for s in starts:
        if s >= busy_until:
            ran.append(s)
            busy_until = s + RUN
    return ran


assert lanes(TICKS) == [0, 1, 2, 0, 1, 2, 0, 1] and len(locked(TICKS)) == 3


class CronJobs(Video):
    start_cam = (760, 640, 1.6)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("cause-1"), 1.0)
        self.a = (S("hook-1") + 0.6, E("cause-2"))
        self.b = (S("how-1") + 0.6, S("how-1") + 6.0)
        self.rows = lanes(TICKS)
        self.ran = locked(TICKS)

    def head(self, phase, t):
        t0, t1 = phase
        return X0 + (X1 + 40 - X0) * prog(t, t0, t1 - t0)

    def bar(self, sh, s, row, ph, col, alpha):
        if ph <= s:
            return
        e = min(ph, s + RUN)
        r = rect(s, ROW(row) - 18, e - s, 36, 6)
        sh.fill(r, col, alpha=alpha * 0.85)
        sh.ink(r, GRAPHITE, 3, alpha=alpha, double=False)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the timeline, a tick every five minutes
        sh.ink(lines((X0 - 30, AX_Y, X1 + 40, AX_Y)), GRAPHITE, 5, -2)
        for i, x in enumerate(TICKS):
            sh.ink(lines((x, AX_Y - 10, x, AX_Y + 10)), GRAPHITE, 4, -2, double=False)
            sh.note(f":{i * 5:02d}", x, AX_Y + 44, -2, 24, "middle")
        sh.note("A RUN EVERY 5 MINUTES", (X0 + X1) / 2, AX_Y + 90, -2, 26, "middle")

        # without a lock: each run takes 12 minutes, so they pile up three deep
        fa = sh.hide(S("name-2"))
        ph = self.head(self.a, t)
        for s, r in zip(TICKS, self.rows):
            self.bar(sh, s, r, ph, ACCENT if r > 0 else MK1, fa)
        if self.a[0] <= t < S("name-2"):
            sh.ink(lines((ph, AX_Y - 220, ph, AX_Y)), PEN, 3, alpha=fa, double=False)
        sh.dimension(TICKS[0], TICKS[0] + RUN, AX_Y + 135, "ONE RUN: 12 MIN", S("cause-1") + 0.4, fa)
        sh.note("3 AT ONCE", TICKS[2] + 60, ROW(2) - 40, S("cause-2") + 0.3, 28, alpha=fa)
        sh.text([("UPDATES KEPT: 3 OF 8", ACCENT)], 1500, 440, 30, "middle", at=S("cause-2") + 1.6, alpha=fa,
                bold=0.9)
        sh.title_block(S("cause-1") + 0.4, self.number, "Cron jobs")

        # naming it; then with a lock, a tick that finds a run going is skipped
        sh.title("CRON JOBS", S("name-1") + 0.15)
        fb = sh.hide(S("where-1"))
        ph = self.head(self.b, t)
        for s in TICKS:
            if s in self.ran:
                self.bar(sh, s, 0, ph, MK1, fb)
                if s < ph < s + RUN:
                    lx, ly = min(ph, s + RUN) - 22, ROW(0) - 44
                    sh.ink(arc(lx, ly - 10, 10, 180, 180), ACCENT, 4, double=False, alpha=fb)
                    sh.fill(rect(lx - 14, ly - 10, 28, 24, 4), ACCENT, alpha=fb)
            elif ph > s:
                sh.dotted(rect(s - 30, ROW(1) - 18, 60, 36, 6), alpha=fb)
                sh.note("SKIP", s, ROW(1) - 34, None, 20, "middle", fb)
        if self.b[0] <= t < S("where-1"):
            sh.ink(lines((ph, AX_Y - 220, ph, AX_Y)), PEN, 3, alpha=fb, double=False)
        sh.text([("UPDATES KEPT: 3 OF 3", PEN)], 1500, 440, 30, "middle", at=self.b[1], alpha=fb, bold=0.9)

        # schedule in UTC; alert when a run is missing
        x, y, w, h = DST
        dst = sh.hide(S("payoff-1"))
        at = S("how-2") + 0.4
        sh.board(x, y, w, h, at, "DAYLIGHT SAVING", dst)
        sh.text([("LOCAL 02:30, MARCH 8: NEVER", ACCENT)], x + 30, y + 100, 24, at=at + 0.6, alpha=dst, bold=0.6)
        sh.text([("LOCAL 01:30, NOV 1: TWICE", ACCENT)], x + 30, y + 140, 24, at=at + 1.2, alpha=dst, bold=0.6)
        sh.text([("06:30 UTC: ONCE, EVERY DAY", PEN)], x + 30, y + 180, 24, at=at + 2.0, alpha=dst, bold=0.8)
        sh.stamp("ALERT: DIDN'T RUN", 740, 470, S("how-2") + 5.0, PEN, 24, rot=-5, alpha=dst)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5 OF 8 LOST", ACCENT), ("  VS  ", GRAPHITE), ("NONE", PEN)], 120, 330, 52,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("NO LOCK VS LOCK, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("NO NATURAL TRIGGER: CLEANUPS, REPORTS", True), ("AN EVENT MARKS THE MOMENT: USE IT", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, CronJobs)
