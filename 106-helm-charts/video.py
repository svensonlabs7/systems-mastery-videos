"""Skill 106 · Helm Charts — "Two spaces too far left". A labels block pasted two spaces short detaches in YAML, so
the deployed app has no labels and gets no traffic; rendering and checking the templates locally catches the
misplaced block before install. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CODE = (160, 320, 760, 420)
RESULT = (1060, 320, 700, 420)
LINES = (("metadata:", 0), ("  name: shop", 1), ("  labels:", 1), ("    app: shop", 2), ("    tier: web", 2))


class Helm(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.shift = S("cause-1") + 2.0
        self.rendered = S("how-1") + 2.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = CODE
        sh.board(x, y, w, h, -2, "TEMPLATE (YAML)")
        bad = (S("hook-1") + 3.0 <= t)
        shift = 1 if (bad and t < S("how-1")) else 0
        slide = 0 if not bad else (1 if t >= self.shift or t < S("cause-1") else prog(t, S("cause-1"), 2.0))
        for i, (line, indent) in enumerate(LINES):
            off = 0
            if i >= 3 and t < S("how-2"):
                off = -36 * (slide if t < S("how-1") else 1) if bad else 0
            col = ACCENT if (i >= 3 and off < 0) else GRAPHITE
            sh.text([(line.strip(), col)], x + 40 + indent * 36 + off, y + 110 + i * 54, 32, alpha=1.0, bold=0.8)
            sh.dotted(lines((x + 40 + indent * 36 - 6, y + 82 + i * 54, x + 40 + indent * 36 - 6, y + 120 + i * 54)),
                      MK2, 2, -2)
        if bad and t < S("how-2"):
            sh.note("2 SPACES SHORT", x + w - 40, y + 110 + 3.5 * 54, S("cause-1") + 2.4, 26, "end")

        # what the cluster got
        rx, ry, rw, rh = RESULT
        sh.board(rx, ry, rw, rh, -2, "WHAT THE CLUSTER GOT")
        ok = not bad or t >= S("how-2")
        sh.text([("labels: " + ("app=shop, tier=web" if ok else "(NONE)"), PEN if ok else ACCENT)], rx + 40, ry + 120,
                34, alpha=1.0, bold=1.0)
        sh.text([("traffic: " + ("YES" if ok else "NONE"), PEN if ok else ACCENT)], rx + 40, ry + 190, 34, alpha=1.0,
                bold=1.0)
        if bad and t < S("how-1"):
            sh.stamp("DEPLOY: \"SUCCESS\"", rx + rw / 2, ry + rh - 70, S("hook-2") + 0.6, ACCENT, 26)
        sh.title_block(S("cause-1") + 0.4, self.number, "Helm charts")
        sh.title("HELM CHARTS", S("name-1") + 0.15)

        # render and check before install
        if t >= self.rendered:
            late = sh.hide(S("payoff-1"))
            sh.stamp("RENDER + LINT: labels EMPTY, STOP", x + w / 2, y + h + 70, self.rendered, PEN, 28, rot=-3,
                     alpha=late * sh.hide(S("how-2") + 0.4))
            sh.note("SETTINGS PER ENVIRONMENT IN A FILE · NO SECRETS", 960, y + h + 130, S("how-2") + 1.0, 24,
                    "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("CORRECT: LABELS", PEN), ("  ·  ", GRAPHITE), ("2 SPACES SHORT: EMPTY", ACCENT)], 960, y + h + 80, 36,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("SAME APP, SEVERAL K8S ENVIRONMENTS", True), ("NO KUBERNETES: NO HELM", False)),
                     x, y + h + 50, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Helm)
