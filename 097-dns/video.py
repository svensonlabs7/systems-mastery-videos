"""Skill 97 · DNS — "Not found, for half an hour". A test lookup one minute before the record existed caches "does not
exist" for thirty minutes; lowering how long answers are remembered, waiting for the old setting to expire, and only
then changing the name makes it work within a minute. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

BOOK = (1180, 340, 520, 380)
BROWSER = (200, 340, 620, 380)
ASK = Lane((830, 530), (1170, 530))


class Dns(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.ask1 = S("hook-1") + 2.0
        self.created = S("hook-1") + 3.4
        self.lower = S("how-1") + 1.6
        self.change = S("how-1") + 5.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the browser
        x, y, w, h = BROWSER
        sh.fill(rect(x, y, w, h, 14), WHITE, -2)
        sh.ink(rect(x, y, w, h, 14), GRAPHITE, 5, -2)
        sh.ink(lines((x, y + 60, x + w, y + 60)), GRAPHITE, 3, -2, double=False)
        sh.text([("shop.yourapp.com", PEN)], x + 30, y + 42, 28, at=-2, bold=0.8)
        ok = phase2 and t >= self.change + 1.4
        if t >= self.ask1 + 1.2 and not ok:
            sh.text([("NOT FOUND", ACCENT)], x + w / 2, y + 220, 52, "middle", alpha=1.0, bold=1.6)
        elif ok:
            sh.text([("SHOP IS OPEN", PEN)], x + w / 2, y + 220, 52, "middle", alpha=1.0, bold=1.6)

        # the phone book and its remembered answer
        bx, by, bw, bh = BOOK
        sh.board(bx, by, bw, bh, -2, "THE PHONE BOOK (DNS)")
        rec = (not phase2 and t >= self.created) or (phase2 and t >= self.change)
        sh.text([("shop: " + ("203.0.113.7" if rec else "(NONE)"), PEN if rec else GRAPHITE)], bx + 30, by + 110, 30,
                alpha=1.0, bold=0.9)
        sh.dotted(ASK.path(), at=-2)
        sh.travel(ASK, self.ask1, 0.6, "dot", PEN, size=0.8)
        sh.travel(ASK, self.ask1 + 0.6, 0.6, "ticket", reverse=True, mark="NOT FOUND", col=ACCENT, size=1.1)

        # the cache timer
        if not phase2 and t >= self.ask1 + 1.2:
            mins = min(29.0, (t - self.ask1 - 1.2) * 1.2)
            sh.text([(f"REMEMBERED \"NOT FOUND\": {30 - mins:.0f} MIN LEFT", ACCENT)], x + w / 2, y + h + 60, 28,
                    "middle", alpha=sh.hide(S("name-1")), bold=0.9)
        if not phase2 and t >= self.created:
            sh.note("RECORD ADDED, ALREADY THERE", bx + bw / 2, by + 170, self.created, 24, "middle",
                    sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "DNS")

        # naming it; lower the timer first, then change
        sh.title("DNS", S("name-1") + 0.15)
        if phase2:
            late = sh.hide(S("payoff-1"))
            ttl = "30 MIN" if t < self.lower else "1 MIN"
            sh.text([(f"REMEMBER ANSWERS FOR: {ttl}", ACCENT if ttl == "30 MIN" else PEN)], bx + 30, by + 170, 28,
                    alpha=late, bold=0.9)
            steps = ("1  LOWER THE TIMER", "2  WAIT FOR THE OLD ONE TO EXPIRE", "3  MAKE THE CHANGE")
            for i, st in enumerate(steps):
                sh.note(st, bx + 30, by + 230 + i * 44, self.lower + i * 1.6, 27, alpha=late)
            sh.note("MOVING A SERVER: SAME RULE", x + w / 2, y + h + 60, S("how-2") + 0.6, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("29 MIN", ACCENT), ("  VS  ", GRAPHITE), ("UNDER 1 MIN", PEN)], x + w / 2, y + h + 70, 44,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("A NEW NAME FAILING AFTER IT EXISTED, IN OUR MODEL", x + w / 2, y + h + 112, S("payoff-1") + 1.0, 20,
                "middle", fade)
        sh.checklist((("LAUNCHES, SERVER MOVES, NEW ADDRESSES", True), ("PLAN A DAY AHEAD", True)),
                     bx, by + 200, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Dns)
