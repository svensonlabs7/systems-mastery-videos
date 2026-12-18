"""Skill 70 · JWT Rotation — "Signature: none needed". A forged pass names its own checking method ("none") and a
naive checker obeys; a strict checker pins the method and checks signature, audience and expiry; signing keys rotate
with an overlap so live passes keep working. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

PASS = (220, 330, 420, 300)
CHECK = (900, 420, 260, 170)
IN = Lane((660, 500), (890, 500))
KEYS_Y = 800


def keyshape(sh, x, y, label, col, alpha=1.0, k=2.0):
    sh.ink(circle(x - 26 * k, y, 16 * k), col, 6, alpha=alpha, double=False)
    sh.ink(lines((x - 10 * k, y, x + 36 * k, y), (x + 24 * k, y, x + 24 * k, y + 12 * k),
                 (x + 36 * k, y, x + 36 * k, y + 14 * k)), col, 6, alpha=alpha, double=False)
    sh.label(label, x + 4, y + 70, None, 28, col=col, alpha=alpha)


class Jwt(Video):
    start_cam = (700, 500, 1.15)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.forge = S("hook-2") + 0.6
        self.letin = S("hook-2") + 4.4
        self.refuse = S("how-1") + 1.4
        self.rot = S("how-2") + 1.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the forged pass
        x, y, w, h = PASS
        late_pass = sh.hide(S("how-2"))
        sh.board(x, y, w, h, -2, "A PASS (TOKEN)", late_pass)
        rows = (("WHO: ATTACKER", GRAPHITE), ("ROLE: ADMIN", ACCENT), ("CHECK WITH: NONE", ACCENT),
                ("SIGNATURE: (EMPTY)", ACCENT))
        for i, (r, col) in enumerate(rows):
            sh.text([(r, col)], x + 30, y + 100 + i * 46, 28, at=self.forge + i * 0.6, alpha=late_pass, bold=0.8)

        # the checker
        cx, cy, cw, ch = CHECK
        sh.fill(rect(cx, cy, cw, ch, 12), WHITE, -2)
        sh.ink(rect(cx, cy, cw, ch, 12), GRAPHITE, 5, -2)
        sh.label("YOUR APP'S", cx + cw / 2, cy + 60, -2, 26)
        sh.label("CHECKER", cx + cw / 2, cy + 100, -2, 26, bold=1.0)
        sh.dotted(IN.path(), at=-2, alpha=late_pass)
        sh.travel(IN, self.letin - 0.6, 0.6, "ticket", mark="PASS", size=1.3)
        sh.stamp("LET IN AS ADMIN", cx + cw / 2, cy + ch + 60, self.letin, ACCENT, 26, alpha=sh.hide(S("name-1")))
        sh.note("\"CHECK WITH: NONE\"? OKAY.", cx + cw / 2, cy - 40, S("cause-1") + 1.4, 24, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "JWT")

        # naming it; the strict checker
        sh.title("JSON WEB TOKENS", S("name-1") + 0.15)
        if t >= S("how-1"):
            sh.travel(IN, self.refuse - 0.6, 0.6, "ticket", mark="PASS", size=1.3)
            sh.stamp("REFUSED", cx + cw / 2, cy + ch + 60, self.refuse, PEN, 28, alpha=late_pass)
            rules = ("METHOD: OURS, NOT THE PASS'S", "SIGNATURE", "FOR US?", "NOT EXPIRED")
            for i, r in enumerate(rules):
                sh.check(cx + cw + 50, cy + 10 + i * 44, S("how-1") + 0.8 + i * 1.0, PEN, 0.6, late_pass)
                sh.note(r, cx + cw + 80, cy + 18 + i * 44, S("how-1") + 0.9 + i * 1.0, 22, alpha=late_pass)

        # key rotation with overlap
        late = sh.hide(S("where-1"))
        if t >= S("how-2"):
            sh.label("SIGNING KEYS OVER TIME", 910, KEYS_Y - 150, S("how-2"), 26, alpha=late)
            old_a = 1 - 0.7 * prog(t, self.rot + 3.6, 0.6)
            keyshape(sh, 640, KEYS_Y - 60, "OLD", GRAPHITE, late * old_a)
            if t >= self.rot:
                keyshape(sh, 1180, KEYS_Y - 60, "NEW", PEN, late * sh.show(self.rot))
            if self.rot + 0.8 <= t < self.rot + 3.6:
                sh.ink(lines((560, KEYS_Y + 40, 1260, KEYS_Y + 40)), PEN, 6, self.rot + 0.8, 0.5, late,
                       double=False)
                sh.note("BOTH TRUSTED (OVERLAP)", 900, KEYS_Y + 80, self.rot + 1.0, 22, "middle", late)
            if t >= self.rot + 3.6:
                sh.cross(640, KEYS_Y - 60, self.rot + 3.6, ACCENT, 0.9, late)
                sh.note("OLD PASSES EXPIRED: RETIRE OLD KEY", 900, KEYS_Y + 80, self.rot + 3.8, 22, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("FORGED: LET IN", ACCENT), ("  VS  ", GRAPHITE), ("REFUSED", PEN)], 220, 400, 40,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("NAIVE VS STRICT CHECKER, IN OUR TEST", 224, 440, S("payoff-1") + 1.0, 20, alpha=fade)
        sh.note("NO OVERLAP: EVERYONE LOGGED OUT AT ONCE", 224, 480, S("payoff-1") + 4.6, 20, alpha=fade)
        sh.checklist((("A TESTED LIBRARY, PINNED SETTINGS", True), ("SHORT-LIVED PASSES", True)),
                     200, 360, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Jwt)
