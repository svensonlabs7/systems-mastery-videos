"""Skill 72 · Encryption at Rest — "The stolen laptop". A drive pulled from a stolen laptop shows customers and keys
as plain bytes; with disk encryption the same bytes are noise without the key, though a running, unlocked machine
still reads them normally. See ../engine/sketch.py."""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

LAPTOP = (220, 420, 320, 220)
DRIVE = (760, 330, 920, 400)
PLAIN = ("customers.csv", "ana@mail.com, +1 555 0101", "ben@mail.com, +1 555 0144", "API_KEY=sk-live-8f3a...",
         "db_password=hunter2")
rng = random.Random(72)
NOISE = ["".join(rng.choice("0123456789abcdef") for _ in range(34)) for _ in range(5)]


class EncryptionAtRest(Video):
    start_cam = (520, 540, 1.4)

    def setup(self):
        S = self.S
        self.cam(FULL, S("hook-2"), 1.0)
        self.steal = S("hook-1") + 1.4
        self.pull = S("hook-2") + 1.2
        self.enc = S("how-1") + 1.2
        self.unlock = S("how-2") + 2.0

    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        x, y, w, h = LAPTOP

        # the laptop
        sh.ink(rect(x, y, w, h, 12), GRAPHITE, 5, -2)
        sh.ink(lines((x - 30, y + h + 10, x + w + 30, y + h + 10)), GRAPHITE, 6, -2)
        enc_on = t >= self.enc and t >= S("how-1")
        if enc_on:
            sh.ink(arc(x + w / 2, y + h / 2 - 18, 22, 180, 180), PEN, 7, double=False)
            sh.fill(rect(x + w / 2 - 30, y + h / 2 - 18, 60, 48, 6), PEN)
            sh.label("DISK ENCRYPTION: ON", x + w / 2, y + h + 60, None, 24, col=PEN)
        sh.stamp("STOLEN", x + w / 2, y - 40, self.steal, ACCENT, 30, alpha=sh.hide(S("name-1")))

        # the drive's raw bytes, as the thief reads them
        dx, dy, dw, dh = DRIVE
        sh.board(dx, dy, dw, dh, self.pull, "THE DRIVE, READ DIRECTLY")
        sh.dotted(lines((x + w + 10, y + h / 2, dx - 10, dy + dh / 2)), at=self.pull, dur=0.4)
        unlocked = self.unlock <= t < S("payoff-1")
        rows = NOISE if enc_on and not unlocked else PLAIN
        for i, r in enumerate(rows):
            col = GRAPHITE if rows is NOISE else (ACCENT if i >= 3 else GRAPHITE)
            sh.text([(r, col)], dx + 40, dy + 110 + i * 52, 28, at=self.pull + 0.3 + i * 0.2, bold=0.6)
        if unlocked:
            sh.note("UNLOCKED AND RUNNING: READABLE AS NORMAL", dx + dw / 2, dy + dh + 50, self.unlock, 24, "middle")
        sh.note("PLAIN, READABLE BYTES", dx + dw / 2, dy + dh + 50, S("cause-1") + 0.4, 26, "middle",
                sh.hide(S("name-1")))
        sh.title_block(S("cause-1") + 0.4, self.number, "Encryption at rest")

        # naming it; backups encrypted, keys elsewhere
        sh.title("ENCRYPTION AT REST", S("name-1") + 0.15)
        sh.note("BACKUPS TOO · KEYS KEPT ELSEWHERE", dx + dw / 2, dy + dh + 50, S("how-1") + 3.4, 24, "middle",
                sh.hide(self.unlock))
        sh.note("PROTECTS A LOST DISK, NOT A HACKED APP", dx + dw / 2, dy + dh + 90, S("how-2") + 4.6, 24, "middle",
                sh.hide(S("payoff-1")))

        # the payoff, then where it fits
        fade = sh.hide(S("where-1"))
        sh.text([("PLAIN: FOUND", ACCENT), ("  VS  ", GRAPHITE), ("ENCRYPTED: NOT FOUND", PEN)], dx + dw / 2, 830, 40,
                "middle", at=S("payoff-1") + 0.4, alpha=fade, bold=1.4)
        sh.note("A SECRET IN THE RAW BYTES OF A DISK IMAGE, IN OUR TEST", dx + dw / 2, 872, S("payoff-1") + 1.0, 20,
                "middle", fade)
        sh.checklist((("TURN IT ON EVERYWHERE: ONE SETTING", True), ("DON'T KEEP DATA YOU DON'T NEED", True)),
                     760, 780, S("where-1") + 0.2, E("where-2") - S("where-1"), 50, 26)


if __name__ == "__main__":
    run(__file__, EncryptionAtRest)
