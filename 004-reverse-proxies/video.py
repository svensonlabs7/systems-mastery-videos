"""Skill 4 · Reverse Proxies — "The admin page". A front desk passes along the note a stranger wrote themselves
("from the office"); a good desk strikes the visitor's note and writes who really knocked, and the app locks its
back door so nobody skips the desk. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

HOUSE = (1180, 430, 290, 250)                 # the app: x, y, w, h (ground at 680)
DESK = (620, 560, 200, 110)
IN = Lane((300, 620), (620, 620))             # the stranger to the desk
OUT = Lane((820, 620), (1290, 620))           # the desk to the app's front door
BACK = Lane(*Lane.quad((300, 700), (760, 900), (1218, 662)))  # straight to the back door, skipping the desk
NOTE = (530, 266, 410, 200)                   # the request note, shown large over the desk


class ReverseProxies(Video):
    start_cam = (1325, 420, 1.9)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.sends = [S("cause-2") + 0.3, S("how-2") + 0.8]   # the forged request, before and after the fix
        self.away = self.sends[1] + 1.9                         # the fixed desk's request reaches the app

    def send(self, sh, t0):
        sh.travel(IN, t0, 0.7, "ticket")
        sh.travel(OUT, t0 + 1.1, 0.8, "ticket")

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = HOUSE

        # the app and its admin page, drawn before the film starts
        sh.app(x, y, -2)
        sh.note("ADMIN PAGE: OFFICE ONLY", x + w / 2, y - 140, -2, 30, "middle")
        sh.ink(box(1196, 600, 42, 80, over=5), GRAPHITE, 4, -2)
        sh.stamp("OPENED", x + w / 2, y + 120, S("hook-2") + 0.8, ACCENT, 34, alpha=sh.hide(self.away, 0.2))
        sh.stamp("TURNED AWAY", x + w / 2, y + 120, self.away, PEN, 30, rot=-6)

        # the stranger, the front desk, the routes
        at = S("cause-1") + 0.2
        sh.person(200, 560, at, size=0.9)
        sh.note("STRANGER, AT HOME", 200, 760, at + 0.3, 28, "middle")
        dx, dy, dw, dh = DESK
        sh.guide(lines((dx - 30, dy, dx + dw + 30, dy)), at, 0.3)
        sh.person(dx + dw / 2, dy - 60, at + 0.1, col=GRAPHITE, size=0.8)
        sh.marker(poly((dx + dw, dy + 8), (dx + dw + 24, dy + 26), (dx + dw + 24, dy + dh), (dx + dw, dy + dh)), MK1,
                  at + 0.6)
        sh.fill(rect(dx, dy, dw, dh), PAPER, at + 0.3)
        sh.ink(box(dx, dy, dw, dh, over=8), GRAPHITE, 6, at + 0.3, 0.45)
        sh.label("FRONT DESK", dx + dw / 2, dy + dh + 34, at + 0.6, 30)
        sh.dotted(IN.path(), at=at + 0.4, dur=0.4)
        sh.dotted(OUT.path(), at=at + 0.6, dur=0.5)
        sh.title_block(at + 0.9, self.number, "Reverse proxies")

        # the note, large: who it is for, and who it claims to be from
        nx, ny, nw, nh = NOTE
        gone = sh.hide(S("payoff-1"))
        sh.board(nx, ny, nw, nh, at + 0.8, "THE NOTE", gone)
        sh.text("TO: ADMIN PAGE", nx + 34, ny + 94, 28, at=at + 1.3, bold=0.6, alpha=gone)
        sh.text("FROM:", nx + 34, ny + 138, 28, at=at + 1.6, bold=0.6, alpha=gone)
        sh.text([("OFFICE", PEN)], nx + 130, ny + 138, 30, at=S("cause-2") + 0.9, bold=0.8, alpha=gone)
        sh.note("THEIR OWN PEN", nx + 130, ny + 174, S("cause-2") + 1.4, 22, alpha=gone * sh.hide(S("how-1")))
        sh.ink(lines((nx + 122, ny + 136, nx + 250, ny + 130)), ACCENT, 6, S("how-1") + 0.6, 0.3, gone, double=False)
        sh.text([("HOME", ACCENT)], nx + 266, ny + 138, 30, at=S("how-2") + 0.4, bold=1.2, alpha=gone)
        sh.note("THE DESK WRITES THIS", nx + 150, ny + 174, S("how-2") + 0.9, 22, alpha=gone)

        # naming it
        sh.title("REVERSE PROXY", S("name-1") + 0.15)
        sh.ink(loop(dx + dw / 2, dy + dh / 2 - 20, 150, 110, grow=0.04), ACCENT, 6, S("name-2") + 0.3, 0.5,
               sh.hide(S("how-1")), double=False)

        # the forged request, passed along; then the same request, rewritten and turned away
        for s in self.sends:
            self.send(sh, s)

        # the back door: locked, so the desk cannot be skipped
        at = S("door-1")
        sh.dotted(BACK.path(), at=at + 0.2, dur=0.6, alpha=sh.hide(S("payoff-1")))
        sh.travel(BACK, at + 0.9, 1.0)
        lx, ly = 1217, 628
        sh.ink(arc(lx, ly - 18, 13, 180, 180), PEN, 5, at + 1.7, 0.2, double=False)
        sh.fill(rect(lx - 18, ly - 18, 36, 30, 4), WHITE, at + 1.8)
        sh.ink(rect(lx - 18, ly - 18, 36, 30, 4), PEN, 4, at + 1.8, 0.2, double=False)
        sh.cross(1150, 700, at + 1.9, ACCENT, 0.9, sh.hide(S("payoff-1")))
        sh.note("BACK DOOR: LOCKED", 1218, 780, at + 2.1, 28, "middle")

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        w1 = text_width("LET IN", 60)
        sh.text([("LET IN", ACCENT)], 120, 330, 60, at=S("payoff-1") + 0.4, alpha=fade, bold=1.6)
        sh.arrow(lines((152 + w1, 312, 226 + w1, 312)), S("payoff-1") + 0.8, col=GRAPHITE, width=4, alpha=fade)
        sh.text([("TURNED AWAY", PEN)], 245 + w1, 330, 60, at=S("payoff-1") + 1.0, alpha=fade, bold=1.6)
        sh.note("THE SAME FORGED NOTE, IN OUR TEST", 124, 392, S("payoff-1") + 1.0, 28, alpha=fade)
        sh.checklist((("SAME RULES FOR EVERY REQUEST", True), ("ONE PUBLIC DOOR, APP KEPT PRIVATE", True),
                      ("ONE SMALL APP ON A PRIVATE LINE", False)), 100, 320, S("where-1") + 0.2,
                     E("where-2") - S("where-1"), 56, 30)


if __name__ == "__main__":
    run(__file__, ReverseProxies)
