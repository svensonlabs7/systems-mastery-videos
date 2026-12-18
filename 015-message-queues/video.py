"""Skill 15 · Message Queues — "Launch day uploads". The upload page does slow work itself, jams under a burst and
loses the waiting work on restart; a ticket rail kept on disk lets the page answer at once, and a ticket comes down
only after the worker finishes, so a crash mid-photo leaves it pinned. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ARRIVE = Lane((40, 650), (330, 650))          # uploads coming to the page
APP = (260, 500, 220, 200)
RAIL_Y, RAIL = 470, (600, 1300)               # the ticket rail
TO_RAIL = Lane((470, 560), (RAIL[0] + 20, RAIL_Y + 40))
BOT = (1530, 400)                             # the worker
WORK = 1.3


class MessageQueues(Video):
    start_cam = (560, 560, 1.8)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        # the hook: uploads pile up at the page, which works through them slowly; a restart drops the pile
        self.restart = S("hook-2") + 2.4
        self.hook = [S("hook-1") + 0.4 + i * 0.35 for i in range(12)]
        self.hook_done = [S("hook-1") + 1.2 + (i + 1) * 1.8 for i in range(12)]
        # with the rail: pin at once; the worker takes the oldest, and a crash leaves its ticket pinned
        self.crash = None
        self.pins = [S("how-1") + 0.3 + i * 0.35 + 1.0 for i in range(8)]
        self.jobs, free = [], S("how-1") + 1.8
        for pin in self.pins:
            start = max(pin, free)
            if self.crash is None and start >= S("how-2") + 2.4:   # the crash lands mid-job
                self.crash, self.back = start + 0.6, start + 3.2
                self.jobs.append(dict(pin=pin, start=start, cut=self.crash, again=self.back, done=self.back + WORK))
            else:
                self.jobs.append(dict(pin=pin, start=start, cut=None, again=None, done=start + WORK))
            free = self.jobs[-1]["done"] + 0.2

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = APP

        # the upload page and the uploads; in the hook it does the slow work itself
        sh.app(x, y, -2, "UPLOADS", w=w, h=h)
        sh.dotted(ARRIVE.path(), at=-2)
        pile = 0
        for s, d in zip(self.hook, self.hook_done):
            sh.travel(ARRIVE, s, 0.6, "ticket", size=0.8)
            if s + 0.6 <= t < min(d, self.restart):
                sh.ticket(200, 600 - pile * 26, 0.7, alpha=1.0)
                if t >= S("hook-2") + 0.6:
                    sh.cross(200, 600 - pile * 26, S("hook-2") + 0.6, ACCENT, 0.5)
                pile += 1
        sh.stamp("RESTART: ALL LOST", x + w / 2, y - 140, self.restart, ACCENT, 26, alpha=sh.hide(S("name-1")))
        sh.note("SLOW WORK, DONE HERE", x + w / 2, y + h + 50, S("cause-1") + 0.6, 26, "middle", sh.hide(S("name-2")))
        sh.note("WAITING WORK: IN MEMORY", x + w / 2, y + h + 90, S("cause-2") + 0.4, 26, "middle", sh.hide(S("name-2")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Message queues")

        # naming it: the rail, and the worker who takes tickets when ready
        sh.title("MESSAGE QUEUE", S("name-1") + 0.15)
        at = S("name-2") + 0.3
        l, r = RAIL
        sh.ink(lines((l, RAIL_Y, r, RAIL_Y), over=12), GRAPHITE, 9, at, 0.6)
        sh.ink(lines((l, RAIL_Y - 30, l, RAIL_Y + 6), (r, RAIL_Y - 30, r, RAIL_Y + 6)), GRAPHITE, 6, at + 0.2, 0.3)
        sh.label("THE RAIL", (l + r) / 2, RAIL_Y - 40, at + 0.6, 28)
        crashed = self.crash <= t < self.back
        sh.robot(BOT[0], BOT[1], at + 0.5, "WORKER", ACCENT if crashed else GRAPHITE)
        if crashed:
            sh.cross(BOT[0], BOT[1] + 55, self.crash, ACCENT, 1.6)
        sh.note("CRASHED MID-PHOTO", BOT[0], BOT[1] - 70, self.crash + 0.2, 26, "middle", sh.hide(self.back))
        sh.dotted(TO_RAIL.path(), at=S("how-1"), dur=0.4, alpha=sh.hide(S("where-1")))

        # uploads now: pinned at once and answered, then worked oldest first; down only when done
        for i, pin in enumerate(self.pins):
            s = pin - 1.0
            sh.travel(ARRIVE, s, 0.6, "ticket", size=0.8)
            sh.travel(TO_RAIL, s + 0.6, 0.4, "ticket", size=0.9)
            sh.travel(ARRIVE, s + 0.7, 0.5, "dot", PEN, reverse=True, size=0.7)
        on = sorted((j for j in self.jobs if j["pin"] <= t < j["done"]), key=lambda j: j["pin"])
        for k, j in enumerate(on):
            tx = r - 50 - k * 66
            working = j["start"] <= t < (j["cut"] or j["done"]) or (j["again"] or 99) <= t < j["done"]
            sh.ink(lines((tx, RAIL_Y, tx, RAIL_Y + 20)), GRAPHITE, 3, double=False)
            sh.ticket(tx, RAIL_Y + 44, 0.9, fill_col=WHITE)
            if working:
                sh.ink(rect(tx - 30, RAIL_Y + 22, 60, 44, 6), PEN, 4, double=False)
                sh.dotted(lines((tx + 30, RAIL_Y + 44, BOT[0] - 80, BOT[1] + 60)), PEN, 4)
            if j["cut"] and self.crash <= t < self.back + 1.0:
                sh.ink(loop(tx, RAIL_Y + 44, 50, 40, grow=0.05), ACCENT, 5, self.crash + 0.4, 0.4, double=False)
        sh.note("ANSWERED AT ONCE", 185, 720, S("how-1") + 1.4, 26, "middle", sh.hide(S("how-2")))
        sh.note("STILL ON THE RAIL", r - 120, RAIL_Y + 120, self.crash + 0.6, 26, "middle", sh.hide(self.back + 1.0))

        # kept on disk; and a ticket may be worked twice
        at = S("how-2") + 0.4
        sh.db(900, 640, at, None, rx=70, ry=16, h=80)
        sh.dotted(lines((900, RAIL_Y + 10, 900, 630)), at=at + 0.3, dur=0.3)
        sh.note("KEPT ON DISK", 900, 770, at + 0.5, 26, "middle")
        sh.note("MAY BE WORKED TWICE:", 1280, 690, S("dup-1") + 0.4, 26, "middle", sh.hide(S("where-1")))
        sh.note("MAKE IT SAFE TO REPEAT", 1280, 726, S("dup-1") + 1.6, 26, "middle", sh.hide(S("where-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("2 OF 2 FINISHED", PEN)], 120, 330, 56, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("NEVER-STARTED JOBS AFTER A RESTART, IN OUR TEST", 124, 390, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("SLOW WORK, OR BURSTS", True), ("A FEW JOBS: A LIST ON DISK", False)),
                     100, 320, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, MessageQueues)
