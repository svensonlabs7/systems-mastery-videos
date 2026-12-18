"""The Factory Explained, Ch. 2 - Intake: a webhook has to carry a valid HMAC signature
(X-Hub-Signature-256) before the adapter will act on it, and a replayed signature is rejected
even if it's valid. The adapter listens on 127.0.0.1 only; a Cloudflare Tunnel is the only road in.
See ../../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
from sketch import *  # noqa: E402,F403


def squiggle(x, y, w=180):
    return parse(f"M{x} {y} Q{x + w * 0.17} {y - 30} {x + w * 0.33} {y} "
                 f"Q{x + w * 0.5} {y + 30} {x + w * 0.67} {y} Q{x + w * 0.83} {y - 25} {x + w} {y}")


class Intake(Video):
    def board(self, sh):
        S, E, hide, show = self.S, self.E, sh.hide, sh.show

        # ---- scene A: a stranger just messages the factory (hook/cause) ----
        fadeA = hide(S("name-1"))
        sh.person(260, 420, S("hook-1"), "STRANGER", alpha=fadeA)
        sh.server(820, 230, S("hook-1") + 0.3, "FACTORY", w=150, h=190, alpha=fadeA)
        lane = Lane((340, 420), (760, 325))
        sh.travel(lane, S("hook-2"), 1.3, what="ticket", mark="ASK")
        sh.note("ANYONE CAN SEND THIS", 440, 520, S("cause-1"), 28, alpha=fadeA)

        # ---- scene B: the signature (name/how) ----
        fadeB = hide(S("caveat-1"))
        sh.title("SIGNED WEBHOOK", S("name-1"), alpha=fadeB)
        tix = show(S("name-2") + 0.2, 0.3) * fadeB
        sh.ticket(620, 600, 2.2, alpha=tix)
        sh.stamp("SIGNED", 730, 530, S("name-2") + 0.6, col=ACCENT, size=30, rot=-10, alpha=fadeB)

        sent_at, recomp_at = S("how-1"), S("how-2")
        sh.ink(squiggle(940, 630), PEN, 5, sent_at, 0.5, fadeB)
        sh.label("SENT", 1030, 680, sent_at + 0.5, size=26, col=PEN, alpha=fadeB)
        sh.ink(squiggle(940, 750), PEN, 5, recomp_at, 0.5, fadeB)
        sh.label("RECOMPUTED", 1030, 800, recomp_at + 0.5, size=26, col=PEN, alpha=fadeB)
        sh.check(1300, 690, recomp_at + 0.6, PEN, 1.3, fadeB)
        sh.note("MATCH -> ACCEPTED", 1300, 750, recomp_at + 0.8, 28, anchor="middle", alpha=fadeB)

        forge = S("how-3")
        fx = show(forge, 0.3) * fadeB
        sh.ticket(1680, 690, 1.3, fill_col=WHITE, alpha=fx)
        sh.cross(1680, 690, forge + 0.3, ACCENT, 1.0, fadeB)
        sh.note("NO MATCH -> REJECTED", 1680, 760, forge + 0.45, 26, anchor="middle", alpha=fadeB)

        # ---- scene C: it remembers what it's already seen (caveat) ----
        fadeC = hide(S("payoff-1"))
        bx, by, bw, bh = 640, 560, 620, 260
        sh.board(bx, by, bw, bh, S("caveat-1"), "ALREADY SEEN", alpha=fadeC)
        sh.note("SIG 91F...  OK, RAN ONCE", bx + 30, by + 104, S("caveat-1") + 0.3, 26, alpha=fadeC)
        again = S("caveat-1") + 0.9
        sh.note("SIG 91F...  SEEN AGAIN", bx + 30, by + 160, again, 26, alpha=fadeC)
        sh.ink(loop(bx + 220, by + 152, 150, 26, grow=0.04), ACCENT, 5, again + 0.3, 0.4, fadeC, double=False)
        sh.stamp("BLOCKED", bx + bw - 90, by + 160, again + 0.5, col=ACCENT, size=26, rot=-6, alpha=fadeC)

        # ---- scene D: how it's actually reached (payoff/where) ----
        pay = S("payoff-1")
        sh.server(1240, 420, pay, "127.0.0.1", w=150, h=190, alpha=1.0)
        sh.guide(oval(340, 470, 160, 90), pay + 0.1)
        sh.label("INTERNET", 340, 470, pay + 0.3, size=30)
        sh.sign(760, 500, pay + 0.4, "TUNNEL", r=56, size=26)
        sh.arrow(lines((500, 470, 704, 500)), pay + 0.6, col=PEN)
        sh.arrow(lines((816, 500, 1170, 460)), pay + 0.8, col=PEN)

        where = S("where-1")
        sh.sign(700, 820, where, "OPERATOR", r=60, size=20)
        sh.sign(1100, 820, where + 0.1, "GROK BOT", r=60, size=19, alpha=0.4)
        sh.note("NOT WIRED UP YET", 1100, 910, where + 0.5, 24, anchor="middle")


if __name__ == "__main__":
    run(__file__, Intake)
