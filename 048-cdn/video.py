"""Skill 48 · CDN — "Virginia to Sydney". Every request crosses the ocean to one server; an edge server near the users
fetches once and serves the rest from its copy; and a private page cached at the edge would be shown to the next
visitor, so private pages pass straight through. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ORIGIN = (180, 400, 150, 190)
EDGE = (1320, 420, 120, 150)
USERS = [(1680, 470), (1680, 720)]
LONG = Lane((340, 495), (1630, 495))
FAR = Lane((1310, 495), (340, 495))
NEAR = [Lane((1450, 495), (1630, 480)), Lane((1450, 520), (1630, 720))]
OCEAN = (620, 1180, 760)


class Cdn(Video):
    start_cam = (960, 560, 1.0)

    def setup(self):
        S = self.S
        self.a = [S("hook-1") + 0.8 + i * 0.6 for i in range(int((S("name-1") - S("hook-1") - 2.5) / 0.6))]
        h = S("how-1") + 0.4
        self.first = h
        self.hits = [h + 3.6 + i * 0.35 for i in range(int((S("how-2") - h - 3.8) / 0.35))]
        self.ana, self.ben = S("how-2") + 1.2, S("how-2") + 2.6
        self.fixed = S("how-2") + 5.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your server, the ocean, the customers
        x, y, w, h = ORIGIN
        sh.server(x, y, -2, None, w, h)
        sh.label("YOUR SERVER", x + w / 2, y + h + 34, -2, 26)
        sh.note("VIRGINIA", x + w / 2, y + h + 66, -2, 22, "middle")
        x0, x1, oy = OCEAN
        for k in range(3):
            sh.ink(lines(*[(x0 + i * 70, oy + k * 30, x0 + i * 70 + 35, oy + k * 30 - 12) for i in range(8)],
                         *[(x0 + i * 70 + 35, oy + k * 30 - 12, x0 + i * 70 + 70, oy + k * 30) for i in range(8)]),
                   MK2, 3, -2, double=False)
        sh.note("OCEAN", (x0 + x1) / 2, oy + 110, -2, 24, "middle")
        for k, (ux, uy) in enumerate(USERS):
            sh.person(ux, uy, -2, None, size=0.8)
        sh.note("SYDNEY", USERS[0][0], USERS[1][1] + 110, -2, 24, "middle")
        sh.dotted(LONG.path(), at=-2, alpha=sh.hide(S("name-2")))

        # every request crosses the ocean
        asked = 0
        for s in self.a:
            sh.travel(LONG, s, 1.2, "dot", PEN, reverse=True, size=0.7)
            sh.travel(LONG, s + 1.2, 1.2, "ticket", mark="LOGO", size=1.1)
            asked += t >= s + 1.2
        early = sh.hide(S("name-1"))
        sh.text([(f"ANSWERED: {asked * 100_000:,}" if asked else "ANSWERED: 0", ACCENT)], x + w / 2, y - 40, 26,
                "middle", at=S("hook-2"), alpha=early, bold=0.9)
        sh.note("THE SAME LOGO, EVERY TIME", 980, 440, S("cause-1") + 0.8, 26, "middle", early)
        sh.title_block(S("cause-1") + 0.4, self.number, "CDN")

        # naming it: an edge server near the users
        sh.title("CDN", S("name-1") + 0.15)
        ex, ey, ew, eh = EDGE
        at = S("name-2") + 0.4
        sh.server(ex, ey, at, None, ew, eh)
        sh.label("EDGE", ex + ew / 2, ey + eh + 30, at + 0.4, 26)
        sh.dotted(FAR.path(), at=at + 0.4, dur=0.6)
        for lane in NEAR:
            sh.dotted(lane.path(), at=at + 0.6, dur=0.3)

        # it fetches once, then serves everyone nearby from its copy
        f = self.first
        sh.travel(NEAR[0], f, 0.3, "dot", PEN, reverse=True, size=0.7)
        sh.travel(FAR, f + 0.3, 1.2, "dot", PEN, size=0.7)
        sh.travel(FAR, f + 1.5, 1.2, "ticket", reverse=True, mark="LOGO", size=1.1)
        sh.travel(NEAR[0], f + 2.7, 0.3, "ticket", mark="LOGO", size=1.1)
        if t >= f + 2.7:
            sh.note("COPY: LOGO", ex + ew / 2, ey - 26, None, 22, "middle", sh.hide(S("where-1")))
        for i, s in enumerate(self.hits):
            lane = NEAR[i % 2]
            sh.travel(lane, s, 0.2, "dot", PEN, reverse=True, size=0.6)
            sh.travel(lane, s + 0.2, 0.2, "ticket", mark="LOGO", size=0.9)
        mid = sh.hide(S("payoff-1"))
        sh.text(f"YOUR SERVER: {1 if t >= f + 1.5 else 0} REQUEST", x + w / 2, y - 40, 26, "middle", at=f, alpha=mid,
                bold=0.9)

        # a private page kept at the edge goes to the next visitor; marked private, it passes straight through
        sh.travel(NEAR[0], self.ana, 0.3, "ticket", reverse=True, mark="ANA'S ACCOUNT", col=MK1, size=1.0)
        sh.travel(NEAR[1], self.ben, 0.3, "ticket", mark="ANA'S ACCOUNT", col=ACCENT, size=1.0)
        sh.cross(USERS[1][0] - 70, USERS[1][1] - 50, self.ben + 0.4, ACCENT, 0.9, sh.hide(self.fixed))
        sh.note("SHOWN TO THE NEXT VISITOR", 1500, 880, self.ben + 0.4, 24, "middle", sh.hide(self.fixed))
        sh.travel(FAR, self.fixed, 1.0, "ticket", reverse=True, mark="PRIVATE", col=MK1, size=1.1)
        sh.note("PRIVATE: PASSES THROUGH", 1500, 880, self.fixed + 0.2, 24, "middle", mid)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("99.5%", PEN)], 980, 330, 64, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.8)
        sh.note("ANSWERED AT THE EDGE, ONE POPULAR FILE, IN OUR TEST", 980, 384, S("payoff-1") + 1.0, 22, "middle",
                fade)
        sh.checklist((("SAME FOR EVERYONE: IMAGES, SCRIPTS", True), ("PER-PERSON PAGES: MARK PRIVATE", True)),
                     600, 300, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, Cdn)
