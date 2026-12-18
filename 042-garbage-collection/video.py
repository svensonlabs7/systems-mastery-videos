"""Skill 42 · Garbage Collection — "Cleanup turned off". Things your app points to stay; a thing nothing points to is
freed at once; loops that only point at each other pile up while the sweep is off, until one sweep frees them all,
pausing longer the more long-lived data it walks. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ROOT = (140, 420, 200, 100)
FLOOR = (460, 300, 920, 540)
LIVE = [(560 + i * 170, 420) for i in range(5)]
LOOPS = [(520 + (k % 8) * 104, 540 + (k // 8) * 80) for k in range(24)]
BAR = (1520, 340, 70, 460)


def loop_pair(sh, x, y, alpha=1.0, col=ACCENT):
    for cx in (x, x + 50):
        sh.fill(circle(cx, y, 15), WHITE, alpha=alpha)
        sh.ink(circle(cx, y, 15), GRAPHITE, 3, alpha=alpha, double=False)
    sh.ink(parse(f"M{x + 12} {y - 10} Q{x + 25} {y - 30} {x + 38} {y - 10}"), col, 3, alpha=alpha, double=False)
    sh.ink(parse(f"M{x + 38} {y + 10} Q{x + 25} {y + 30} {x + 12} {y + 10}"), col, 3, alpha=alpha, double=False)


class GarbageCollection(Video):
    start_cam = (960, 560, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.cut = S("cause-1") + 0.8
        self.spawn = [S("hook-2") + 0.2 + k * 0.32 for k in range(len(LOOPS))]
        self.sweep = (S("how-1") + 1.0, S("how-1") + 2.8)

    def swept(self, x, t):
        a, b = self.sweep
        broom = FLOOR[0] + FLOOR[2] * prog(t, a, b - a)
        return t >= a and x < broom

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app, and the memory it points into
        x, y, w, h = ROOT
        sh.fill(rect(x, y, w, h, 12), WHITE, -2)
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
        sh.label("YOUR APP", x + w / 2, y + h / 2 + 8, -2, 28, bold=1.0)
        fx, fy, fw, fh = FLOOR
        sh.board(fx, fy, fw, fh, -2, "MEMORY")
        for i, (ox, oy) in enumerate(LIVE):
            gone = i == 2 and t >= self.cut
            if gone:
                a = 1 - prog(t, self.cut, 0.3)
                if a > 0:
                    sh.fill(circle(ox, oy, 22), MK1, alpha=a)
                continue
            sh.fill(circle(ox, oy, 22), MK1, -2)
            sh.ink(circle(ox, oy, 22), GRAPHITE, 4, -2, double=False)
            sh.ink(parse(f"M{x + w} {y + h / 2} Q{(x + w + ox) / 2} {oy - 90} {ox - 22} {oy - 4}"), PEN, 2.5, -2,
                   double=False)
        if self.cut - 0.4 <= t < self.cut + 0.3:
            sh.cross(LIVE[2][0], LIVE[2][1] - 60, self.cut - 0.4, ACCENT, 0.7)
        sh.note("NOTHING POINTS HERE: FREED AT ONCE", LIVE[2][0], LIVE[2][1] - 50, self.cut + 0.2, 22, "middle",
                sh.hide(S("cause-1") + 4.5))

        # loops that only point at each other pile up while the sweep is off
        n = 0
        for (lx, ly), s in zip(LOOPS, self.spawn):
            if t < s or self.swept(lx, t):
                continue
            n += 1
            loop_pair(sh, lx, ly, sh.show(s, 0.2))
        sweeping = self.sweep[0] <= t < self.sweep[1]
        if sweeping:
            bx = fx + fw * prog(t, *self.sweep[:1], self.sweep[1] - self.sweep[0])
            sh.ink(lines((bx, fy + 70, bx, fy + fh - 20)), PEN, 8, double=False)
        sh.note("ONLY POINT AT EACH OTHER", LOOPS[0][0] + 25, LOOPS[0][1] - 40, S("cause-1") + 4.4, 22, "start",
                sh.hide(S("how-1")))
        on = t >= S("how-1") + 0.6
        sh.text([("SWEEP: ON" if on else "SWEEP: OFF", PEN if on else ACCENT)], fx + fw - 30, fy + 34, 26, "end",
                at=S("hook-1") + 1.6, bold=1.0, alpha=1.0)

        # memory in use
        bx, by, bw, bh = BAR
        mb = 0.1 + 8 * n
        sh.ink(rect(bx, by, bw, bh, 8), GRAPHITE, 4, -2, double=False)
        fill = bh * min(1, mb / 200)
        if fill > 1:
            sh.fill(rect(bx + 4, by + bh - fill, bw - 8, fill - 4, 6), ACCENT if n > 6 else PEN, alpha=0.8)
        sh.label("IN USE", bx + bw / 2, by + bh + 36, -2, 24)
        sh.text(f"{mb:.0f} MB" if mb >= 1 else "0.1 MB", bx + bw / 2, by - 20, 28, "middle", alpha=1.0, bold=1.0)
        sh.title_block(S("cause-1") + 0.4, self.number, "Garbage collection")

        # naming it; the pause grows with what the sweep has to walk
        sh.title("GARBAGE COLLECTION", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        for i, (heap, ms) in enumerate((("100K", 7), ("1M", 13), ("3M", 27))):
            yy = 580 + i * 70
            at = S("how-2") + 1.2 + i * 0.6
            sh.note(f"{heap} THINGS ALIVE", fx + 60, yy + 8, at, 24, alpha=late)
            sh.ink(lines((fx + 330, yy, fx + 330 + ms * 11, yy)), ACCENT, 18, at + 0.2, 0.4, late, double=False)
            sh.note(f"{ms} ms PAUSE", fx + 350 + ms * 11, yy + 8, at + 0.5, 24, alpha=late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("190 MB", ACCENT), ("  TO  ", GRAPHITE), ("0.1 MB", PEN)], fx + 60, 600, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("ONE SWEEP, IN OUR TEST", fx + 64, 650, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("LEAVE IT ON", True), ("CLOSE FILES YOURSELF", True), ("TUNE ONLY AFTER MEASURING", True)),
                     560, 600, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, GarbageCollection)
