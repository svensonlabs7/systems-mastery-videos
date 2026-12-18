"""Skill 101 · Webhooks — "Paid, said the stranger". The webhook address is public and the app believed any message;
three checks (a signature made with a shared secret, a recent timestamp, a remembered delivery number) refuse forged,
replayed and repeated messages, and a quick reply comes before the work. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (1420, 430, 240, 200)
PAY = (220, 420)
FAKE = (220, 720)
FROM_PAY = Lane((340, 440), (1400, 510))
FROM_FAKE = Lane((340, 720), (1400, 570))
CHECKS = ("GENUINE: SIGNATURE MATCHES", "FRESH: SENT IN THE LAST 5 MIN", "NEW: DELIVERY # NOT SEEN")
GATE = (640, 660, 660, 230)


class Webhooks(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.real = S("hook-1") + 1.4
        self.fake = S("hook-2") + 1.0
        self.c = [S("how-1") + 1.2, S("how-1") + 4.6, S("how-2") + 1.2]

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the payment provider, a stranger, your app
        sh.server(PAY[0] - 70, PAY[1] - 80, -2, None, 140, 160)
        sh.label("PAYMENT PROVIDER", PAY[0], PAY[1] + 110, -2, 24)
        sh.person(*FAKE, -2, "A STRANGER", ACCENT, size=0.9)
        sh.app(APP[0], APP[1], -2, w=APP[2], h=APP[3])
        sh.label("yourapp.com/webhook", APP[0] + APP[2] / 2, APP[1] - 120, -2, 22, col=PEN)
        sh.dotted(FROM_PAY.path(), at=-2)
        sh.dotted(FROM_FAKE.path(), ACCENT, 3, S("hook-2") + 0.4)

        # the hook: a real message, then a forged one, both believed
        sh.travel(FROM_PAY, self.real, 1.2, "ticket", mark="PAID #812", size=1.3, col=WHITE)
        sh.travel(FROM_FAKE, self.fake, 1.2, "ticket", mark="PAID #999", size=1.3, col=MK1)
        if not phase2 and t >= self.fake + 1.2:
            sh.stamp("FREE GOODS SHIPPED", APP[0] + APP[2] / 2, APP[1] + APP[3] + 60, self.fake + 1.4, ACCENT, 24)
        sh.note("A PUBLIC ADDRESS, NO CHECKS", 900, 450, S("cause-1") + 0.4, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Webhooks")
        sh.title("WEBHOOKS", S("name-1") + 0.15)

        # three checks at the door
        if phase2:
            late = sh.hide(S("payoff-1"))
            x, y, w, h = GATE
            sh.board(x, y, w, h, S("how-1") + 0.4, "THREE CHECKS", late)
            for i, (txt, at) in enumerate(zip(CHECKS, self.c)):
                sh.check(x + 40, y + 100 + i * 46 - 8, at, PEN, 0.7, late)
                sh.text(txt, x + 80, y + 100 + i * 46, 28, at=at, alpha=late, bold=0.7)
            tests = ((FROM_FAKE, self.c[0] - 0.8, "FORGED", "BAD SIGNATURE"), (FROM_FAKE, self.c[1] - 0.8, "OLD COPY",
                     "TOO OLD"), (FROM_PAY, self.c[2] - 0.8, "RETRY #812", "ALREADY SEEN"))
            for lane, s, mark, why in tests:
                p = prog(t, s, 0.8)
                if 0 < p < 1:
                    px, py = lane.at(lane.len * 0.55 * p)
                    sh.ticket(px, py, 1.3, mark=mark, fill_col=MK1)
                if s + 0.8 <= t < s + 2.4:
                    px, py = lane.at(lane.len * 0.55)
                    sh.cross(px, py, s + 0.8, ACCENT, 0.9)
                    sh.note(why, px, py - 40, None, 26, "middle")
            sh.note("REPLY FAST, WORK AFTER", APP[0] + APP[2] / 2, APP[1] + APP[3] + 60, S("how-2") + 4.0, 24,
                    "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("TAMPERED: REFUSED · STALE: REFUSED · REAL: 2 ms", PEN)], 960, 780, 34, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("PAYMENTS, CODE PUSHES, FORMS", True), ("THE SENDER'S CHECKING LIBRARY", True)),
                     640, 770, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Webhooks)
