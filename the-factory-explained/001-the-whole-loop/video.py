"""Chapter 1 · The Whole Loop — a request goes in one end of the factory, a reviewed PR comes out the other,
through four stations: Intake, Build, QA, Ship. See ../../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
from sketch import *  # noqa: E402,F403

STATIONS = [("INTAKE", 120), ("BUILD", 590), ("QA", 1060), ("SHIP", 1530)]
BW, BH, BY = 320, 230, 470
TICKET_Y = BY + BH + 70
CENTERS = [x + BW / 2 for _, x in STATIONS]


class TheWholeLoop(Video):
    start_cam = (420, 230, 1.6)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("cause-1"), 1.0)
        # one leg per station: lands just as that station's line starts, except the first (lands at how-1)
        self.leg1 = (S("how-1") - 0.9, 0.9)                      # spawn -> INTAKE
        self.leg2 = (E("how-1") + 0.15, 0.75)                     # INTAKE -> BUILD
        self.leg3 = (E("how-2") + 0.15, 0.75)                     # BUILD -> QA
        self.leg4 = (S("payoff-1") - 0.9, 0.9)                    # QA -> SHIP (after the no-skipping beat)
        self.legs = [self.leg1, self.leg2, self.leg3, self.leg4]
        self.lanes = [Lane((300, 260), (CENTERS[0], TICKET_Y))] + [
            Lane((CENTERS[i], TICKET_Y), (CENTERS[i + 1], TICKET_Y)) for i in range(3)]
        self.arrive = [t0 + dur for t0, dur in self.legs]         # arrival time at each of the 4 stations

    def board(self, sh):
        t, S, E = sh.t, self.S, self.E

        # hook: someone asks, at midnight, from a desk
        fade = sh.between(S("hook-1"), S("name-1"), 0.3)
        sh.person(300, 220, S("hook-1"), label="YOU", alpha=fade)
        sh.note("11:58 PM", 300, 400, S("hook-1") + 0.2, 26, "middle", fade)
        sh.sticky(420, 110, 320, 150, S("hook-1") + 0.3, fade)
        sh.note("ADD A REFUND BUTTON", 445, 180, S("hook-1") + 0.6, 22, alpha=fade)
        sh.check(800, 150, S("hook-2") + 0.2, size=1.3, alpha=fade)
        sh.note("BUILT. TESTED. READY.", 420, 310, S("hook-2") + 0.3, 26, alpha=fade)

        # cause: normally, a whole team babysits every step
        fade2 = sh.between(S("cause-1"), S("name-1"), 0.3)
        for i, cx in enumerate((900, 990, 1080)):
            sh.person(cx, 850, S("cause-1") + i * 0.1, label="TEAM" if i == 1 else None, alpha=fade2)
        sh.note("NORMALLY: A WHOLE TEAM", 1160, 820, S("cause-1") + 0.5, 26, alpha=fade2)
        sh.note("BABYSITS EVERY STEP", 1160, 856, S("cause-2") + 0.1, 26, alpha=fade2)

        # name: THE FACTORY
        sh.title("THE FACTORY", S("name-1") + 0.1)

        # how: four stations in a row, a ticket travelling leg by leg
        for (label, x), cx in zip(STATIONS, CENTERS):
            sh.board(x, BY, BW, BH, S("name-2") + 0.3, label)
        for i, (t0, dur) in enumerate(self.legs):
            sh.travel(self.lanes[i], t0, dur, what="ticket", mark="REQ" if i == 0 else "PR" if i == 3 else None)
        for i, arr in enumerate(self.arrive[:3]):  # a check lands on INTAKE, BUILD, QA as the ticket arrives
            if t >= arr:
                sh.ticket(CENTERS[i], TICKET_Y, mark="PR" if i else "REQ")
                sh.check(CENTERS[i] + 90, BY + BH - 30, arr + 0.15, size=0.9)

        # caveat: no shortcut past QA straight to SHIP
        skip = sh.between(S("caveat-1"), S("payoff-1"), 0.3)
        shortcut = Lane((CENTERS[1], BY + BH + 10), (CENTERS[3], BY + BH + 10))
        sh.dotted(shortcut.path(), ACCENT, 5, S("caveat-1") + 0.1, 0.6, skip)
        sh.cross((CENTERS[1] + CENTERS[3]) / 2, BY + BH + 10, S("caveat-1") + 0.8, size=1.3, alpha=skip)
        sh.note("NO DIRECT PUSH TO MAIN", (CENTERS[1] + CENTERS[3]) / 2, TICKET_Y + 60, S("caveat-1") + 1.0, 24,
                "middle", skip)

        # payoff/where: the ticket finishes the trip, stamped PR, and all four checks stand
        if t >= self.arrive[3]:
            sh.ticket(CENTERS[3], TICKET_Y, mark="PR")
            sh.stamp("PR", CENTERS[3], BY - 40, self.arrive[3] + 0.2)
            sh.check(CENTERS[3] + 90, BY + BH - 30, self.arrive[3] + 0.3, size=0.9)
        sh.note("Next up: we open each station, one at a time.", 960, 980, S("where-1") + 0.2, 28, "middle",
                sh.show(S("where-1"), 0.4))


if __name__ == "__main__":
    run(__file__, TheWholeLoop)
