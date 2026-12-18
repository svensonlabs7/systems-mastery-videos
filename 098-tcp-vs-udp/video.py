"""Skill 98 · TCP vs UDP — "Hi bye ok, glued together". TCP delivers every byte in order as one stream with no
message boundaries, so three sends arrive as one read; a length in front of each message tells the reader where to
cut. UDP keeps messages separate but loses some for good. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

TCP = Lane((420, 440), (1440, 440))
UDP = Lane((420, 720), (1440, 720))
MSGS = ("HI", "BYE", "OK")
LOST = {1, 3, 6, 8}


class TcpUdp(Video):

    def setup(self):
        S = self.S
        self.send = S("hook-1") + 1.0
        self.framed = S("how-1") + 1.6
        self.udp = S("how-2") + 0.6

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # two machines, a TCP pipe between them
        for (px, label) in ((260, "SENDER"), (1600, "RECEIVER")):
            sh.server(px - 70, 360, -2, None, 140, 170)
            sh.label(label, px, 560, -2, 24)
        sh.label("TCP", 930, 380, -2, 30, bold=1.0)
        sh.ink(lines((420, 425, 1440, 425), (420, 455, 1440, 455)), GRAPHITE, 3, -2, double=False)

        # three sends; they arrive as one glued read
        framed = t >= self.framed
        for i, m in enumerate(MSGS):
            mark = f"{len(m)}:{m}" if framed else m
            s = (self.framed + i * 0.3) if framed else (self.send + i * 0.3)
            sh.travel(TCP, s, 1.4, "ticket", mark=mark, size=1.6, col=WHITE)
        arrive = (self.framed if framed else self.send) + 2.4
        if t >= arrive and t < S("payoff-1"):
            if not framed:
                sh.ticket(1560, 640, 2.0, 1.0, "HIBYEOK", w=110)
                sh.note("ONE READ: WHERE DOES EACH END?", 1560, 710, arrive, 24, "middle", sh.hide(S("how-1")))
            else:
                for i, m in enumerate(MSGS):
                    sh.ticket(1460 + i * 100, 640, 1.6, 1.0, m)
                sh.note("CUT AT EACH LENGTH: 3 MESSAGES", 1560, 710, arrive, 24, "middle", sh.hide(S("how-2")))
        sh.note("EVERY BYTE, IN ORDER, ONE STREAM", 930, 340, S("cause-1") + 0.6, 26, "middle", sh.hide(S("how-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "TCP vs UDP")

        # naming it; UDP: separate messages, some lost for good
        sh.title("TCP VS UDP", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= S("how-2"):
            sh.label("UDP", 930, 660, S("how-2") + 0.2, 30, bold=1.0, alpha=late)
            sh.dotted(UDP.path(), at=S("how-2") + 0.2, alpha=late)
            got = []
            for k in range(10):
                s = self.udp + k * 0.35
                if k in LOST:
                    p = prog(t, s, 0.6)
                    if 0 < p < 1:
                        px, py = UDP.at(UDP.len * 0.5 * p)
                        sh.dot(px, py + 80 * p, 10, ACCENT, 1 - p)
                else:
                    sh.travel(UDP, s, 1.0, "dot", PEN, size=0.9)
                    if t >= s + 1.0:
                        got.append(k)
            sh.text([("RECEIVED: " + " ".join(str(k) for k in got), PEN)], 1300, 800, 26, alpha=late, bold=0.8)
            sh.note("LOST, NEVER RESENT", 800, 820, self.udp + 1.0, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("3 SENDS: 1 READ", ACCENT), ("  ·  ", GRAPHITE), ("UDP: 4 OF 10 LOST", ACCENT)], 930, 300, 36,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("THE WEB FRAMES MESSAGES FOR YOU", True), ("RAW SOCKETS: FRAME THEM YOURSELF", True)),
                     500, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, TcpUdp)
