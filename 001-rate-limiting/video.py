"""Skill 1 · Rate Limiting — "The $4,800 morning". A runaway script floods an app overnight; a token bucket at the
door, the same night replayed, and a bill of $28.80. See ../engine/sketch.py for how videos are built."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
from sketch import *  # noqa: E402,F403

K = (720, 720)          # the checkpoint under the bucket
V, FLY = 620, 0.25      # request speed (px/s), token flight (s)
SLOT_Y = [572, 552, 532, 512, 492]
RINGS = {"login": (1020, 630, "5/MIN", 19, "LOG IN"), "signup": (1220, 630, "3/HR", 19, "SIGN UP"),
         "ai": (1120, 615, "$20/DAY", 14, "AI CALL")}


class RateLimiting(Video):
    start_cam = (1400, 330, 2.0)

    def setup(self):
        S, E = self.S, self.E
        self.cam(FULL, S("cause-1"), 1.0)
        self.cam((810, 652, 1.35), S("bucket-1"))
        self.cam(FULL, S("replay-1"))
        self.cam((990, 645, 2.0), S("where-1"))
        robot = Lane(*Lane.quad((322, 525), (430, 720), (520, 720)), K, (1092, 720))
        user = Lane(*Lane.quad((300, 870), (430, 730), (520, 720)), K, (1092, 720))
        self.k_robot, self.k_user = robot.dist_to(15), user.dist_to(15)
        steps = lambda a, b: [a + i * 0.05 for i in range(int(math.ceil((b - a) / 0.05)))]
        self.dots = [dict(lane=robot, k=self.k_robot, spawn=s, free=True) for s in steps(S("cause-2"), E("cause-3") + 0.2)]
        self.dots += [dict(lane=robot, k=self.k_robot, spawn=tk - self.k_robot / V, tk=tk)
                      for tk in (S("bucket-2") + 0.35, S("bucket-2") + 1.05)]
        self.dots += [dict(lane=robot, k=self.k_robot, spawn=s, tk=s + self.k_robot / V)
                      for s in steps(S("replay-2"), S("where-1") + 0.3)]
        self.users = [dict(lane=user, k=self.k_user, spawn=s, tk=s + self.k_user / V, user=True)
                      for s in (S("payoff-1") + 0.2, S("payoff-1") + 0.9)]
        self.A = self.bucket_a()
        self.B = self.bucket_b()

    # ---- the token buckets, simulated once from the cues
    def bucket_a(self):
        S, bk, count = self.S, dict(cx=720, changes=[], flights=[], falls=[], drops=[]), 0
        ev = [(S("bucket-1") + 0.6 + i * 0.16, 0, None) for i in range(5)]
        t = S("bucket-3") + 0.8
        while t < self.total:
            ev.append((t, 1, None))
            t += 1.0
        ev += [(d["tk"] - FLY, 2, d) for d in self.dots if not d.get("free")]
        for t, kind, d in sorted(ev, key=lambda e: (e[0], e[1])):
            if kind == 0:
                bk["falls"].append((t, count)); count += 1; bk["changes"].append((t, 1))
            elif kind == 1:
                if count < 5:
                    bk["drops"].append((t, count)); count += 1; bk["changes"].append((t, 1))
            elif count > 0:
                count -= 1; bk["changes"].append((t, -1)); bk["flights"].append((t, count)); d["pass"] = d["tk"]
            else:
                d["blocked"] = d["tk"]
        return bk

    def bucket_b(self):
        S, bk, count = self.S, dict(cx=880, changes=[], flights=[], falls=[], drops=[]), 0
        for i in range(5):
            t = S("payoff-2") + 0.35 + i * 0.12
            bk["falls"].append((t, count)); count += 1; bk["changes"].append((t, 1))
        ready = t + 0.15
        for u in self.users:
            grant = max(u["tk"], ready)
            count -= 1; bk["changes"].append((grant - FLY, -1)); bk["flights"].append((grant - FLY, count))
            u["pass"] = grant
            ready = grant + 0.45
        return bk

    def bill(self, t):
        S, E, big = self.S, self.E, 4800.0
        if t < S("cause-1"):
            return big
        if t < S("cause-2"):
            return big * (1 - ease_in_out(clamp((t - S("cause-1")) / 0.6)))
        if t < S("replay-1") + 0.2:
            return big * ease_in(clamp((t - S("cause-2")) / (E("cause-3") + 0.3 - S("cause-2"))))
        if t < S("replay-2"):
            return big * (1 - ease_in_out(clamp((t - S("replay-1") - 0.2) / 0.6)))
        return 28.8 * clamp((t - S("replay-2")) / (S("payoff-3") + 0.5 - S("replay-2")))

    def clock(self, t):
        S, E = self.S, self.E
        if t < S("cause-1"):
            m = 482
        elif t < S("cause-2"):
            m = 482 * (1 - clamp((t - S("cause-1")) / 0.6))
        elif t < S("replay-1") + 0.2:
            m = 480 * clamp((t - S("cause-2")) / (E("cause-3") + 0.3 - S("cause-2")))
        elif t < S("replay-2"):
            m = 480 * (1 - clamp((t - S("replay-1") - 0.2) / 0.6))
        else:
            m = 480 * clamp((t - S("replay-2")) / (S("payoff-3") + 0.5 - S("replay-2")))
        h, mm = divmod((23 * 60 + round(m)) % 1440, 60)
        return f"{(h + 11) % 12 + 1}:{mm:02d} {'AM' if h < 12 else 'PM'}"

    def dot(self, d, t):
        if t < d["spawn"]:
            return None
        dist = V * (t - d["spawn"])
        if "blocked" in d and t >= d["blocked"]:
            p = (t - d["blocked"]) / 0.5
            return None if p >= 1 else (K[0] - 70 * ease_out(p), K[1] + 55 * ease_out(p), ACCENT, 1 - p, 12)
        dd = dist
        if not d.get("free") and "pass" in d:
            dd = min(dist, d["k"]) if t < d["pass"] else d["k"] + V * (t - d["pass"])
        if dd > d["lane"].len:
            return None
        x, y = d["lane"].at(dd)
        alpha = min(clamp(dist / 40), clamp((d["lane"].len - dd) / 40))
        return x, y, PEN if d.get("user") else GRAPHITE, alpha, 15 if d.get("user") else 12

    # ---- the sheet
    def board(self, sh):
        S, E, t = self.S, self.E, sh.t
        money = lambda v: f"${v:,.2f}"
        v = self.bill(t)

        # the phone, drawn before the film starts; it buzzes once on the notification
        buzz, b0 = 0.0, S("hook-1") + 0.3
        if b0 <= t < b0 + 0.4:
            k, f = divmod((t - b0) / 0.05, 1)
            buzz = 6 * (f if int(k) % 2 == 0 else 1 - f)
        sh.phone(self.clock(t), "AI PROVIDER · NOW", money(v) + " CHARGED", buzz=buzz)

        # the bill: circled in orange when it lands, struck through when the night is replayed
        bill_fade = sh.hide(S("where-1") + 0.05, 0.3)
        sh.ink(loop(1255, 300, 250, 50, grow=0.04), ACCENT, 9, S("hook-2") + 0.75, 0.45, sh.hide(S("cause-1"), 0.2),
               double=False)
        sh.text("$4,800.00", 1470, 226, 48, "end", S("payoff-3") + 0.1, 0.04, bill_fade, bold=0.8)
        sh.ink(lines((1030, 232, 1482, 224)), ACCENT, 9, S("payoff-3") + 0.65, 0.3, bill_fade, double=False)
        sh.text(money(v), 1470, 305, 92, "end", alpha=bill_fade, bold=2.2,
                reveal=sh.write(money(v), S("hook-2") + 0.1, 0.05))
        sh.text("AI BILL · LAST NIGHT", 1470, 375, 30, "end", S("hook-2") + 0.6, alpha=bill_fade)
        sh.note("(EXAMPLE NUMBERS)", 1470, 412, S("hook-2") + 1.0, 26, "end", bill_fade, 0.025)

        # the sheet: ground line, the script, your app, the lane, the title block
        at = S("cause-1") + 0.3
        sh.guide(lines((60, 770, 1860, 770)), at, 0.5)
        sh.robot(250, 470, at + 0.1)
        sh.app(975, 520, at + 0.35)
        sh.dotted(Lane(*Lane.quad((322, 525), (430, 720), (520, 720)), (1080, 720)).path(), at=at + 1.1)
        sh.title_block(at + 1.4, self.number, "Rate limiting")
        sh.dimension(540, 1060, 672, "10,000 REQUESTS / MIN", S("cause-2") + 0.2, sh.hide(S("bucket-1") - 0.2))

        # naming it: the title, underlined twice, and the speed-limit sign
        sh.text("RATE LIMITING", 120, 172, 96, at=S("name-1") + 0.15, per=0.05, bold=2.4)
        for i, u in enumerate((lines((120, 236, 880, 228)), lines((140, 246, 860, 240)))):
            sh.ink(u, PEN, 4, S("name-1") + 0.85 + i * 0.12, 0.3, double=False)
        sh.sign(1360, 560, S("name-2"), "1/SEC", post_to=770)

        # the token bucket at the door: the hero, rendered in marker
        at = S("bucket-1")
        sh.bucket(720, at)
        sh.ink(lines((720, 700, 720, 740)), ACCENT, 9, at + 0.6, 0.3, double=False)
        cap_fade = sh.hide(S("where-1") + 0.05, 0.3)
        sh.note("CAP: 5 TOKENS", 586, 404, at + 0.95, anchor="end", alpha=cap_fade)
        sh.arrow(parse("M592 410 Q630 404 652 448"), at + 1.3, alpha=cap_fade)
        sh.note("1 TOKEN PER REQUEST", 720, 792, S("bucket-2") + 0.2, anchor="middle", alpha=sh.hide(S("replay-1")))
        at = S("bucket-3")
        sh.guide(lines((530, 330, 770, 330)), at, 0.25)
        sh.ink(parse("M560 330 L705 330 Q720 330 720 345 L720 386"), GRAPHITE, 5, at + 0.05, 0.4)
        sh.ink(lines((707, 388, 733, 388)), GRAPHITE, 5, at + 0.13, 0.4)
        sh.ink(lines((600, 330, 600, 306), (584, 304, 616, 304)), GRAPHITE, 3, at + 0.25, 0.25, double=False)
        sh.note("+1 EVERY SECOND", 748, 346, at + 0.4, 32)

        # the replayed night: the bucket holds, the extras are turned away
        fade_where = sh.hide(S("where-1") + 0.1)
        sh.text([("TOO MANY: TRY AGAIN IN 1 SECOND", PEN)], 720, 806, 34, "middle", S("replay-3") + 0.35, 0.03,
                fade_where, bold=0.5)
        sh.arrow(parse("M720 782 Q716 764 720 748"), S("replay-3") + 1.2, alpha=fade_where)
        sh.dimension(760, 1060, 672, "ABOUT 1 / SEC GETS IN", S("replay-3") + 2.2, fade_where)

        # the real user and their own bucket
        at = S("payoff-1")
        sh.person(250, 828, at, "A REAL USER")
        sh.dotted(Lane(*Lane.quad((300, 870), (430, 730), (520, 720))).path(), PEN, at=at + 0.15, dur=0.35)
        at = S("payoff-2")
        sh.bucket(880, at - 0.15, PEN, hero=False)
        sh.label("SCRIPT", 640, 520, at + 0.45, 34, "end", bold=0.8)
        sh.label("YOU", 880, 396, at + 0.65, 34, col=PEN, bold=0.8)

        # tokens in the buckets
        count = lambda bk: sum(d for when, d in bk["changes"] if when <= t)
        for bk in (self.A, self.B):
            for i in range(min(5, count(bk))):
                sh.coin(bk["cx"], SLOT_Y[i])

        # more doors, each with its own limit
        for i, (x, w) in enumerate(((995, 50), (1195, 50))):
            sh.ink(box(x, 680, w, 90, over=5), GRAPHITE, 4, S("where-1") + 0.7 + i * 0.15, 0.4)
        span = E("where-2") - S("where-2")
        for key, f in (("login", 0.05), ("signup", 0.36), ("ai", 0.66)):
            rx, ry, label, size, under = RINGS[key]
            at = S("where-2") + span * f
            sh.fill(circle(rx, ry, 36), PAPER, at, 0.1)
            sh.ink(circle(rx, ry, 36), ACCENT, 9, at, 0.35, double=False)
            sh.text(label, rx, ry + 1, size, "middle", at + 0.25, bold=0.5)
            sh.text(under, rx, 802, 21, "middle", at + 0.3, bold=0.4)
        sh.note("(EXAMPLE LIMITS)", 1120, 840, E("where-2") - 0.2, 19, "middle", per=0.02)

        # moving things: requests, money, tokens, drops
        for d in self.dots + self.users:
            s = self.dot(d, t)
            if s:
                sh.dot(s[0], s[1], s[4], s[2], s[3])
        for i, d in enumerate(self.dots):
            if d.get("free") and i % 4 == 0:
                p = (t - (d["spawn"] + d["lane"].len / V)) / 0.55
                if 0 <= p < 1:
                    q = ease_in(p)
                    sh.coin(lerp(1110, 1290, q), lerp(690, 340, q) - 120 * math.sin(math.pi * q), 0.45, 1 - p * 0.6)
        for bk in (self.A, self.B):
            for land, slot in bk["falls"]:
                p = (t - (land - 0.35)) / 0.35
                if 0 <= p < 1:
                    sh.coin(bk["cx"], lerp(300, SLOT_Y[slot], ease_in(p)))
            for leave, slot in bk["flights"]:
                p = (t - leave) / FLY
                if 0 <= p < 1:
                    q = ease_in(p)
                    sh.coin(lerp(bk["cx"], K[0], q), lerp(SLOT_Y[slot], K[1], q), lerp(1, 0.4, q))
        drop = parse("M0 -15 C6 -5 10 1 10 6 A10 10 0 0 1 -10 6 C-10 1 -6 -5 0 -15 Z")
        for land, slot in self.A["drops"]:
            p = (t - (land - 0.4)) / 0.4
            if 0 <= p < 1:
                sh.c.save()
                sh.c.translate(720, lerp(398, SLOT_Y[slot], ease_in(p)))
                sh.fill(drop, ACCENT)
                sh.ink(drop, GRAPHITE, 2.5, double=False)
                sh.c.restore()


if __name__ == "__main__":
    run(__file__, RateLimiting)
