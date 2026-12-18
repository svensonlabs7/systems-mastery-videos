"""Skill 107 · Build Caching — "Fast, and still broken". The cache keyed on a file's date and size, so a changed file
with the same date and size got last week's output; a key made from a fingerprint of the contents (and tool versions
and settings) changes with any change. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SRC = (140, 360, 560, 300)
CACHE = (1220, 360, 560, 300)
KEY = (760, 470)


class BuildCache(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.fix = S("hook-1") + 0.6
        self.fp = S("how-1") + 3.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the source file
        x, y, w, h = SRC
        sh.board(x, y, w, h, -2, "app.py")
        ver = "v2 (BUG FIXED)" if t >= self.fix else "v1 (BUG)"
        sh.text([("version = " + ver, PEN if t >= self.fix else ACCENT)], x + 30, y + 120, 36, alpha=1.0, bold=0.9)
        sh.note("DATE: OCT 3 · SIZE: 2 KB", x + 30, y + 200, -2, 30)

        # the cache
        cx, cy, cw, ch = CACHE
        sh.board(cx, cy, cw, ch, -2, "BUILD CACHE")
        sh.text("SAVED OUTPUT: v1", cx + 30, cy + 120, 36, alpha=1.0, bold=0.8)
        if t >= S("cause-1") or phase2:
            label = "KEY: FINGERPRINT 9f3e" if phase2 and t >= self.fp else "KEY: OCT 3 + 2 KB"
            sh.text([(label, PEN if "FINGER" in label else GRAPHITE)], cx + 30, cy + 190, 30, alpha=1.0, bold=0.8)

        # the key check between them
        kx, ky = KEY
        sh.arrow(lines((x + w + 20, ky, cx - 20, ky)), -2, 0.4, GRAPHITE, 4)
        if not phase2:
            if t >= self.fix + 1.0:
                sh.text([("SAME DATE + SIZE: REUSE", ACCENT)], (x + w + cx) / 2, ky - 30, 32, "middle",
                        at=self.fix + 1.0, bold=1.0)
            sh.stamp("RAN v1 · BUG STILL THERE", 960, 760, S("hook-2") + 0.4, ACCENT, 34, alpha=sh.hide(S("name-1")))
        else:
            if t >= self.fp:
                sh.text([("CONTENTS CHANGED: REBUILD", PEN)], (x + w + cx) / 2, ky - 30, 32, "middle", at=self.fp,
                        bold=1.0)
                sh.stamp("RAN v2", 960, 760, self.fp + 1.0, PEN, 36, rot=-4, alpha=sh.hide(S("how-2")))
            sh.note("FINGERPRINT = CODE + TOOL VERSIONS + SETTINGS", 960, 700, S("how-1") + 1.4, 30, "middle",
                    sh.hide(S("how-2")))
            sh.note("NO SECRETS IN A CACHE · NO WRITES FROM UNTRUSTED JOBS", 960, 760, S("how-2") + 0.6, 30, "middle",
                    sh.hide(S("payoff-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Build caching")
        sh.title("BUILD CACHING", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("DATE KEY: RAN v1", ACCENT), ("  ·  ", GRAPHITE), ("CONTENT KEY: RAN v2", PEN)], 960, 760, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.checklist((("BUILDS SLOW ENOUGH TO WAIT ON", True), ("STILL WORKS FROM AN EMPTY CACHE", True)),
                     680, 700, S("where-1") + 0.2, E("where-2") - S("where-1"), 60, 32)


if __name__ == "__main__":
    run(__file__, BuildCache)
