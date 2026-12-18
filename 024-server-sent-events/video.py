"""Skill 24 · Server-Sent Events — "The missing goal". Updates stream one way to the fans' screens; a drop loses
whatever was sent while the line was down, so a goal never arrives; numbered updates and "last seen" on reconnect
resend what was missed, and keep-alives hold an idle line open. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SERVER = (260, 380, 160, 200)
LINE = Lane((440, 470), (1530, 470))
GO = 0.9
GOALS = {2, 5, 11}                                # the updates that are goals


class ServerSentEvents(Video):
    start_cam = (1300, 450, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        a0 = S("hook-1") + 0.4
        self.drops = [(S("hook-2") + 0.3, S("hook-2") + 1.1), (S("how-1") + 1.6, S("how-1") + 2.6)]
        self.sent = [(n, a0 + (n - 1) * 0.7) for n in range(1, 9)]
        self.sent += [(n, S("how-1") + 0.2 + (n - 9) * 0.7) for n in range(9, 15)]
        self.ask = self.drops[1][1] + 0.4                       # the reconnect says "last seen"
        lost = [n for n, s in self.sent if self.dropped(s + GO / 2)]
        self.resend = {n: self.ask + 0.9 + i * 0.4 for i, n in enumerate(n for n in lost if n > 8)}
        assert 5 in lost and 11 in self.resend, lost      # the first drop must lose the goal, the second something
        self.last = min(self.resend) - 1

    def dropped(self, t):
        return any(a <= t < b for a, b in self.drops)

    def received(self, t):
        got = [n for n, s in self.sent if t >= s + GO and not self.dropped(s + GO / 2)]
        got += [n for n, r in self.resend.items() if t >= r + GO]
        if t >= self.S("name-1"):               # the page was reloaded before the fix: it starts complete
            got += range(1, 9)
        return set(got)

    def screen(self, sh, x, y):
        t = sh.t
        got = self.received(t)
        upto = max(got) if got else 0
        sh.text("LIVE MATCH", x + 120, y + 196, 20, "middle", bold=0.6)
        goals = len(GOALS & got)
        sh.text([(f"CITY {goals}", ACCENT if goals < len(GOALS & {n for n in range(upto + 1)}) else PEN)],
                x + 120, y + 250, 34, "middle", bold=1.2)
        runs = []
        for n in range(max(1, upto - 5), upto + 1):
            runs += [((str(n) if n in got else "?"), PEN if n in got else ACCENT), ("  ", GRAPHITE)]
        if runs:
            sh.text(runs, x + 120, y + 330, 24, "middle", bold=0.9)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the server, the fan's phone, the one-way line
        sh.phone("8:47", "", "", screen=self.screen)
        x, y, w, h = SERVER
        sh.server(x, y, -2, None, w, h)
        sh.label("SERVER", x + w / 2, y + h + 40, -2, 28)
        down = self.dropped(t)
        if not down:
            sh.ink(lines((440, 470, 1520, 470)), GRAPHITE, 4, double=False)
            sh.arrow(lines((1480, 470, 1522, 470)), None, col=GRAPHITE, width=4)
        else:
            sh.ink(lines((440, 470, 940, 470), (1040, 470, 1520, 470)), GRAPHITE, 4, double=False)
            sh.ink(poly((960, 430), (990, 460), (962, 480), (994, 510), closed=False), ACCENT, 6, double=False)

        # updates: numbered tickets flowing to the phone; one sent during a drop falls away
        for n, s in self.sent:
            lost = self.dropped(s + GO / 2)
            mark = "GOAL" if n in GOALS else str(n)
            if lost:
                p = prog(t, s, GO / 2)
                if 0 < p < 1 or s + GO / 2 <= t < s + GO / 2 + 0.6:
                    yy = 470 + 140 * prog(t, s + GO / 2, 0.6)
                    sh.ticket(LINE.at(LINE.len * min(p, 1) * 0.5)[0], yy, 1.1, 1 - prog(t, s + GO / 2, 0.6), mark,
                              fill_col=WHITE)
            else:
                sh.travel(LINE, s, GO, "ticket", mark=mark, size=1.4)
        for n, r in self.resend.items():
            sh.travel(LINE, r, GO, "ticket", mark=str(n), size=1.4, col=MK1)
        sh.text("SERVER SAYS: CITY 2", x + w / 2, y - 40, 26, "middle", at=self.sent[4][1] + 0.2,
                alpha=sh.hide(S("name-1")), bold=0.6)
        sh.note("SENT WHILE YOU WERE GONE: LOST", 980, 680, S("cause-1") + 1.6, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Server-sent events")

        # naming it; reconnect with the last number seen, and get the rest
        sh.title("SERVER-SENT EVENTS", S("name-1") + 0.15)
        sh.note("ONE WAY: SERVER TO YOU", 980, 420, S("name-2") + 0.4, 28, "middle", sh.hide(S("how-1")))
        sh.travel(LINE, self.ask, 0.8, "ticket", reverse=True, mark=f"LAST: {self.last}", size=1.6)
        sh.note(f"\"LAST I SAW: {self.last}\"", 1300, 560, self.ask + 0.2, 28, "middle", sh.hide(S("how-2") + 2.0))
        sh.note(f"SENDING {self.last + 1} AGAIN", 640, 560, self.ask + 0.9, 28, "middle", sh.hide(S("how-2") + 2.0))

        # keep-alives on an idle line
        at = S("how-2") + 3.0
        for i in range(5):
            sh.travel(LINE, at + i * 1.0, 0.8, "dot", PEN, size=0.5)
        sh.note("KEEP-ALIVE", 980, 420, at + 0.2, 28, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("MISSED 2", ACCENT), ("  VS  ", GRAPHITE), ("MISSED 0", PEN)], 640, 330, 52,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("THREE DROPS, IN OUR TEST", 644, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("ONLY THE SERVER TALKS", True), ("BOTH SIDES TALK: WEBSOCKETS", False)),
                     560, 610, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, ServerSentEvents)
