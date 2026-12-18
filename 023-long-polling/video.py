"""Skill 23 · Long Polling — "Your driver is here". Asking every fifteen seconds shows the news late and wastes
requests; one question held open is answered the moment the news lands, and the wait must not occupy a worker.
See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

SERVER = (260, 380, 160, 200)
ASK = Lane((1530, 470), (440, 470))           # the phone's question, to the server
GO = 0.6
SLOTS = [(180 + i * 52, 720) for i in range(8)]   # the server's workers


class LongPolling(Video):
    start_cam = (1300, 450, 1.5)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.news1 = S("hook-2") + 0.6
        self.polls = [S("hook-1") + 0.4 + k * 1.7 for k in range(int((S("name-1") - S("hook-1")) / 1.7))]
        self.learn1 = next(p + 2 * GO for p in self.polls if p + GO >= self.news1)
        self.hold1 = S("name-2") + 1.6
        self.news2 = S("how-1") + 1.0
        self.hold2 = self.news2 + GO + 0.1

    def screen(self, sh, x, y):
        t, S = sh.t, self.S
        if t < S("name-1"):
            here, late = t >= self.learn1, True
        else:
            here, late = t >= self.news2 + GO, False
        sh.text("YOUR RIDE", x + 120, y + 196, 20, "middle", bold=0.6)
        card = rect(x + 16, y + 226, 208, 110, 14)
        sh.fill(card, WHITE)
        sh.ink(card, GRAPHITE, 3, double=False)
        if here:
            sh.text([("DRIVER IS HERE", ACCENT if late else PEN)], x + 120, y + 290, 22, "middle", bold=1.0)
        else:
            sh.text("DRIVER: 1 MIN AWAY", x + 120, y + 290, 19, "middle", bold=0.6)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the phone and the server
        sh.phone("6:12", "", "", screen=self.screen)
        x, y, w, h = SERVER
        sh.server(x, y, -2, None, w, h)
        sh.label("SERVER", x + w / 2, y + h + 40, -2, 28)
        sh.dotted(ASK.path(), at=-2)

        # short polling: a question every fifteen seconds, mostly answered "no news"
        asked = 0
        for p in self.polls:
            sh.travel(ASK, p, GO)
            news = p + GO >= self.news1
            sh.travel(ASK, p + GO, GO, "ticket", reverse=True, mark="HERE" if news else "NO", col=WHITE)
            asked += t >= p
        sh.stamp("DRIVER ARRIVED", x + w / 2, y - 60, self.news1, ACCENT, 24, alpha=sh.hide(S("name-1")))
        sh.text(f"QUESTIONS ASKED: {asked}", 980, 380, 30, "middle", at=S("hook-1") + 0.4, alpha=sh.hide(S("name-1")),
                bold=0.8)
        sh.note("SEEN UP TO 15 s LATE", 1660, 640, self.learn1, 28, "middle", sh.hide(S("name-1")))
        sh.note("WASTED: \"NO\", \"NO\", \"NO\"", 980, 560, S("cause-1") + 0.6, 28, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Long polling")

        # naming it: one question, held open at the server until there is news
        sh.title("LONG POLLING", S("name-1") + 0.15)
        for s, until in ((self.hold1 - GO, self.news2), (self.hold2 - GO, S("where-1"))):
            sh.travel(ASK, s, GO, "ticket", mark="SINCE 42" if s > self.news2 else None, size=1.3)
            if s + GO <= t < until:
                sh.ticket(470, 470, 1.3, mark="SINCE 42" if s > self.news2 else None)
                sh.ink(arc(470, 470, 52, -90, 360 * ((t - s) % 1.5) / 1.5), PEN, 3, double=False)
        sh.note("HOLDING THE QUESTION", 520, 360, self.hold1 + 0.2, 26, "middle", sh.hide(S("payoff-1")))
        sh.stamp("DRIVER ARRIVED", x + w / 2, y - 60, self.news2, ACCENT, 24, alpha=sh.hide(S("how-2")))
        sh.travel(ASK, self.news2, GO, "ticket", reverse=True, mark="HERE", size=1.3)
        sh.note("ANSWERED AT ONCE", 980, 560, self.news2 + 0.4, 28, "middle", sh.hide(S("how-2")))
        sh.note("AFTER ~30 s: \"NOTHING YET\"", 980, 560, S("how-2") + 0.6, 26, "middle", sh.hide(S("trap-1")))
        sh.note("\"SINCE 42\": WHAT I SAW LAST", 980, 610, S("how-2") + 3.6, 26, "middle", sh.hide(S("trap-1")))

        # the trap: a worker sitting in each wait freezes everything else
        at = S("trap-1")
        trap = sh.hide(S("where-1"))
        freed = S("trap-1") + 4.4
        for i, (sx, sy) in enumerate(SLOTS):
            r = rect(sx, sy, 40, 50, 6)
            sh.ink(r, GRAPHITE, 3, at + i * 0.05, 0.2, trap, double=False)
            if at + 0.6 + i * 0.25 <= t < freed:
                sh.fill(rect(sx + 4, sy + 4, 32, 42, 4), ACCENT, alpha=trap * 0.8)
        sh.note("WORKERS", 380, 810, at + 0.2, 24, "middle", trap)
        sh.note("ALL SITTING AND WAITING: OTHER PAGES FREEZE", 760, 700, at + 2.4, 24, alpha=trap * sh.hide(freed))
        sh.note("WAIT WITHOUT A WORKER: ALL FREE", 760, 700, freed + 0.2, 24, alpha=trap)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("1 ms", PEN), ("  VS  ", GRAPHITE), ("375 ms", ACCENT)], 640, 330, 56, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("NEWS TO SCREEN, IN OUR TEST", 644, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("RARE UPDATES, NEEDED FAST", True), ("A FEW USERS CAN WAIT: PLAIN POLLING", False)),
                     560, 590, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, LongPolling)
