"""Skill 73 · Encryption in Transit — "It's internal". Two services talk in plain text inside a shared network and a
hacked neighbor reads every token passing by; with TLS on every hop the neighbor sees scrambled bytes and only who is
talking to whom. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

A, B = (260, 440), (1500, 440)
WIRE = Lane((420, 520), (1490, 520))
NEIGHBOR = (900, 760)
NET = (180, 360, 1560, 560)


class EncryptionInTransit(Video):
    start_cam = (960, 560, 1.0)

    def setup(self):
        S = self.S
        self.hacked = S("hook-2") + 0.8
        self.enc = S("how-1") + 1.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        enc = t >= self.enc

        # the shared network, two services, a neighbor
        x, y, w, h = NET
        sh.dotted(rect(x, y, w, h, 20), MK3, 3, -2)
        sh.note("YOUR CLOUD NETWORK (SHARED)", x + 20, y - 16, -2, 22)
        for (cx, cy), name in ((A, "ORDERS"), (B, "PAYMENTS")):
            sh.server(cx - 70 if cx < 900 else cx - 10, cy, -2, None, 140, 160)
            sh.label(name, (cx if cx < 900 else cx + 60), cy + 190, -2, 24)
        hacked = t >= self.hacked
        sh.server(NEIGHBOR[0] - 60, NEIGHBOR[1] - 60, -2, None, 120, 130,
                  lights=(ACCENT if hacked else GRAPHITE,) * 3)
        sh.label("NEIGHBOR", NEIGHBOR[0], NEIGHBOR[1] + 100, -2, 22, col=ACCENT if hacked else GRAPHITE)
        if enc:
            sh.ink(lines((420, 520, 1490, 520)), PEN, 10, self.enc, 0.5, double=False, alpha=0.35)
            sh.note("TLS", 955, 490, self.enc + 0.3, 26, "middle")

        # tokens on the wire; the neighbor copies what it can read
        for k in range(60):
            s = S("hook-1") + 0.8 + k * 1.1
            if s > S("where-1"):
                break
            readable = not (s >= self.enc)
            mark = "TOKEN" if readable else "#&%@"
            sh.travel(WIRE, s, 1.0, "ticket", mark=mark, col=WHITE if readable else MK1, size=1.6)
            if hacked and readable and s + 0.5 <= t < s + 1.3:
                sh.dotted(lines((955, 540, NEIGHBOR[0], NEIGHBOR[1] - 70)), ACCENT, 3)
        if hacked and not enc:
            stolen = sum(1 for k in range(14) if self.hacked <= S("hook-1") + 0.8 + k * 1.1 + 0.5 <= t)
            sh.text([(f"TOKENS COPIED: {stolen}", ACCENT)], NEIGHBOR[0] + 120, NEIGHBOR[1] - 10, 28,
                    alpha=sh.hide(S("how-1")), bold=1.0)
        if enc:
            sh.text([("SEES: ORDERS → PAYMENTS".replace("→", "TO"), PEN)], NEIGHBOR[0] + 120, NEIGHBOR[1] - 10, 26,
                    at=S("how-2") + 0.6, alpha=sh.hide(S("where-1")), bold=0.8)
            sh.note("NOT THE CONTENT", NEIGHBOR[0] + 120, NEIGHBOR[1] + 30, S("how-2") + 3.2, 24,
                    alpha=sh.hide(S("where-1")))
        sh.note("\"IT'S INTERNAL\"", 955, 420, S("hook-1") + 3.0, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Encryption in transit")

        # naming it
        sh.title("ENCRYPTION IN TRANSIT", S("name-1") + 0.15)
        sh.note("PLAIN TEXT ONLY INSIDE ONE MACHINE", 955, 420, S("how-1") + 3.6, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("PLAIN: SECRET SEEN", ACCENT), ("  VS  ", GRAPHITE), ("TLS: ONLY THE NAME", PEN)], 955, 630, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("AN OBSERVER ON THE PATH, IN OUR TEST", 955, 672, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("EVERY HOP THAT LEAVES THE MACHINE", True), ("NO FALLBACK TO PLAIN TEXT", True)),
                     560, 600, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, EncryptionInTransit)
