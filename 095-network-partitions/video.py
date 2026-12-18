"""Skill 95 · Network Partitions — "No answer, but it shipped". The request reaches the partner and the reply is lost
in a brief split, so the app marks a real shipment as failed; on silence, look up whether the shipment exists before
retrying, and put a time limit on every wait. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

APP = (160, 440, 240, 200)
PARTNER = (1500, 430, 170, 220)
WIRE = Lane((420, 520), (1490, 520))
CUT_X = 960


class Partitions(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.send = S("hook-1") + 1.0
        self.cut = (S("hook-1") + 2.4, S("cause-2") + 4.0)
        self.lookup = S("how-1") + 3.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = APP
        sh.app(x, y, -2, "YOUR APP", w=w, h=h)
        px, py, pw, ph = PARTNER
        sh.server(px, py, -2, None, pw, ph)
        sh.label("PARTNER", px + pw / 2, py + ph + 34, -2, 26)

        # the wire, with a break
        cut = self.cut[0] <= t < self.cut[1]
        if cut:
            sh.dotted(lines((420, 520, CUT_X - 40, 520), (CUT_X + 40, 520, 1490, 520)))
            sh.ink(poly((CUT_X - 14, 480), (CUT_X + 14, 506), (CUT_X - 12, 530), (CUT_X + 16, 560), closed=False),
                   ACCENT, 6, double=False)
            sh.note("NETWORK SPLIT", CUT_X, 450, None, 28, "middle")
        else:
            sh.dotted(WIRE.path(), at=-2)

        # the request gets through; the reply is lost at the break
        sh.travel(WIRE, self.send, 1.2, "ticket", mark="CREATE SHIPMENT", size=1.1, col=WHITE)
        created = t >= self.send + 1.2
        if created:
            sh.ticket(px + pw / 2, py - 70, 1.6, 1.0, "SHIPMENT #41", w=130)
        p = prog(t, self.send + 1.4, 0.6)
        if 0 < p < 1:
            sh.ticket(lerp(1490, CUT_X + 50, p), 520, 1.0, 1 - max(0, p - 0.7) / 0.3, "DONE")
        early = sh.hide(S("how-1"))
        if t >= S("hook-2"):
            sh.text([("ORDER: FAILED?", ACCENT)], x + w / 2, y + h + 80, 34, "middle", at=S("hook-2") + 0.2,
                    alpha=early, bold=1.0)
        sh.stamp("PARCEL SHIPPED ANYWAY", px + pw / 2, py + ph + 100, S("hook-2") + 3.0, ACCENT, 22, alpha=early)
        for i, line in enumerate(("NEVER ARRIVED?", "OR DONE, ANSWER LOST?")):
            sh.note(line, CUT_X, 640 + i * 46, S("cause-2") + 0.4 + i * 1.2, 30, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Partitions")

        # naming it; ask before retrying
        sh.title("NETWORK PARTITION", S("name-1") + 0.15)
        late = sh.hide(S("where-1"))
        if t >= S("how-1"):
            sh.travel(WIRE, self.lookup - 1.0, 1.0, "ticket", mark="SHIPMENT FOR ORDER 812?", size=1.0, col=MK1)
            sh.travel(WIRE, self.lookup, 1.0, "ticket", reverse=True, mark="YES: #41", size=1.0)
            sh.text([("ORDER: SHIPPED, #41", PEN)], x + w / 2, y + h + 80, 34, "middle", at=self.lookup + 1.0,
                    alpha=late, bold=1.0)
            sh.note("RETRY ONLY IF IT DOESN'T EXIST", CUT_X, 660, S("how-2") + 0.4, 30, "middle", late)
            sh.note("AND A TIME LIMIT ON EVERY WAIT", CUT_X, 706, S("how-2") + 2.0, 30, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("RETRY: \"ALREADY EXISTS\"", ACCENT), ("  VS  ", GRAPHITE), ("LOOKUP: FOUND IT", PEN)], CUT_X, 800,
                36, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("EVERY CALL THAT CREATES OR CHARGES", True), ("SHORT OUTAGES ARE ROUTINE", True)),
                     620, 640, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, Partitions)
