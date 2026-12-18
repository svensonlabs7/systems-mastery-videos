"""Skill 50 · Cache Invalidation — "Still ten dollars". A reader fetches the old price, you write the new price and
clear the cache, then the reader fills the cache with the old price; a numbered ticket handed out on a miss and
cancelled by the clear lets the cache refuse that late refill. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DB = (300, 520)
CACHE = (760, 330, 380, 170)
READER, WRITER = (1600, 420), (1600, 740)
R2DB = Lane((1540, 440), (420, 580))
W2DB = Lane((1540, 750), (420, 640))
R2C = Lane((1540, 400), (1150, 420))
W2C = Lane((1540, 700), (1150, 480))


class CacheInvalidation(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        h = S("hook-1") + 0.4
        self.a = dict(read=h, back=h + 1.0, back_dur=2.6, write=h + 1.2, clear=h + 2.0, fill=h + 4.0)
        k = S("how-1") + 0.3
        self.b = dict(miss=k, ticket=k + 0.5, read=k + 1.0, back=k + 2.0, back_dur=3.0, write=k + 2.2,
                      clear=S("how-2") + 0.6, fill=S("how-2") + 1.4, next=S("how-2") + 4.6)

    def state(self, t):
        """(database price, cache text, cache colour)."""
        S, a, b = self.S, self.a, self.b
        if t < S("name-1"):
            db = 12 if t >= a["write"] + 0.6 else 10
            if t >= a["fill"] + 0.5:
                return db, "PRICE: $10", ACCENT
            if t >= a["clear"] + 0.5:
                return db, "EMPTY", GRAPHITE
            return db, "PRICE: $10", GRAPHITE
        if t < S("how-1"):
            return 10, "EMPTY", GRAPHITE
        db = 12 if t >= b["write"] + 0.6 else 10
        if t >= b["next"] + 1.4:
            return db, "PRICE: $12", PEN
        if t >= b["clear"] + 0.5:
            return db, "TICKET 7: CANCELLED", ACCENT
        if t >= b["ticket"] + 0.5:
            return db, "TICKET 7 OUT", PEN
        return db, "EMPTY", GRAPHITE

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        db, ctext, ccol = self.state(t)

        # the database, the cache, a visitor, and you
        sh.db(*DB, -2, "DATABASE", rx=120, h=170)
        sh.text(f"PRICE: ${db}", DB[0], DB[1] + 110, 30, "middle", alpha=1.0, bold=1.0)
        x, y, w, h = CACHE
        sh.board(x, y, w, h, -2, "CACHE")
        sh.text([(ctext, ccol)], x + w / 2, y + 116, 28, "middle", alpha=1.0, bold=1.0)
        sh.person(*READER, -2, "VISITOR", size=0.8)
        sh.person(*WRITER, -2, "YOU", GRAPHITE, size=0.8)
        for lane in (R2DB, W2DB, R2C, W2C):
            sh.dotted(lane.path(), at=-2)

        # the race: read old, write new, clear, then the late refill
        for p, phase in ((self.a, 1), (self.b, 2)):
            if (phase == 1 and t >= S("name-1")) or (phase == 2 and t < S("how-1")):
                continue
            sh.travel(R2DB, p["read"], 1.0, "dot", PEN, size=0.7)
            sh.travel(R2DB, p["back"], p["back_dur"], "ticket", reverse=True, mark="$10", size=1.2)
            sh.travel(W2DB, p["write"], 0.6, "ticket", mark="$12", col=MK1, size=1.2)
            sh.travel(W2C, p["clear"], 0.5, "ticket", mark="CLEAR", col=MK1, size=1.2)
            mark = "#7 $10" if phase == 2 else "$10"
            sh.travel(R2C, p["fill"], 0.5, "ticket", mark=mark, col=ACCENT if phase == 1 else WHITE, size=1.2)
        sh.stamp("STILL $10", x + w / 2, y + h + 50, self.a["fill"] + 0.6, ACCENT, 28, alpha=sh.hide(S("name-1")))
        steps = ("1  VISITOR READS $10", "2  YOU WRITE $12", "3  YOU CLEAR THE CACHE", "4  VISITOR SAVES $10")
        for i, s in enumerate(steps):
            sh.note(s, 100, 790 + i * 34, S("cause-1") + 0.6 + i * 1.6, 24, alpha=sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Cache invalidation")

        # naming it; then tickets: handed out on a miss, cancelled by the clear, refills with one refused
        sh.title("CACHE INVALIDATION", S("name-1") + 0.15)
        b = self.b
        sh.travel(R2C, b["miss"], 0.5, "dot", PEN, size=0.7)
        sh.travel(R2C, b["ticket"], 0.5, "ticket", reverse=True, mark="TICKET 7", size=1.2)
        sh.cross(x + w + 40, y + 60, b["fill"] + 0.5, ACCENT, 1.0, sh.hide(b["next"]))
        sh.note("REFUSED: CANCELLED TICKET", x + w / 2, y + h + 50, b["fill"] + 0.6, 26, "middle",
                sh.hide(b["next"]))
        sh.travel(R2DB, b["next"], 0.6, "dot", PEN, size=0.7)
        sh.travel(R2DB, b["next"] + 0.6, 0.6, "ticket", reverse=True, mark="$12", size=1.2)
        sh.travel(R2C, b["next"] + 1.0, 0.4, "ticket", mark="$12", size=1.2)
        sh.note("PLUS AN EXPIRY TIME, AS A SAFETY NET", x + w / 2, y + h + 50, b["next"] + 0.4, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("CACHE $10, DB $12", ACCENT), ("  VS  ", GRAPHITE), ("$12", PEN)], 100, 820, 40,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("WITHOUT VS WITH TICKETS, IN OUR TEST", 104, 862, S("payoff-1") + 1.0, 22, alpha=fade)
        sh.checklist((("CACHED DATA THAT CAN CHANGE", True), ("FILES NAMED BY CONTENT: NEVER STALE", False)),
                     100, 800, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, CacheInvalidation)
