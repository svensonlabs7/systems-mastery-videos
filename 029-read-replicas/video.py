"""Skill 29 · Read Replicas — "The like count went down". Two read-only copies lag the main database by different
amounts; reads that bounce between them go back in time; a visitor kept on one copy never sees time reverse, and
reads that must be fresh go to the main one. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

MAIN = (1180, 270)
COPIES = ((900, 600, 0.3, "0.3 s"), (1500, 600, 2.4, "2.4 s"))   # x, y, lag, label
READER = (330, 640)
TO = [Lane((410, 680), (790, 680)), Lane(*Lane.quad((410, 700), (900, 960), (1390, 690)))]
TO_MAIN = Lane((400, 600), (1060, 330))
RATE = 3.0                                    # likes a second


class ReadReplicas(Video):
    start_cam = (1180, 480, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.t0 = S("hook-1") + 0.4
        self.reads = []
        t, k = S("hook-2") + 0.2, 0
        while t < S("where-1"):
            sticky = t >= S("how-1") + 0.4
            if not (S("how-2") + 1.6 <= t < S("how-2") + 3.4):
                self.reads.append((t, 0 if sticky else k % 2))
            t, k = t + 0.8, k + 1
        self.mine = S("how-2") + 1.6

    def likes(self, t, lag=0.0):
        return 12 + int(max(0.0, t - lag - self.t0) * RATE)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the main database, its copies, and how far behind each one is
        sh.db(*MAIN, -2, "MAIN DATABASE", rx=120, h=150, hero=True)
        sh.text(f"LIKES: {self.likes(t)}", MAIN[0], MAIN[1] + 100, 30, "middle", bold=1.0, alpha=1.0)
        for i, (x, y, lag, label) in enumerate(COPIES):
            sh.db(x, y, -2, f"COPY {i + 1}", rx=100, h=130)
            sh.text(f"LIKES: {self.likes(t, lag)}", x, y + 86, 26, "middle", bold=0.8, alpha=1.0)
            sh.dotted(lines((MAIN[0] + (-90 if x < MAIN[0] else 90), MAIN[1] + 150, x, y - 20)), at=-2)
            sh.note(f"{label} BEHIND", (MAIN[0] + x) / 2 + (-90 if x < MAIN[0] else 90), (MAIN[1] + 150 + y) / 2,
                    S("cause-1") + 0.6 + i * 0.6, 26, "middle")

        # the visitor's reads, and what they saw
        sh.person(*READER, -2, "YOU", size=0.9)
        for i, lane in enumerate(TO):
            sh.dotted(lane.path(), at=-2, alpha=sh.hide(S("how-1") + 0.4) if i == 1 else 1.0)
        seen = []
        for s, c in self.reads:
            sh.travel(TO[c], s, 0.3, "dot", PEN, size=0.7)
            sh.travel(TO[c], s + 0.3, 0.3, "ticket", reverse=True)
            if t >= s + 0.6:
                seen.append((self.likes(s + 0.3, COPIES[c][2]), s))
        if t >= self.mine + 1.6:
            seen.append((self.likes(self.mine + 1.0), self.mine + 1.0))
        seen.sort(key=lambda v: v[1])
        runs, prev = [], None
        for v, _ in seen[-8:]:
            runs += [(str(v), ACCENT if prev is not None and v < prev else PEN), ("  ", GRAPHITE)]
            prev = v
        if runs:
            sh.text([("SEEN:  ", GRAPHITE)] + runs, 100, 470, 26, alpha=sh.hide(S("payoff-1")), bold=0.8)
        sh.title_block(S("cause-1") + 0.4, self.number, "Read replicas")

        # naming it; then one copy per visitor, and fresh reads from the main database
        sh.title("READ REPLICAS", S("name-1") + 0.15)
        sh.note("WRITES: MAIN ONLY", MAIN[0], MAIN[1] - 40, S("name-2") + 1.6, 26, "middle", sh.hide(S("how-1")))
        sh.ink(loop(TO[0].pts[0][0] + 190, 680, 210, 30, grow=0.05), ACCENT, 5, S("how-1") + 0.6, 0.4,
               sh.hide(S("how-2")), double=False)
        sh.note("ALWAYS COPY 1", 600, 760, S("how-1") + 0.8, 26, "middle", sh.hide(S("payoff-1")))
        sh.dotted(TO_MAIN.path(), PEN, 4, self.mine - 0.4, 0.4, sh.hide(S("where-1")))
        sh.travel(TO_MAIN, self.mine, 0.5, "ticket", mark="MY POST", size=1.4)
        sh.travel(TO_MAIN, self.mine + 0.8, 0.5, "ticket", reverse=True, mark="FRESH", size=1.4)
        sh.note("MUST BE FRESH: ASK THE MAIN ONE", 1330, 240, self.mine + 0.4, 26, "start", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("20 OF 40", ACCENT), ("  VS  ", GRAPHITE), ("0", PEN)], 120, 330, 52, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("READS THAT WENT BACK IN TIME, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("READING IS THE BOTTLENECK", True), ("SLIGHTLY OLD DATA IS FINE", True),
                      ("FIRST: FASTER QUERIES, CACHING", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ReadReplicas)
