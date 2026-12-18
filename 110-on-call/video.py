"""Skill 110 · On-Call — "Nine buzzes, one real". Eight false pages a night teach the responder to distrust the phone,
so the real outage waits half an hour; page only for what users feel, send the rest to a ticket, escalate to a
backup, and give the responder a runbook. See ../engine/sketch.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

NIGHT = (300, 1500, 640)                     # timeline: left, right, y
FALSE = [0.05, 0.14, 0.22, 0.33, 0.41, 0.52, 0.60, 0.71]
REAL = 0.80


class OnCall(Video):
    start_cam = (960, 540, 1.0)

    def setup(self):
        S = self.S
        self.a = (S("hook-1") + 0.4, S("hook-2") + 0.6)
        self.b = S("how-1") + 1.0
        self.esc = S("how-2") + 2.4

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        phase2 = t >= S("how-1")
        x0, x1, y = NIGHT
        sh.ink(lines((x0, y, x1, y)), GRAPHITE, 4, -2, double=False)
        sh.label("10 PM", x0, y + 50, -2, 24)
        sh.label("6 AM", x1, y + 50, -2, 24)
        sh.person(1640, 480, -2, "ON CALL", size=1.0)

        if not phase2:
            a0, a1 = self.a
            u = clamp((t - a0) / (a1 - a0))
            for f in FALSE:
                if u >= f:
                    sh.fill(rect(x0 + (x1 - x0) * f - 14, y - 90, 28, 70, 4), MK2, alpha=0.9)
                    sh.ink(rect(x0 + (x1 - x0) * f - 14, y - 90, 28, 70, 4), GRAPHITE, 2, double=False)
            if u >= REAL:
                rx = x0 + (x1 - x0) * REAL
                sh.fill(rect(rx - 18, y - 120, 36, 100, 4), ACCENT, alpha=0.9)
                late = prog(t, a1, 3.0)
                sh.ink(lines((rx, y - 140, rx + 260 * late, y - 140)), ACCENT, 6, double=False)
                sh.note("29 MIN TO RESPOND", rx + 130, y - 165, a1 + 1.0, 32, "middle")
            sh.text([("PAGES: " + str(sum(1 for f in FALSE if u >= f) + (u >= REAL)), ACCENT)], 900, 380, 40, "middle",
                    at=a0, bold=1.2, alpha=sh.hide(S("name-1")))
            sh.note("FALSE · FALSE · FALSE … REAL", 900, 440, S("cause-1") + 0.6, 28, "middle", sh.hide(S("name-1")))
        else:
            late = sh.hide(S("payoff-1"))
            rx = x0 + (x1 - x0) * REAL
            for f in FALSE:
                sh.fill(rect(x0 + (x1 - x0) * f - 12, y + 70, 24, 40, 4), MK1, self.b + f, alpha=late)
            sh.note("TICKETS, FOR THE MORNING", (x0 + x1) / 2, y + 150, self.b + 1.2, 24, "middle", late)
            sh.fill(rect(rx - 18, y - 120, 36, 100, 4), ACCENT, self.b + 0.8, alpha=late)
            sh.ink(lines((rx, y - 140, rx + 18, y - 140)), PEN, 6, self.b + 1.6, 0.3, late, double=False)
            sh.note("2 MIN", rx + 40, y - 150, self.b + 1.8, 34, alpha=late)
            sh.text([("PAGES: 1", PEN)], 900, 380, 40, "middle", at=self.b, alpha=late, bold=1.2)
            sh.person(1640, 760, self.esc - 0.4, "BACKUP", GRAPHITE, late, 0.8)
            sh.arrow(lines((1640, 600, 1640, 700)), self.esc, 0.4, PEN, 4, late)
            sh.note("NO ACK IN 5 MIN: ESCALATE", 1600, 920, self.esc + 0.2, 26, "middle", late)
            sh.ticket(1780, 420, 1.6, late * sh.show(S("how-2") + 4.6), "RUNBOOK", w=100)
        sh.title_block(S("cause-1") + 0.4, self.number, "On-call")
        sh.title("ON-CALL", S("name-1") + 0.15)

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("9 PAGES, 29 MIN", ACCENT), ("  VS  ", GRAPHITE), ("UNDER 1, 2 MIN", PEN)], 900, 380, 44, "middle",
                at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.checklist((("SOMEONE RESPONDS AFTER HOURS", True), ("REVIEW EVERY PAGE, FIX NOISY ALERTS", True)),
                     500, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 56, 28)


if __name__ == "__main__":
    run(__file__, OnCall)
