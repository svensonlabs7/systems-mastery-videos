"""Skill 102 · API Versioning — "Price became amount". Renaming a field in place breaks every client that reads it;
adding the new field beside the old keeps them working, and a truly breaking change goes in version two while version
one keeps running until an announced date. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

API = (760, 360, 420, 300)
CLIENTS = [(260, 360, "MOBILE APP"), (260, 520, "PARTNER A"), (1600, 360, "PARTNER B"), (1600, 520, "PARTNER C")]


class ApiVersioning(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.rename = S("hook-2") + 0.6
        self.add = S("how-1") + 1.4
        self.v2 = S("how-2") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        x, y, w, h = API

        # the response
        sh.board(x, y, w, h, -2, "API RESPONSE: v1" if t < self.v2 else "v1 (STILL RUNNING)")
        rows = [("id", "812")]
        if not phase2:
            rows.append(("amount" if t >= self.rename else "price", "18.00"))
        else:
            rows.append(("price", "18.00"))
            if t >= self.add:
                rows.append(("amount", "18.00"))
        for i, (k, v) in enumerate(rows):
            col = ACCENT if (k == "amount" and not phase2) else PEN if k == "amount" else GRAPHITE
            sh.text([(f"{k}: ", col), (v, GRAPHITE)], x + 40, y + 110 + i * 50, 32, alpha=1.0, bold=0.9)

        # the clients
        broken = (not phase2) and t >= self.rename + 0.8
        for i, (cx, cy, name) in enumerate(CLIENTS):
            sh.fill(rect(cx - 110, cy - 50, 220, 100, 10), WHITE, -2)
            sh.ink(rect(cx - 110, cy - 50, 220, 100, 10), ACCENT if broken else GRAPHITE, 4, -2, double=False)
            sh.label(name, cx, cy - 10, -2, 24, bold=0.8)
            sh.label("PRICE: ???" if broken else "PRICE: 18.00", cx, cy + 26, None, 22,
                     col=ACCENT if broken else PEN)
            ax = x - 10 if cx < x else x + w + 10
            sh.dotted(lines((cx + (110 if cx < x else -110), cy, ax, y + 150)), at=-2)
        if broken:
            sh.stamp("ALL 4 BROKE", x + w / 2, y + h + 60, self.rename + 0.8, ACCENT, 28, alpha=sh.hide(S("name-1")))
        sh.note("YOU CAN'T UPDATE THEIR CODE", x + w / 2, y + h + 120, S("cause-1") + 2.4, 24, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "API versioning")
        sh.title("API VERSIONING", S("name-1") + 0.15)

        # phase two: version two beside version one, with a sunset date
        if t >= self.v2:
            late = sh.hide(S("payoff-1"))
            vx, vy = x + 80, y + h + 30
            sh.board(vx, vy, w - 160, 140, self.v2, "v2: amount ONLY", late)
            sh.note("v1 RETIRES: MARCH 1 (ANNOUNCED)", x + w / 2, vy + 180, self.v2 + 1.6, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("ADDED: ALL WORKING", PEN), ("  ·  ", GRAPHITE), ("RENAMED: BROKEN", ACCENT)], x + w / 2,
                y + h + 80, 36, "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.2)
        sh.checklist((("SOMEONE ELSE'S CODE DEPENDS ON IT", True), ("YOU SHIP EVERY CLIENT: OVERKILL", False)),
                     x - 40, y + h + 50, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, ApiVersioning)
