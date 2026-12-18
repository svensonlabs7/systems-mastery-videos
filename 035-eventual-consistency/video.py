"""Skill 35 · Eventual Consistency — "Five plus five is five". Two regions each count five votes; syncing by letting
the newest total replace the other settles both on five; keeping a tally per region and summing settles on ten; and a
read right after a write must ask enough copies. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

DBS = {"EAST": 560, "WEST": 1360}
DB_Y, RX, DH = 420, 150, 240
VOTE = {k: Lane((x, 800), (x, DB_Y + DH + 30)) for k, x in DBS.items()}
SYNC = Lane((700, 560), (1220, 560))
READER = (960, 800)
READ = {"EAST": Lane((920, 770), (700, 660)), "WEST": Lane((1000, 770), (1220, 660))}


class EventualConsistency(Video):
    start_cam = (960, 600, 1.2)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.votes = [S("hook-1") + 0.8 + i * 0.4 for i in range(5)]
        self.sync1 = S("hook-2") + 2.0
        self.sync2 = S("how-1") + 3.6
        self.write = S("how-2") + 0.4
        self.miss = S("how-2") + 1.6
        self.both = S("how-2") + 4.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # two regions, each with its copy and its voters
        n = sum(1 for v in self.votes if t >= v + 0.5)
        phase2 = t >= S("how-1") + 0.4
        for k, x in DBS.items():
            sh.db(x, DB_Y, -2, f"{k} REGION", rx=RX, h=DH)
            sh.person(x, 840, -2, None, size=0.7)
            for v in self.votes:
                sh.travel(VOTE[k], v, 0.5, "dot", PEN, size=0.8)
            if not phase2:
                replaced = t >= self.sync1 + 0.8
                line = f"TOTAL: {5 if replaced else n}" if replaced else f"VOTES: {n}"
                sh.text([(line, ACCENT if replaced else GRAPHITE)], x, DB_Y + 150, 34, "middle", alpha=1.0, bold=1.2)
            else:
                summed = t >= self.sync2 + 0.8
                sh.text(f"EAST: 5" if k == "EAST" or summed else "EAST: ?", x, DB_Y + 110, 30, "middle", alpha=1.0,
                        bold=0.8)
                sh.text(f"WEST: 5" if k == "WEST" or summed else "WEST: ?", x, DB_Y + 152, 30, "middle", alpha=1.0,
                        bold=0.8)
                if summed:
                    sh.text([("TOTAL: 10", PEN)], x, DB_Y + 200, 34, "middle", at=self.sync2 + 0.8, bold=1.4)
        sh.dotted(SYNC.path(), at=-2)

        # syncing by replacing: both settle on five
        sh.travel(SYNC, self.sync1, 0.8, "ticket", mark="TOTAL 5", size=1.4)
        sh.travel(SYNC, self.sync1, 0.8, "ticket", reverse=True, mark="TOTAL 5", size=1.4)
        early = sh.hide(S("name-1"))
        sh.stamp("SHOULD BE 10", 960, 380, self.sync1 + 1.2, ACCENT, 28, alpha=early)
        sh.note("NEWEST REPLACES THE OTHER", 960, 660, S("cause-1") + 0.6, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "Eventual consistency")

        # naming it; then each region keeps its own tally, and the total is the sum
        sh.title("EVENTUAL CONSISTENCY", S("name-1") + 0.15)
        sh.note("DISAGREE FOR A MOMENT, THEN SETTLE", 960, 400, S("name-2") + 0.4, 26, "middle", sh.hide(S("how-1")))
        sh.travel(SYNC, self.sync2, 0.8, "ticket", mark="EAST 5", size=1.4)
        sh.travel(SYNC, self.sync2, 0.8, "ticket", reverse=True, mark="WEST 5", size=1.4)
        sh.note("MERGE BY ADDING TALLIES", 960, 400, S("how-1") + 1.0, 26, "middle", sh.hide(S("how-2")))

        # a read right after a write: one copy may miss it; asking both is sure to see it
        rx, ry = READER
        late = sh.hide(S("payoff-1"))
        sh.person(rx, ry, S("how-2"), None, GRAPHITE, late, 0.8)
        sh.travel(READ["EAST"], self.write, 0.5, "ticket", reverse=False, mark="VOTE", size=1.2)
        sh.travel(READ["WEST"], self.miss, 0.5, "ticket", mark="READ", size=1.2)
        sh.travel(READ["WEST"], self.miss + 0.5, 0.5, "ticket", reverse=True, mark="OLD", size=1.2)
        sh.cross(rx + 80, ry - 50, self.miss + 1.0, ACCENT, 0.9, late * sh.hide(self.both))
        for k in DBS:
            sh.travel(READ[k], self.both, 0.5, "ticket", mark="READ", size=1.2)
            sh.travel(READ[k], self.both + 0.5, 0.5, "ticket", reverse=True, size=1.2)
        sh.check(rx + 80, ry - 50, self.both + 1.0, PEN, 0.9, late)
        sh.note("ONE COPY: MISSED IT", 960, 400, self.miss + 1.0, 26, "middle", sh.hide(self.both))
        sh.note("ENOUGH COPIES: SURE TO SEE IT", 960, 400, self.both + 1.0, 26, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("5 OF 10", ACCENT), ("  VS  ", GRAPHITE), ("10 OF 10", PEN)], 120, 300, 48, at=S("payoff-1") + 0.4,
                alpha=fade, bold=1.6)
        sh.note("REPLACE TOTALS VS ADD TALLIES, IN OUR TEST", 124, 352, S("payoff-1") + 1.0, 24, alpha=fade)
        sh.checklist((("LIKES, FEEDS, VIEW COUNTS", True), ("USERNAMES, BALANCES: ONE SOURCE", False)),
                     760, 300, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, EventualConsistency)
