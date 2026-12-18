"""Skill 22 · WebSockets — "The listening stranger". An open two-way line carries chat; a stranger's site opens its own
line with the user's login and reads private messages; an origin check refuses it, and pings hang up on a line that
stops answering. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

WIN = {"A": (140, 300, 460, 200, "yourapp.com"), "B": (140, 620, 460, 200, "stranger.site")}
SERVER = (1500, 420, 160, 200)
PIPE = {"A": Lane((610, 400), (1490, 480)), "B": Lane((610, 720), (1490, 580))}
SIGN = (1330, 300)


class WebSockets(Video):
    start_cam = (700, 470, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.b_open = S("hook-2") + 0.4
        self.refuse = S("how-1") + 2.6
        self.asleep, self.hangup = S("how-2") + 2.6, S("how-2") + 5.6

    def window(self, sh, k, at, alpha=1.0):
        x, y, w, h, addr = WIN[k]
        sh.marker(rect(x + 12, y + 12, w, h, 12), MK1, at + 0.4, alpha=alpha)
        sh.fill(rect(x, y, w, h, 12), WHITE, at, alpha=alpha)
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, at, 0.4, alpha)
        sh.ink(lines((x, y + 50, x + w, y + 50)), GRAPHITE, 3, at + 0.2, 0.3, alpha, double=False)
        for i in range(3):
            sh.fill(circle(x + 24 + i * 22, y + 25, 6), MK2, at + 0.2, alpha=alpha)
        sh.text([(addr, ACCENT if k == "B" else PEN)], x + 110, y + 34, 26, at=at + 0.3, alpha=alpha, bold=0.6)

    def pipe(self, sh, k, at, alpha=1.0):
        (x1, y1), (x2, y2) = PIPE[k].pts
        for off in (-9, 9):
            sh.ink(lines((x1, y1 + off, x2, y2 + off)), GRAPHITE, 4, at, 0.5, alpha, double=False)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your app's window, the chat server, and the open line between them
        self.window(sh, "A", -2)
        sx, sy, sw, sh_ = SERVER
        sh.server(sx, sy, -2, None, sw, sh_)
        sh.label("CHAT SERVER", sx + sw / 2, sy + sh_ + 40, -2, 28)
        live = sh.hide(self.hangup, 0.3)
        self.pipe(sh, "A", -2, live)
        for i in range(10):
            s = S("hook-1") + 0.4 + i * 0.9
            sh.travel(PIPE["A"], s, 0.8, "ticket", reverse=i % 2 == 0, mark="HI")
        sh.note("ASLEEP", 370, 430, self.asleep, 30, "middle", sh.hide(S("payoff-1")))

        # the stranger's page opens its own line, with your user's login, and reads private messages
        gone = sh.hide(self.refuse + 0.6, 0.4)
        self.window(sh, "B", self.b_open - 0.6)
        self.pipe(sh, "B", self.b_open, gone)
        for i in range(3):
            sh.travel(PIPE["B"], self.b_open + 1.0 + i * 0.8, 0.8, "ticket", reverse=True, mark="DM", col=ACCENT)
        bx, by = WIN["B"][0], WIN["B"][1]
        sh.fill(circle(bx + 400, by + 130, 26), MK1, S("cause-2") + 1.6, alpha=sh.hide(S("how-1")))
        sh.ink(circle(bx + 400, by + 130, 26), GRAPHITE, 4, S("cause-2") + 1.6, 0.3, sh.hide(S("how-1")), double=False)
        for dx, dy in ((-8, -6), (7, 4), (-2, 12)):
            sh.fill(circle(bx + 400 + dx, by + 130 + dy, 4), GRAPHITE, S("cause-2") + 1.8, alpha=sh.hide(S("how-1")))
        sh.note("YOUR USER'S LOGIN CAME ALONG", bx + 230, by + 250, S("cause-2") + 2.0, 24, "middle",
                sh.hide(S("how-1")))
        sh.note("OPEN LINE, BOTH WAYS", 1050, 380, S("cause-1") + 0.6, 26, "middle", sh.hide(S("name-1")))
        sh.note("NEVER ASKED WHO", sx + sw / 2, sy - 40, S("cause-2") + 4.0, 26, "middle", sh.hide(S("how-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "WebSockets")

        # naming it
        sh.title("WEBSOCKETS", S("name-1") + 0.15)
        sh.note("CHAT · GAMES · EDITING TOGETHER", 1050, 860, S("name-2") + 0.2, 26, "middle", sh.hide(S("how-1")))

        # the origin check: your own site through, the stranger refused
        at = S("how-1") + 0.3
        chk = sh.hide(S("where-1"))
        sh.sign(*SIGN, at, "ORIGIN?", r=70, post_to=None, size=26, alpha=chk)
        sh.check(1400, 470, at + 1.6, PEN, 1.0, chk)
        sh.cross(1400, 600, self.refuse, ACCENT, 1.2, chk)
        sh.stamp("REFUSED", 1060, 690, self.refuse, ACCENT, 28, alpha=chk)

        # pings, and hanging up on a line that stops answering
        for i in range(5):
            s = S("how-2") + 0.4 + i * 1.2
            if s < self.hangup:
                sh.travel(PIPE["A"], s, 0.5, "dot", PEN, reverse=True, size=0.7)
                if s + 0.5 < self.asleep:
                    sh.travel(PIPE["A"], s + 0.5, 0.5, "dot", PEN, size=0.7)
        sh.note("PING, PONG", 1050, 380, S("how-2") + 0.6, 26, "middle", sh.hide(self.asleep))
        sh.cross(1050, 440, self.hangup, ACCENT, 1.0, sh.hide(S("where-1")))
        sh.note("NO ANSWER: HUNG UP", 1050, 380, self.hangup + 0.2, 26, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("READ IT", ACCENT), ("  VS  ", GRAPHITE), ("REFUSED", PEN)], 120, 905, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("THE STRANGER'S PAGE, IN OUR TEST", 124, 952, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("BOTH SIDES TALK OFTEN, FAST", True), ("ONLY SERVER UPDATES: SSE", False)),
                     700, 380, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, WebSockets)
