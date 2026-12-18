"""Skill 55 · Rollbacks — "The safe version crashed". The new version saved records in a format yesterday's version
cannot read, so rolling back crashes; shipping the change in two steps (read both, then write new) means a rollback
lands on a version that reads both. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LINE_Y = 440
VX = {"v1": 360, "v1.5": 780, "v2": 1200}
DB = (1560, 620)
REC = [(1500, 700, "OLD"), (1590, 700, "NEW")]


def chip(sh, x, y, name, sub, col, at, alpha=1.0, glow=False):
    r = rect(x - 150, y - 50, 300, 100, 14)
    sh.fill(r, WHITE, at, alpha=alpha)
    sh.ink(r, col, 6 if glow else 4, at, 0.3, alpha, double=False)
    sh.label(name, x, y - 6, at, 34, col=col, alpha=alpha, bold=1.2)
    sh.label(sub, x, y + 30, at, 20, alpha=alpha)


class Rollbacks(Video):
    start_cam = (960, 520, 1.0)

    def setup(self):
        S = self.S
        self.wrote = S("hook-1") + 0.4
        self.back = S("hook-1") + 2.6
        self.crash = S("hook-2") + 0.3
        self.s1, self.s2 = S("how-1") + 1.6, S("how-2") + 1.4
        self.back2 = S("how-2") + 4.6

    def live(self, t):
        S = self.S
        if t < S("name-1"):
            return "v1" if t >= self.back else "v2"
        if t < S("how-1"):
            return "v1"
        if t < self.s1:
            return "v1"
        if t < self.s2:
            return "v1.5"
        return "v1.5" if t >= self.back2 else "v2"

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # the release line: versions, and which one is live
        sh.ink(lines((180, LINE_Y, 1380, LINE_Y)), GRAPHITE, 4, -2, double=False)
        live = self.live(t)
        crashed = self.crash <= t < S("name-1")
        subs = {"v1": "READS OLD", "v1.5": "READS BOTH, WRITES OLD", "v2": "WRITES NEW"}
        for v, x in VX.items():
            if v == "v1.5" and not phase2:
                continue
            col = ACCENT if (v == "v1" and crashed) else PEN if v == live else GRAPHITE
            chip(sh, x, LINE_Y, v.upper(), subs[v], col, -2 if v != "v1.5" else S("how-1") + 0.4,
                 glow=v == live)
        if crashed:
            sh.cross(VX["v1"], LINE_Y - 100, self.crash, ACCENT, 1.2)
            sh.stamp("CAN'T READ \"NEW\"", VX["v1"], LINE_Y + 120, self.crash + 0.3, ACCENT, 24)
        sh.arrow(parse(f"M{VX['v2']} {LINE_Y - 70} Q{(VX['v2'] + VX['v1']) / 2} {LINE_Y - 200} {VX['v1'] + 40} "
                       f"{LINE_Y - 70}"), self.back - 0.6, 0.6, ACCENT, 5, sh.hide(S("name-1")))
        sh.note("ROLL BACK", (VX["v2"] + VX["v1"]) / 2, LINE_Y - 170, self.back - 0.4, 26, "middle",
                sh.hide(S("name-1")))

        # the saved records: the new version wrote the new format
        sh.db(*DB, -2, "SAVED RECORDS", rx=140, h=200)
        new = t >= self.wrote and (not phase2 or t >= self.s2 + 0.4)
        sh.ticket(REC[0][0], REC[0][1], 1.2, mark="OLD")
        if new:
            sh.ticket(REC[1][0], REC[1][1], 1.2, mark="NEW", fill_col=MK1)
        sh.note("WRITTEN BY V2", DB[0] + 30, DB[1] - 40, self.wrote + 0.4, 22, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Rollbacks")

        # naming it; then two steps, and a rollback that lands on a version reading both
        sh.title("ROLLBACKS", S("name-1") + 0.15)
        sh.note("STEP 1: READ BOTH, STILL WRITE OLD", 780, 580, self.s1, 24, "middle", sh.hide(S("payoff-1")))
        sh.note("STEP 2: WRITE NEW", 1200, 640, self.s2, 24, "middle", sh.hide(S("payoff-1")))
        if phase2:
            sh.arrow(parse(f"M{VX['v2']} {LINE_Y - 70} Q{(VX['v2'] + VX['v1.5']) / 2} {LINE_Y - 170} "
                           f"{VX['v1.5'] + 40} {LINE_Y - 70}"), self.back2 - 0.6, 0.6, PEN, 5,
                     sh.hide(S("where-1")))
            sh.check(VX["v1.5"], LINE_Y - 100, self.back2 + 0.2, PEN, 1.2, sh.hide(S("where-1")))
        sh.note("ROLLED BACK: READS \"NEW\" FINE", 780, 700, self.back2 + 0.4, 24, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("CRASHED", ACCENT), ("  VS  ", GRAPHITE), ("READ FINE", PEN)], 120, 820, 44,
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("ROLLBACK AFTER A ONE-STEP VS TWO-STEP CHANGE, IN OUR TEST", 124, 864, S("payoff-1") + 1.0, 20,
                alpha=fade)
        sh.checklist((("A RELEASE CHANGES WHAT'S SAVED OR SENT", True), ("PRACTISE ROLLING BACK", True)),
                     100, 760, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, Rollbacks)
