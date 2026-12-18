"""Skill 53 · Canary Releases — "Everyone saw the bug". An update shipped to all twenty servers fails everyone until
the rollback; sent to one server first and compared with the other nineteen at the same moment, it is caught and
rolled back while only that slice saw it. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

COLS, ROWS = 10, 2
GX, GY, CW, CH, DX, DY = 560, 320, 90, 110, 110, 140
CHART = (560, 660, 1140, 200)


class CanaryReleases(Video):
    start_cam = (1100, 480, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.ship, self.bad, self.roll = S("hook-1") + 0.6, S("hook-2") + 0.4, S("cause-1") + 2.8
        self.canary = S("name-2") + 1.4
        self.caught, self.back = S("how-2") + 0.6, S("how-2") + 1.0
        self.widen = S("how-2") + 4.0

    def version(self, i, t):
        """'old', 'bad' or 'good' for server i at time t."""
        S = self.S
        if t < S("name-1"):
            return "bad" if self.ship + i * 0.04 <= t < self.roll else "old"
        if i == 0 and self.canary <= t < self.back:
            return "bad"
        if t >= self.widen + i * 0.05:
            return "good"
        return "old"

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # twenty servers, each showing which version it runs
        bad_n = 0
        for i in range(COLS * ROWS):
            x, y = GX + (i % COLS) * DX, GY + (i // COLS) * DY
            v = self.version(i, t)
            bad_n += v == "bad"
            col = ACCENT if v == "bad" else PEN if v == "good" else GRAPHITE
            sh.server(x, y, -2, None, CW, CH, lights=(col,) * 3)
            if i == 0 and t >= S("name-2"):
                sh.ink(rect(x - 12, y - 12, CW + 24, CH + 24, 10), ACCENT, 4, S("name-2") + 0.6, 0.4,
                       sh.hide(S("where-1")), double=False)
        sh.note("CANARY: 5%", GX + CW / 2, GY - 40, S("name-2") + 0.8, 26, "middle", sh.hide(S("where-1")))

        # the error chart: canary vs everyone else, at the same moment
        cx, cy, cw, ch = CHART
        ca = sh.hide(S("where-1"))
        sh.ink(lines((cx, cy, cx, cy + ch), (cx, cy + ch, cx + cw, cy + ch)), GRAPHITE, 4, -2, alpha=ca)
        sh.label("FAILED REQUESTS", cx + 140, cy - 16, -2, 22, alpha=ca)
        if t < S("name-1"):
            fails = 0 if t < self.bad else int(1178 * clamp((t - self.bad) / (self.roll - self.bad)))
            sh.text([(f"FAILED: {fails:,}", ACCENT if fails else GRAPHITE)], cx + cw / 2, cy + ch / 2 + 10, 40,
                    "middle", alpha=1.0, bold=1.2)
        elif t >= S("how-1"):
            u = clamp((t - S("how-1")) / (self.caught - S("how-1")))
            for k, (label, col, top) in enumerate((("THE OTHER 95%", GRAPHITE, 0.15), ("CANARY", ACCENT, 0.75))):
                h = ch * top * (u if k == 1 else 1)
                bx = cx + 220 + k * 360
                sh.fill(rect(bx, cy + ch - h, 120, h, 4), col, alpha=0.75 * ca)
                sh.label(label, bx + 60, cy + ch + 34, None, 22, col=col, alpha=ca)
        sh.stamp("EVERYONE SAW IT", GX + 5 * DX, GY - 50, self.bad + 0.6, ACCENT, 26, alpha=sh.hide(self.roll))
        sh.note("ROLLED BACK, TOO LATE", GX + 5 * DX, GY - 50, self.roll + 0.2, 26, "middle",
                sh.hide(S("name-1")) * sh.show(self.roll + 0.2) if t >= self.roll + 0.2 else 0)
        sh.title_block(S("cause-1") + 0.4, self.number, "Canary releases")

        # naming it; compare with the others now, not with yesterday; roll back, or widen
        sh.title("CANARY RELEASES", S("name-1") + 0.15)
        sh.note("COMPARED AT THE SAME MOMENT, NOT WITH YESTERDAY", cx + cw / 2, cy - 50, S("how-1") + 0.8, 22,
                "middle", sh.hide(S("how-2")))
        sh.stamp("ROLLED BACK: ONLY 5% SAW IT", cx + cw / 2, cy - 50, self.back, PEN, 22, rot=-4,
                 alpha=sh.hide(self.widen))
        sh.note("LOOKS GOOD: WIDEN TO EVERYONE", cx + cw / 2, cy - 50, self.widen, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("~1,200", ACCENT), ("  VS  ", GRAPHITE), ("8", PEN)], 120, 500, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("FAILED REQUESTS, IN OUR TEST", 124, 550, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("ENOUGH TRAFFIC TO COMPARE IN MINUTES", True), ("A FEW USERS A DAY: WEEKS. TEST WELL", False)),
                     560, 680, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, CanaryReleases)
