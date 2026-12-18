"""Skill 99 · HTTP/2 & HTTP/3 — "One lost piece, three frozen photos". Under HTTP/2 three photos share one ordered
pipe, so one lost piece holds back all of them until it is resent; HTTP/3 gives each its own lane, and only the photo
the piece belongs to waits. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

COLS = (PEN, MK3, ACCENT_DARK)
X0, X1 = 360, 1300
PHOTOS = [(1500 + i * 120, 520) for i in range(3)]


class Http23(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        self.a = S("hook-1") + 0.8
        self.b = S("how-1") + 1.4

    def photos(self, sh, done_at, alpha):
        for i, (px, py) in enumerate(PHOTOS):
            done = sh.t >= done_at[i]
            r = rect(px - 50, py - 40, 100, 80, 6)
            sh.fill(r, COLS[i] if done else WHITE, alpha=alpha * (0.45 if done else 1))
            sh.ink(r, GRAPHITE, 3, alpha=alpha, double=False)
            if done:
                sh.check(px, py, done_at[i], PEN, 0.8, alpha)
            else:
                sh.note("…", px, py + 8, None, 34, "middle", alpha)
        sh.label("3 PHOTOS", 1620, 600, None, 24, alpha=alpha)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # phase one: one ordered pipe; a lost piece blocks everything behind it
        early = sh.hide(S("how-1"))
        sh.ink(lines((X0, 490, X1, 490), (X0, 550, X1, 550)), GRAPHITE, 4, -2, alpha=early, double=False)
        sh.label("HTTP/2: ONE ORDERED PIPE", (X0 + X1) / 2, 450, -2, 26, alpha=early)
        lost_at = self.a + 0.9
        resent = S("cause-1") + 3.0
        for k in range(12):
            s = self.a + k * 0.25
            i = k % 3
            lane = Lane((X0, 520), (X1 - 40, 520))
            if k == 3:
                p = prog(t, s, 0.5)
                if 0 < p < 1:
                    px, py = lane.at(lane.len * 0.5 * p)
                    sh.fill(rect(px - 20, py - 20 + 60 * p, 40, 40, 5), COLS[i], alpha=early * (1 - p))
                sh.travel(lane, resent, 1.0, "ticket", size=0.9, col=COLS[i])
                continue
            stop = 0.75 if k > 3 and t < resent + 1.0 else 1.0
            p = prog(t, s, 1.0)
            if 0 < p < 1 or (stop < 1 and p >= stop):
                d = lane.len * min(p, stop - (k - 4) * 0.05 if k > 3 and stop < 1 else p)
                px, py = lane.at(d)
                sh.fill(rect(px - 20, py - 20, 40, 40, 5), COLS[i], alpha=early)
        if t < S("how-1"):
            self.photos(sh, [resent + 1.0, resent + 1.2, resent + 1.4], early)
        sh.note("LOST PIECE", (X0 + X1) / 2 - 120, 640, lost_at, 26, "middle", early)
        sh.note("EVERYTHING BEHIND IT WAITS", (X0 + X1) / 2 + 140, 400, S("cause-1") + 0.4, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "HTTP/2 & 3")
        sh.title("HTTP/2 & HTTP/3", S("name-1") + 0.15)

        # phase two: three independent lanes; only the lost piece's photo waits
        late = sh.hide(S("where-1"))
        if phase2:
            sh.label("HTTP/3: A LANE EACH", (X0 + X1) / 2, 360, S("how-1") + 0.4, 26, alpha=late)
            for i in range(3):
                y = 420 + i * 100
                sh.ink(lines((X0, y - 26, X1, y - 26), (X0, y + 26, X1, y + 26)), GRAPHITE, 3, S("how-1") + 0.6, 0.4,
                       late, double=False)
                lane = Lane((X0, y), (X1 - 40, y))
                for k in range(4):
                    s = self.b + k * 0.3
                    if i == 0 and k == 1:
                        p = prog(t, s, 0.5)
                        if 0 < p < 1:
                            px, py = lane.at(lane.len * 0.5 * p)
                            sh.fill(rect(px - 20, py - 20 + 40 * p, 40, 40, 5), COLS[i], alpha=late * (1 - p))
                        sh.travel(lane, self.b + 3.0, 1.0, "ticket", size=0.9, col=COLS[i])
                        continue
                    sh.travel(lane, s, 1.0, "ticket", size=0.9, col=COLS[i])
            self.photos(sh, [self.b + 4.0, self.b + 2.2, self.b + 2.4], late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("HTTP/2: ALL 3 HELD", ACCENT), ("  ·  ", GRAPHITE), ("HTTP/3: ONLY 1", PEN)], 960, 820, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.checklist((("USUALLY SWITCHED ON BY YOUR HOST OR CDN", True), ("KEEP HTTP/2 AS A FALLBACK", True)),
                     420, 760, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Http23)
