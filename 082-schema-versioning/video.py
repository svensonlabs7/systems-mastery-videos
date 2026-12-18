"""Skill 82 · Schema Versioning — "NaN hours". started_at kept its name but changed from text to a number, so old
records break the new code's math; give a new meaning a new name, stamp each record with a version, convert old ones
on read, and keep unknown fields. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

OLD = (140, 320, 640, 250)
NEW = (140, 660, 640, 250)
DASH = (1060, 320, 700, 380)


class SchemaVersioning(Video):
    start_cam = (1410, 520, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("cause-1"), 1.0)
        self.upd = S("hook-2")
        self.ver = S("how-2") + 0.6
        self.conv = S("how-2") + 2.4

    def record(self, sh, box, title, rows, at, alpha=1.0):
        x, y, w, h = box
        sh.board(x, y, w, h, at, title, alpha)
        for i, (k, v, col) in enumerate(rows):
            sh.text([(f"{k}: ", GRAPHITE), (v, col)], x + 30, y + 100 + i * 46, 30, at=at + 0.3 + i * 0.2,
                    alpha=alpha, bold=0.7)

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")

        # an old record and a new one
        versioned = t >= self.ver
        old_rows = [("order", "812", GRAPHITE), ("started_at", '"2026-10-10 17:48"', ACCENT if not phase2 else GRAPHITE)]
        new_rows = [("order", "941", GRAPHITE), ("started_at", "1792261713", PEN)]
        if versioned:
            old_rows.insert(0, ("version", "1", PEN))
            new_rows.insert(0, ("version", "2", PEN))
        if phase2 and t >= S("how-1") + 3.4:
            new_rows[-1] = ("started_unix", "1792261713", PEN)
        self.record(sh, OLD, "OLD RECORD", old_rows, S("cause-1") + 0.2)
        self.record(sh, NEW, "NEW RECORD", new_rows, S("cause-1") + 1.0)

        # the dashboard
        x, y, w, h = DASH
        sh.board(x, y, w, h, -2, "DASHBOARD: TIME TAKEN")
        broken = self.upd <= t < self.conv
        rows = (("ORDER 812", "NaNh NaNm" if broken else "8 DAYS AGO" if t >= self.conv else "2h 10m"),
                ("ORDER 877", "NaNh NaNm" if broken else "1h 05m"),
                ("ORDER 941", "8m 12s"))
        for i, (k, v) in enumerate(rows):
            if i == 2 and t < self.upd:
                continue
            sh.text([(f"{k}   ", GRAPHITE), (v, ACCENT if "NaN" in v else PEN)], x + 40, y + 110 + i * 60, 32,
                    alpha=1.0, bold=0.9)
        sh.note("SAME NAME, NEW MEANING", 460, 616, S("cause-1") + 3.0, 26, "middle", sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Schemas")

        # naming it; new name, version stamp, converter
        sh.title("SCHEMA VERSIONING", S("name-1") + 0.15)
        late = sh.hide(S("payoff-1"))
        sh.note("NEW MEANING? NEW NAME", 460, 616, S("how-1") + 3.4, 26, "middle", late)
        if t >= self.conv:
            sh.arrow(lines((OLD[0] + OLD[2] + 20, OLD[1] + 150, x - 20, y + 120)), self.conv - 0.4, 0.4, PEN, 4,
                     late)
            sh.note("CONVERT V1", (OLD[0] + OLD[2] + x) / 2, OLD[1] + 210, self.conv, 24, "middle", late)
        sh.note("UNKNOWN FIELDS: KEEP THEM", x + w / 2, y + h + 50, S("how-2") + 4.8, 24, "middle", late)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("CRASHED", ACCENT), ("  VS  ", GRAPHITE), ("8.3 DAYS OLD", PEN)], x + w / 2, y + h + 70, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("AN OLD RECORD, WITHOUT VS WITH A VERSION, IN OUR TEST", x + w / 2, y + h + 110, S("payoff-1") + 1.0,
                20, "middle", fade)
        sh.checklist((("RECORDS, MESSAGES, FILES, APIS", True), ("SAME NAME, SAME MEANING", True)),
                     x + 20, y + h + 60, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, SchemaVersioning)
