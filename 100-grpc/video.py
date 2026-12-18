"""Skill 100 · gRPC — "Garbage where the name should be". Fields travel by number; field 2 (the name) was removed and
its number given to a new quantity field, so old clients misread it silently; new numbers are safe because readers
skip unknown ones, and retired numbers are reserved forever. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

CONTRACT = (160, 300, 560, 470)
CLIENT = (1160, 300, 560, 300)
WIRE = Lane((740, 620), (1150, 620))


class Grpc(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.swap = S("cause-1") + 4.0
        self.add = S("how-1") + 2.4
        self.reserve = S("how-2") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the contract
        x, y, w, h = CONTRACT
        sh.board(x, y, w, h, -2, "CONTRACT (.proto)")
        rows = [("1", "order_id", GRAPHITE)]
        if not phase2:
            rows.append(("2", "quantity" if t >= self.swap else "customer_name", ACCENT if t >= self.swap else
                         GRAPHITE))
        else:
            rows.append(("2", "reserved" if t >= self.reserve else "customer_name", PEN if t >= self.reserve else
                         GRAPHITE))
            if t >= self.add:
                rows.append(("3", "quantity", PEN))
        for i, (num, name, col) in enumerate(rows):
            yy = y + 110 + i * 60
            sh.fill(circle(x + 60, yy - 10, 22), MK1)
            sh.label(num, x + 60, yy - 2, None, 28, bold=1.2)
            sh.text([(name, col)], x + 100, yy, 32, alpha=1.0, bold=0.9)
        if not phase2 and t >= self.swap:
            sh.note("NUMBER 2 REUSED", x + w / 2, y + h - 40, self.swap, 26, "middle", sh.hide(S("name-1")))
        if phase2 and t >= self.reserve:
            sh.note("RESERVED: NEVER USE 2 AGAIN", x + w / 2, y + h - 40, self.reserve, 26, "middle",
                    sh.hide(S("payoff-1")))

        # the wire: only numbers travel
        sh.dotted(WIRE.path(), at=-2)
        mark = "2: 5" if (not phase2 and t >= self.swap) else "3: 5" if phase2 and t >= self.add else "2: ANA"
        for k in range(40):
            s = S("hook-1") + 1.0 + k * 1.6
            if s > S("where-1"):
                break
            sh.travel(WIRE, s, 1.0, "ticket", mark=mark, size=1.4, col=WHITE)
        sh.note("ONLY NUMBERS TRAVEL", (740 + 1150) / 2, 580, S("cause-1") + 0.6, 24, "middle", sh.hide(S("how-1")))

        # an old client reading the message
        cx, cy, cw, ch = CLIENT
        sh.board(cx, cy, cw, ch, -2, "OLD CLIENT")
        sh.note("KNOWS: 1 = order_id, 2 = customer_name", cx + 30, cy + 100, -2, 24)
        if not phase2:
            bad = t >= self.swap + 1.0
            sh.text([("NAME: ", GRAPHITE), ("#$%&?" if bad else "ANA", ACCENT if bad else PEN)], cx + 30, cy + 180,
                    40, alpha=1.0, bold=1.4)
        else:
            sh.text([("NAME: ", GRAPHITE), ("ANA", PEN)], cx + 30, cy + 180, 40, alpha=1.0, bold=1.4)
            if t >= self.add + 1.0:
                sh.note("FIELD 3? DON'T KNOW IT, SKIP", cx + 30, cy + 240, self.add + 1.0, 26, alpha=sh.hide(
                    S("payoff-1")))
        sh.stamp("NO ERROR, JUST WRONG", cx + cw / 2, cy + ch + 60, S("hook-2") + 2.4, ACCENT, 24,
                 alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "gRPC")
        sh.title("gRPC", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("NEW NUMBER: SKIPPED", PEN), ("  ·  ", GRAPHITE), ("REUSED: MISREAD", ACCENT)], cx + cw / 2,
                cy + ch + 70, 34, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("MANY INTERNAL SERVICES, MANY LANGUAGES", True), ("SIMPLE WEB APP: JSON OVER HTTP", False)),
                     cx, cy + ch + 40, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 24)


if __name__ == "__main__":
    run(__file__, Grpc)
