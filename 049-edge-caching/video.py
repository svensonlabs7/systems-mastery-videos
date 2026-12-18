"""Skill 49 · Edge Caching — "The restart error page". The edge's copy expires during a server restart and the edge
passes the error straight through; serving the stale copy while refreshing in the background, and serving it when
the server errors, keeps visitors on a good page. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

ORIGIN = (180, 410, 150, 190)
EDGE = (880, 410, 150, 190)
NOTE = (840, 200, 230, 130)
VIS = [(1620, 440), (1620, 680)]
E2O = Lane((870, 505), (340, 505))
V2E = [Lane((1570, 470), (1040, 480)), Lane((1570, 700), (1040, 560))]
GO = 0.5


class EdgeCaching(Video):
    start_cam = (960, 520, 1.1)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.fresh = (S("hook-1") + 0.4, S("hook-1") + 3.6)
        self.down = [(S("hook-2") + 0.4, S("name-1")), (S("how-2") + 0.2, S("where-1"))]
        self.err = [S("hook-2") + 1.2, S("hook-2") + 2.2]
        self.swr = S("how-1") + 0.6
        self.sie = S("how-2") + 0.6

    def is_down(self, t):
        return any(a <= t < b for a, b in self.down)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t

        # your server, the edge, the visitors
        x, y, w, h = ORIGIN
        down = self.is_down(t)
        sh.server(x, y, -2, None, w, h, lights=(ACCENT if down else GRAPHITE,) * 3, alpha=0.5 if down else 1)
        sh.label("YOUR SERVER", x + w / 2, y + h + 34, -2, 26)
        if down:
            sh.note("RESTARTING", x + w / 2, y - 30, None, 26, "middle")
        ex, ey, ew, eh = EDGE
        sh.server(ex, ey, -2, None, ew, eh)
        sh.label("EDGE", ex + ew / 2, ey + eh + 34, -2, 26)
        for vx, vy in VIS:
            sh.person(vx, vy, -2, None, size=0.8)
        sh.dotted(E2O.path(), at=-2)
        for lane in V2E:
            sh.dotted(lane.path(), at=-2)

        # the edge's copy, and how fresh it is
        nx, ny, nw, nh = NOTE
        refreshed = t >= self.swr + 1.6 and t < self.sie
        f0, f1 = self.fresh
        left = 1 - prog(t, f0, f1 - f0) if t < S("name-1") else (1 - prog(t, self.swr + 1.6, 6) if refreshed else 0)
        sh.fill(rect(nx, ny, nw, nh, 8), WHITE, -2)
        sh.ink(rect(nx, ny, nw, nh, 8), GRAPHITE, 4, -2, double=False)
        sh.label("COPY: HOMEPAGE", nx + nw / 2, ny + 34, -2, 22)
        sh.ink(rect(nx + 20, ny + 60, nw - 40, 18, 4), GRAPHITE, 2, -2, double=False)
        if left > 0:
            sh.fill(rect(nx + 22, ny + 62, (nw - 44) * left, 14, 3), PEN, alpha=0.8)
        sh.label("FRESH" if left > 0 else "STALE", nx + nw / 2, ny + 100, None, 22, col=PEN if left > 0 else ACCENT)
        sh.ink(lines((nx + nw / 2, ny + nh, ex + ew / 2, ey)), GRAPHITE, 2, -2, double=False)

        # expired and the server is down: the edge passes the error through
        for k, s in enumerate(self.err):
            sh.travel(V2E[k], s, GO, "dot", PEN, reverse=True, size=0.7)
            sh.travel(E2O, s + GO, 0.8, "dot", PEN, size=0.7)
            sh.travel(E2O, s + GO + 0.8, 0.8, "ticket", reverse=True, mark="ERROR", col=ACCENT, size=1.1)
            sh.travel(V2E[k], s + GO + 1.6, GO, "ticket", mark="ERROR", col=ACCENT, size=1.1)
            sh.cross(VIS[k][0] + 70, VIS[k][1] - 40, s + 2 * GO + 1.6, ACCENT, 0.8, sh.hide(S("name-1")))
        sh.note("PASSED STRAIGHT THROUGH", 1300, 820, S("cause-1") + 1.6, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Edge caching")

        # naming it; serve the stale copy at once and refresh in the background
        sh.title("EDGE CACHING", S("name-1") + 0.15)
        s = self.swr
        sh.travel(V2E[0], s, GO, "dot", PEN, reverse=True, size=0.7)
        sh.travel(V2E[0], s + GO, GO, "ticket", mark="PAGE", size=1.1)
        sh.check(VIS[0][0] + 70, VIS[0][1] - 40, s + 2 * GO, PEN, 0.8, sh.hide(S("how-2")))
        sh.travel(E2O, s + GO, 0.8, "dot", MK3, size=0.6)
        sh.travel(E2O, s + GO + 0.8, 0.8, "ticket", reverse=True, mark="NEW", col=MK1, size=1.0)
        sh.note("OLD COPY NOW, NEW ONE IN THE BACKGROUND", 1300, 820, s + 0.4, 24, "middle", sh.hide(S("how-2")))

        # the server fails: keep serving the last good copy
        s = self.sie
        sh.travel(V2E[1], s, GO, "dot", PEN, reverse=True, size=0.7)
        sh.travel(E2O, s + GO, 0.6, "dot", PEN, size=0.7)
        sh.travel(E2O, s + GO + 0.6, 0.6, "ticket", reverse=True, mark="ERROR", col=ACCENT, size=1.0)
        sh.travel(V2E[1], s + GO + 1.2, GO, "ticket", mark="LAST GOOD", size=1.1)
        sh.check(VIS[1][0] + 70, VIS[1][1] - 40, s + 2 * GO + 1.2, PEN, 0.8, sh.hide(S("payoff-1")))
        sh.note("ERROR? SERVE THE LAST GOOD COPY", 1300, 820, s + 0.4, 24, "middle", sh.hide(S("how-2") + 5.6))
        sh.note("KEY: PAGE + LANGUAGE", nx + nw / 2, ny - 30, S("how-2") + 5.8, 24, "middle", sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("300 ms", ACCENT), ("  VS  ", GRAPHITE), ("1 ms", PEN)], 1300, 300, 48, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.note("FIRST VISITOR AFTER EXPIRY, IN OUR TEST", 1300, 350, S("payoff-1") + 1.0, 22, "middle", fade)
        sh.checklist((("PUBLIC PAGES, MINUTE-OLD IS FINE", True), ("CAP HOW STALE", True)),
                     1150, 260, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 26)


if __name__ == "__main__":
    run(__file__, EdgeCaching)
