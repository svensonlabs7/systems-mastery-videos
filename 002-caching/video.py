"""Skill 2 · Caching — "The slow recipe page". Every visit asks the database the same question; a sticky note on the
app's wall keeps the answer for a minute, one request refreshes it when it goes stale. See ../engine/sketch.py."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

VISIT = Lane((330, 720), (810, 720))          # visitors to the app's door
QUERY = Lane((995, 660), (1325, 660))         # the app to the database
NOTE = (1035, 410, 175, 140)                  # the sticky note on the wall: x, y, w, h
FRESH = 60


class Caching(Video):
    start_cam = (1400, 330, 2.0)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("cause-1"), 1.0)
        every = lambda a, b, step: [a + i * step for i in range(int(max(0, b - a) / step))]
        self.visits = [(s, "db") for s in every(S("cause-2"), S("copy-1") - 0.6, 0.4)]
        self.visits += [(S("copy-1") + 0.1, "db")]
        self.visits += [(s, "note") for s in every(S("copy-3"), S("where-1"), 0.35)]
        self.visits += [(S("stale-1") + 0.2, "db")]
        self.filled = S("copy-2") + 0.4          # the first answer is written on the note
        self.refresh = S("stale-1") + 0.2 + 2.4  # the refresh lands

    def legs(self, s, mode):
        """A visit's legs as (lane, start, duration, reversed, what): request in, query, answer back."""
        if mode == "db":
            return [(VISIT, s, 0.6, False, "req"), (QUERY, s + 0.6, 0.5, False, "req"),
                    (QUERY, s + 1.8, 0.5, True, "ans"), (VISIT, s + 2.3, 0.6, True, "ans")]
        return [(VISIT, s, 0.6, False, "req"), (VISIT, s + 0.85, 0.6, True, "ans")]

    def queries(self, t):
        return sum(1 for s, mode in self.visits if mode == "db" and s + 1.1 <= t)

    def fresh_left(self, t):
        if t < self.filled:
            return None
        start = self.filled if t < self.refresh else self.refresh
        span = (self.S("stale-1") + 0.1 - self.filled) if t < self.refresh else 30.0
        return max(0, round(FRESH * (1 - (t - start) / span))) if t < self.refresh else FRESH

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # the phone: the recipe page loading, then loaded
        loaded = t >= S("payoff-1")
        secs = 3.2 * clamp((t - S("hook-1")) / (E("hook-1") - S("hook-1")))

        def screen(sh, x, y):
            sh.text("PASTA CARBONARA", x + 120, y + 196, 19, "middle", bold=0.6)
            img = rect(x + 22, y + 220, 196, 120, 8)
            sh.ink(img, GRAPHITE, 3, double=False)
            if loaded:
                sh.marker(img, MK1, S("payoff-1"), 0.3)
                sh.check(x + 120, y + 280, S("payoff-1") + 0.2, PEN, 1.4)
            else:
                sh.ink(lines((x + 22, y + 220, x + 218, y + 340), (x + 218, y + 220, x + 22, y + 340)), GUIDE, 2,
                       double=False)
                a = (t * 360) % 360
                sh.c.save()
                sh.c.rotate(a, x + 120, y + 280)
                sh.ink(arc(x + 120, y + 280, 24, 0, 270), ACCENT, 6, double=False)
                sh.c.restore()
            sh.text("LOADED IN 0.05 s" if loaded else f"LOADING… {secs:.1f} s", x + 120, y + 372, 19, "middle",
                    bold=0.5)
        sh.phone("12:31 PM", "", "", screen=screen)

        # the load time, written beside the phone; struck through when the cache pays off
        sh.text("3.2 SECONDS", 1470, 300, 88, "end", S("hook-2"), 0.05, bold=2.2)
        sh.ink(loop(1265, 296, 240, 52, grow=0.04), ACCENT, 9, S("hook-2") + 0.7, 0.45, sh.hide(S("cause-1"), 0.2),
               double=False)
        sh.text("PER VISIT", 1470, 368, 32, "end", S("hook-2") + 0.5)
        sh.ink(lines((1015, 302, 1480, 292)), ACCENT, 9, S("payoff-1") + 0.2, 0.35, double=False)
        sh.text([("0.05 s", PEN)], 1470, 432, 64, "end", S("payoff-1") + 0.55, 0.05, bold=1.6)

        # the sheet: visitors, your app, the database, the routes, the title block
        at = S("cause-1") + 0.3
        sh.guide(lines((60, 770, 1860, 770)), at, 0.5)
        for i, (x, y) in enumerate(((210, 600), (310, 590), (260, 680))):
            sh.person(x, y, at + 0.1 + i * 0.1, size=0.75)
        sh.label("VISITORS", 260, 790, at + 0.5, 30, col=PEN)
        sh.app(700, 520, at + 0.3)
        sh.db(1420, 600, at + 0.6, "DATABASE", rx=90, h=150, hero=True)
        sh.dotted(VISIT.path(), at=at + 1.0, dur=0.5)
        sh.dotted(QUERY.path(), at=at + 1.2, dur=0.5)
        sh.title_block(at + 1.4, self.number, "Caching")
        sh.text(f"ASKED {self.queries(t):,} TIMES", 1420, 850, 28, "middle", S("cause-2"), alpha=1.0, bold=0.4)
        sh.dimension(360, 800, 672, "3.2 s EVERY VISIT", S("cause-2") + 0.6, sh.hide(S("name-1")))

        # naming it, and the note on the wall
        sh.title("CACHING", S("name-1") + 0.15)
        x, y, w, h = NOTE
        sh.sticky(x, y, w, h, S("name-2") + 0.2)
        sh.c.save()
        sh.c.rotate(-4, x + w / 2, y + h / 2)
        if t >= self.filled - 0.4:
            sh.text("CARBONARA", x + 18, y + 34, 24, at=self.filled - 0.4, bold=0.6)
            sh.text("= THE ANSWER", x + 18, y + 70, 22, at=self.filled - 0.1)
            left = self.fresh_left(t)
            if left is not None:
                sh.text(f"FRESH: {left}s", x + 18, y + 108, 24, at=self.filled + 0.3, bold=0.8)
        sh.c.restore()
        sh.note("THE CACHE", x + w / 2, y - 34, S("name-2") + 0.8, 30, "middle")
        sh.stamp("REFRESHED", x + w / 2, y + h + 34, self.refresh, PEN, 26, rot=-6,
                 alpha=sh.hide(self.refresh + 2.0, 0.4))
        for i, line in enumerate(("OTHERS READ", "THE OLD COPY")):
            sh.note(line, 1160, 706 + i * 30, S("stale-2") + 0.2 + i * 0.4, 24, "middle", sh.hide(S("payoff-2")))
        sh.note("1 QUERY A MINUTE", 1420, 892, S("payoff-2") + 0.3, 28, "middle")

        # where it fits, and where it never does
        for i, (s, ok) in enumerate((("POPULAR PAGES", True), ("PRODUCT LISTS", True), ("REPEATED AI ANSWERS", True),
                                     ("ONE PERSON'S PRIVATE DATA", False))):
            at = S("where-2") + i * (E("where-2") - S("where-2")) / 4.2
            yy = 300 + i * 50
            (sh.check if ok else sh.cross)(140, yy, at, PEN if ok else ACCENT, 0.9)
            sh.note(s, 175, yy, at + 0.1, 30)

        # moving things: requests in, queries out, answers back; a read flashes from the app to the note
        for s, mode in self.visits:
            for lane, t0, dur, rev, what in self.legs(s, mode):
                p = (t - t0) / dur
                if 0 <= p < 1:
                    d = lane.len * (1 - p if rev else p)
                    px, py = lane.at(d)
                    if what == "req":
                        sh.dot(px, py, 12, GRAPHITE)
                    else:
                        sh.ticket(px, py, 0.6)
            if mode == "db" and s + 1.1 <= t < s + 1.8:
                sh.note("…", 1310, 600, alpha=1.0, size=40, anchor="end")
            if mode == "note" and s + 0.6 <= t < s + 0.85:
                p = (t - s - 0.6) / 0.25
                sh.ink(lines((990, 600, lerp(990, 1080, p), lerp(600, 520, p))), PEN, 3, double=False)


if __name__ == "__main__":
    run(__file__, Caching)
