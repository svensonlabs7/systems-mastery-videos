"""The shared engine for the skills explainer videos, in the Conceptual Sketch style.

A video is a folder with a `script.json` (narration phrases, effects, the closing line) and a `video.py` that subclasses
`Video` and draws its board as a function of time. This module does the rest: voices the narration with local Kokoro
(cached by text), lays the phrases out as cues, draws every frame with Skia, mixes voice and effects, and encodes an
MP4 with FFmpeg, normalised to -16 LUFS.

The look is an industrial-design concept sheet: paper with tooth, faint construction lines drawn first, a confident
graphite line over them, grey marker shading under a top-left light, ONE orange accent marker, and ballpoint-blue
annotations in an architect's hand.

  ~/.cache/hf-tts/bin/python NNN-slug/video.py                  # render NNN-slug/NNN-slug.mp4
  ~/.cache/hf-tts/bin/python NNN-slug/video.py --stills 5,22    # PNG frames for review

The interpreter at ~/.cache/hf-tts has skia-python, numpy, kokoro-onnx and soundfile. It lives at a short path
because espeak-ng (Kokoro's phonemizer) truncates long data paths.
"""
import argparse
import json
import math
import re
import subprocess
from pathlib import Path

import numpy as np
import skia

ENGINE = Path(__file__).resolve().parent
W, H, FPS, SR = 1920, 1080, 30, 48000
KOKORO = Path.home() / ".cache/hyperframes/tts"  # model and voices, downloaded once by `hyperframes tts`

# ---- palette ----------------------------------------------------------------------------------------------------------
PAPER, GRAPHITE, GUIDE = "#FAFAF7", "#4A4A4A", "#B9BDC3"   # marker paper, graphite line, construction line
MK1, MK2, MK3 = "#C9CDD2", "#9EA3A9", "#6E737A"            # cool grey markers, light to dark
PEN, ACCENT, ACCENT_DARK, WHITE = "#2F4BA8", "#FF6A2B", "#C2471A", "#FFFFFF"  # ballpoint, the one accent, gouache


def color(hexs, a=1.0):
    h = hexs.lstrip("#")
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(round(255 * max(0.0, min(1.0, a)))))


clamp = lambda x, a=0.0, b=1.0: min(b, max(a, x))
lerp = lambda a, b, p: a + (b - a) * p
ease_out = lambda p: 1 - (1 - p) ** 3
ease_in = lambda p: p * p
ease_in_out = lambda p: 2 * p * p if p < 0.5 else 1 - (-2 * p + 2) ** 2 / 2


def prog(t, start, dur):
    return clamp((t - start) / dur) if dur > 0 else float(t >= start)


# ---- paths ----------------------------------------------------------------------------------------------------------
def parse(d):
    """The SVG path commands the drawings use: M L Q C A Z, absolute."""
    tok = re.findall(r"[MLQCAZ]|-?\d*\.?\d+", d)
    p, i, cmd = skia.Path(), 0, None
    nums = lambda n: [float(v) for v in tok[i:i + n]]
    while i < len(tok):
        if tok[i] in "MLQCAZ":
            cmd = tok[i]
            i += 1
            if cmd == "Z":
                p.close()
                continue
        if cmd == "M":
            p.moveTo(*nums(2)); i += 2; cmd = "L"
        elif cmd == "L":
            p.lineTo(*nums(2)); i += 2
        elif cmd == "Q":
            p.quadTo(*nums(4)); i += 4
        elif cmd == "C":
            p.cubicTo(*nums(6)); i += 6
        elif cmd == "A":
            rx, ry, rot, large, sweep, x, y = nums(7); i += 7
            p.arcTo(rx, ry, rot, skia.Path.ArcSize.kLarge_ArcSize if large else skia.Path.ArcSize.kSmall_ArcSize,
                    skia.PathDirection.kCW if sweep else skia.PathDirection.kCCW, x, y)
    return p


def rect(x, y, w, h, r=0):
    p = skia.Path()
    p.addRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    return p


def circle(cx, cy, r):
    p = skia.Path()
    p.addCircle(cx, cy, r)
    return p


def oval(cx, cy, rx, ry):
    p = skia.Path()
    p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry))
    return p


def half_oval(cx, cy, rx, ry, front=True):
    """The near (lower) or far (upper) half of an ellipse seen from above."""
    p = skia.Path()
    p.addArc(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry), 0 if front else 180, 180)
    return p


def arc(cx, cy, r, start, sweep):
    p = skia.Path()
    p.addArc(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), start, sweep)
    return p


def lines(*segments, over=0.0):
    """Straight strokes, each overshooting its ends by `over` px the way a fast sketch line runs past the corner."""
    p = skia.Path()
    for x1, y1, x2, y2 in segments:
        L = math.hypot(x2 - x1, y2 - y1) or 1
        ux, uy = (x2 - x1) / L * over, (y2 - y1) / L * over
        p.moveTo(x1 - ux, y1 - uy)
        p.lineTo(x2 + ux, y2 + uy)
    return p


def box(x, y, w, h, over=10):
    return lines((x, y, x + w, y), (x + w, y, x + w, y + h), (x + w, y + h, x, y + h), (x, y + h, x, y), over=over)


def poly(*pts, closed=True):
    p = skia.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
    return p


def loop(cx, cy, rx, ry, start=200, sweep=390, grow=0.05):
    """An open marker loop around something, overshooting its own start like a quick circling gesture."""
    p = skia.Path()
    n = 48
    for i in range(n + 1):
        a = math.radians(start + sweep * i / n)
        k = 1 + grow * i / n
        pt = (cx + rx * k * math.cos(a), cy + ry * k * math.sin(a))
        p.moveTo(*pt) if i == 0 else p.lineTo(*pt)
    return p


def trim(path, p):
    """The first `p` of the path's length, across all its contours: a pen drawing the stroke."""
    m, lengths = skia.PathMeasure(path, False), []
    while True:
        lengths.append(m.getLength())
        if not m.nextContour():
            break
    left, out, m = p * sum(lengths), skia.Path(), skia.PathMeasure(path, False)
    for L in lengths:
        if left <= 0:
            break
        m.getSegment(0, min(L, left), out, True)
        left -= L
        m.nextContour()
    return out


class Lane:
    """A route a moving thing follows at constant speed: points joined by straight runs (sample curves into points)."""

    def __init__(self, *pts):
        self.pts = list(pts)
        self.cum = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + math.dist(a, b))
        self.len = self.cum[-1]

    @staticmethod
    def quad(p0, c, p1, n=14):
        return [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * c[0] + s * s * p1[0],
                 (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * c[1] + s * s * p1[1]) for s in (i / n for i in range(n + 1))]

    def at(self, d):
        d = clamp(d, 0, self.len)
        i = 1
        while i < len(self.cum) - 1 and self.cum[i] < d:
            i += 1
        p = clamp((d - self.cum[i - 1]) / ((self.cum[i] - self.cum[i - 1]) or 1))
        return lerp(self.pts[i - 1][0], self.pts[i][0], p), lerp(self.pts[i - 1][1], self.pts[i][1], p)

    def dist_to(self, idx):
        """Distance along the lane to point number `idx`."""
        return self.cum[idx]

    def path(self):
        return poly(*self.pts, closed=False)


# ---- type -------------------------------------------------------------------------------------------------------------
FACES = {"hand": skia.Typeface.MakeFromFile(str(ENGINE / "fonts/ArchitectsDaughter-Regular.ttf")),
         "sans": skia.Typeface.MakeFromFile(str(ENGINE / "fonts/Nunito-ExtraBold.ttf"))}
_fonts = {}


def font(size, face="hand"):
    if (size, face) not in _fonts:
        f = skia.Font(FACES[face], size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _fonts[size, face] = f
    return _fonts[size, face]


def text_width(s, size, face="hand"):
    return font(size, face).measureText(s)


# ---- the media ----------------------------------------------------------------------------------------------------------
WOBBLE = skia.DiscretePathEffect.Make(14, 0.9, 7)
WOBBLE_2 = skia.DiscretePathEffect.Make(11, 1.4, 23)
DOTTED = skia.DashPathEffect.Make([2, 18], 0)
CENTER = skia.DashPathEffect.Make([30, 9, 4, 9], 0)  # dash-dot centre line


def _tooth():
    rng = np.random.default_rng(11)
    a = (np.clip(rng.random((256, 256)) - 0.55, 0, 1) * 70).astype(np.uint8)  # sparse darker specks of tooth
    img = np.zeros((256, 256, 4), np.uint8)
    img[..., 0:3] = 90
    img[..., 3] = a
    return skia.Image.fromarray(img).makeShader(skia.TileMode.kRepeat, skia.TileMode.kRepeat)


TOOTH = _tooth()
GHOSTS = [parse(d) for d in ("M160 340 C260 300 360 380 470 330 C560 290 640 300 700 350",
                             "M1180 860 C1260 830 1350 900 1460 850", "M520 960 C600 930 700 990 780 950")]


class Sheet:
    """One frame's drawing surface. Every reveal is a function of `t`: pass `at` (seconds) to draw something in."""

    def __init__(self, c, t):
        self.c, self.t = c, t

    # -- timing
    def draw(self, at, dur=0.5):
        return ease_in_out(prog(self.t, at, dur))

    def sketch(self, at, dur=0.3):
        return ease_out(prog(self.t, at, dur))

    def write(self, s, at, per=0.035, dur=0):
        return prog(self.t, at, dur or max(0.25, len(s) * per))

    def swipe(self, at, dur=0.45):
        return ease_in_out(prog(self.t, at, dur))

    def show(self, at, dur=0.2):
        return 1 - (1 - prog(self.t, at, dur)) ** 2

    def hide(self, at, dur=0.25):
        return 1 - prog(self.t, at, dur) ** 2

    def between(self, at, until, dur=0.25):
        """Visible from `at` (fading in) until `until` (fading out)."""
        return min(self.show(at, dur), self.hide(until, dur))

    # -- primitives
    def _stroke(self, path, col, width, alpha, effect, cap=skia.Paint.kRound_Cap):
        self.c.drawPath(path, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=width,
                                         StrokeCap=cap, StrokeJoin=skia.Paint.kRound_Join, Color=color(col, alpha),
                                         PathEffect=effect))

    def ink(self, path, col=GRAPHITE, width=6, at=None, dur=0.5, alpha=1.0, double=True, reveal=None):
        """A pen line; heavy lines get a second, lighter pass slightly off the first, as a fast hand leaves them."""
        r = reveal if reveal is not None else (1.0 if at is None else self.draw(at, dur))
        if r <= 0 or alpha <= 0:
            return
        p = path if r >= 1 else trim(path, r)
        self._stroke(p, col, width, alpha, WOBBLE)
        if double and width >= 4:
            self.c.save()
            self.c.translate(1.6, -1.3)
            self._stroke(p, col, width * 0.42, alpha * 0.45, WOBBLE_2)
            self.c.restore()

    def guide(self, path, at=None, dur=0.3, alpha=1.0, centre=False):
        """A construction line: thin, light, ruler-straight, left in on purpose."""
        r = 1.0 if at is None else self.sketch(at, dur)
        if r <= 0 or alpha <= 0:
            return
        self._stroke(path if r >= 1 else trim(path, r), GUIDE, 1.6, alpha, CENTER if centre else None,
                     skia.Paint.kButt_Cap)

    def dotted(self, path, col=GRAPHITE, width=5, at=None, dur=0.6, alpha=1.0):
        """A dotted route, pulled across the sheet left to right."""
        r = 1.0 if at is None else prog(self.t, at, dur)
        if r <= 0 or alpha <= 0:
            return
        b = path.getBounds()
        self.c.save()
        self.c.clipRect(skia.Rect.MakeLTRB(b.left() - 10, -10000, b.left() + b.width() * r + 10, 10000))
        self._stroke(path, col, width, alpha, DOTTED)
        self.c.restore()

    def marker(self, path, col=MK1, at=None, dur=0.45, alpha=1.0, angle=-38, width=24, gap=15):
        """Grey marker in overlapping diagonal streaks, clipped to the shape, swiped on left to right."""
        r = 1.0 if at is None else self.swipe(at, dur)
        if r <= 0 or alpha <= 0:
            return
        b, c = path.getBounds(), self.c
        c.save()
        c.clipPath(path, skia.ClipOp.kIntersect, True)
        c.clipRect(skia.Rect.MakeLTRB(b.left() - 2, b.top() - 200, b.left() + b.width() * r + 2, b.bottom() + 200))
        tilt = math.tan(math.radians(angle)) * (b.height() + 60)
        x, k = b.left() - abs(tilt) - width, 0
        while x < b.right() + abs(tilt) + width:
            a = alpha * (0.42 + 0.16 * ((k * 7919) % 5) / 4)  # streaks overlap unevenly, like a chisel tip
            self._stroke(lines((x, b.bottom() + 30, x + tilt, b.top() - 30)), col, width, a, None,
                         skia.Paint.kButt_Cap)
            x += gap
            k += 1
        c.restore()

    def fill(self, path, col, at=None, dur=0.15, alpha=1.0):
        a = alpha * (1.0 if at is None else self.show(at, dur))
        if a > 0:
            self.c.drawPath(path, skia.Paint(AntiAlias=True, Color=color(col, a)))

    def text(self, runs, x, y, size, anchor="start", at=None, per=0.035, alpha=1.0, face="hand", bold=0.0,
             reveal=None):
        """Runs of (string, colour) on one line, centred vertically on y and written left to right.
        `bold` thickens the thin pen lettering by stroking its outline, the way a heading is gone over twice."""
        if isinstance(runs, str):
            runs = [(runs, GRAPHITE)]
        whole = "".join(s for s, _ in runs)
        r = reveal if reveal is not None else (1.0 if at is None else self.write(whole, at, per))
        if r <= 0 or alpha <= 0:
            return
        f = font(size, face)
        widths = [f.measureText(s) for s, _ in runs]
        total = sum(widths)
        m = f.getMetrics()
        base = y - (m.fAscent + m.fDescent) / 2
        x0 = x - (total if anchor == "end" else total / 2 if anchor == "middle" else 0)
        c = self.c
        c.save()
        if r < 1:
            c.clipRect(skia.Rect.MakeLTRB(x0 - 12, base + m.fAscent - 30, x0 + total * r, base + m.fDescent + 30))
        for (s, col), w in zip(runs, widths):
            paint = skia.Paint(AntiAlias=True, Color=color(col, alpha))
            if bold:
                paint.setStyle(skia.Paint.kStrokeAndFill_Style)
                paint.setStrokeWidth(bold)
                paint.setStrokeJoin(skia.Paint.kRound_Join)
            c.drawString(s, x0, base, f, paint)
            x0 += w
        c.restore()

    def note(self, s, x, y, at=None, size=30, anchor="start", alpha=1.0, per=0.03):
        """A ballpoint annotation in the architect's hand."""
        self.text([(s, PEN)], x, y, size, anchor, at, per, alpha)

    def label(self, s, x, y, at=None, size=32, anchor="middle", alpha=1.0, col=GRAPHITE, bold=0.6):
        self.text([(s, col)], x, y, size, anchor, at, alpha=alpha, bold=bold)

    def arrow(self, path, at=None, dur=0.3, col=PEN, width=3, alpha=1.0):
        """A leader line whose head lands when the line arrives."""
        r = 1.0 if at is None else self.draw(at, dur)
        if r <= 0 or alpha <= 0:
            return
        self.ink(path, col, width, reveal=r, alpha=alpha, double=False)
        if r >= 0.95:
            m = skia.PathMeasure(path, False)
            end, tan = m.getPosTan(m.getLength())
            ang = math.atan2(tan.y(), tan.x())
            for s in (2.6, -2.6):
                a = ang + math.pi + s * 0.2
                self.ink(lines((end.x(), end.y(), end.x() + 16 * math.cos(a), end.y() + 16 * math.sin(a))), col,
                         width, alpha=alpha, double=False)

    def dimension(self, x1, x2, y, label, at=None, alpha=1.0):
        """A dimension line with ticks and its value written above it, as on a drawing."""
        r = 1.0 if at is None else self.draw(at, 0.5)
        if r <= 0 or alpha <= 0:
            return
        self.ink(lines((x1, y, x2, y)), PEN, 2.5, reveal=r, alpha=alpha, double=False)
        for x in (x1, x2):
            self.ink(lines((x - 7, y + 9, x + 7, y - 9)), PEN, 3, reveal=r, alpha=alpha, double=False)
        self.text([(label, PEN)], (x1 + x2) / 2, y - 26, 30, "middle", alpha=alpha, reveal=clamp(r * 1.2 - 0.2))

    def dot(self, x, y, r=12, col=GRAPHITE, alpha=1.0):
        if alpha > 0:
            self.c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=color(col, alpha)))

    def coin(self, x, y, s=1.0, alpha=1.0):
        """A token: an orange marker disc with its edge, a graphite outline and a gouache highlight."""
        c = self.c
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        for dy, col in ((5, ACCENT_DARK), (0, ACCENT)):
            r = skia.Rect.MakeLTRB(-46, dy - 11, 46, dy + 11)
            c.drawOval(r, skia.Paint(AntiAlias=True, Color=color(col, alpha)))
            c.drawOval(r, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2.5,
                                     Color=color(GRAPHITE, alpha)))
        hl = skia.Path()
        hl.addArc(skia.Rect.MakeLTRB(-34, -8, 34, 8), 200, 50)
        self._stroke(hl, WHITE, 3, 0.85 * alpha, None)
        c.restore()

    def ticket(self, x, y, s=1.0, alpha=1.0, mark=None, fill_col=WHITE, w=56, h=40):
        """A small paper slip (a message, an order, a job), centred on (x, y); `mark` writes a short label on it."""
        c = self.c
        c.save()
        c.translate(x, y)
        c.scale(s, s)
        r = rect(-w / 2, -h / 2, w, h, 4)
        self.fill(r, fill_col, alpha=alpha)
        self.ink(r, GRAPHITE, 3, alpha=alpha, double=False)
        if mark:
            self.text([(mark, GRAPHITE)], 0, 1, 20, "middle", alpha=alpha, bold=0.4)
        else:
            self.ink(lines((-w / 2 + 10, -4, w / 2 - 10, -4), (-w / 2 + 10, 8, w / 2 - 22, 8)), MK3, 2.5,
                     alpha=alpha, double=False)
        c.restore()

    def title(self, s, at, x=120, y=172, alpha=1.0):
        """The naming moment: the topic written large, then underlined twice in ballpoint."""
        self.text(s, x, y, 96, at=at, per=0.05, alpha=alpha, bold=2.4)
        w, done = text_width(s, 96), at + len(s) * 0.05 + 0.1
        for i, (dy, inset) in enumerate(((64, 0), (74, 20))):
            self.ink(lines((x + inset, y + dy, x + w + 20 - inset, y + dy - 8)), PEN, 4, done + i * 0.12, 0.3, alpha,
                     double=False)

    def check(self, cx, cy, at=None, col=PEN, size=1.0, alpha=1.0, width=5):
        self.ink(poly((cx - 16 * size, cy), (cx - 4 * size, cy + 13 * size), (cx + 20 * size, cy - 16 * size),
                      closed=False), col, width, at, 0.25, alpha, double=False)

    def cross(self, cx, cy, at=None, col=ACCENT, size=1.0, alpha=1.0, width=6):
        s = 15 * size
        self.ink(lines((cx - s, cy - s, cx + s, cy + s), (cx + s, cy - s, cx - s, cy + s)), col, width, at, 0.25,
                 alpha, double=False)

    def sticky(self, x, y, w, h, at, alpha=1.0, rot=-4):
        """An orange sticky note (the hero copy of something), slightly rotated, with a folded corner."""
        c = self.c
        c.save()
        c.rotate(rot, x + w / 2, y + h / 2)
        body = poly((x, y), (x + w, y), (x + w, y + h - 26), (x + w - 26, y + h), (x, y + h))
        self.fill(body, PAPER, at, alpha=alpha)
        self.marker(body, ACCENT, at + 0.25, 0.45, 0.75 * alpha)
        self.ink(body, GRAPHITE, 4, at, 0.45, alpha)
        self.ink(poly((x + w, y + h - 26), (x + w - 22, y + h - 22), (x + w - 26, y + h), closed=False), GRAPHITE,
                 3, at + 0.35, 0.2, alpha, double=False)
        c.restore()

    def stamp(self, s, x, y, at, col=ACCENT, size=34, rot=-8, alpha=1.0):
        """A rubber-stamp word: an outlined box with the word in it, set at an angle; it lands, it is not written."""
        a = alpha * self.show(at, 0.12)
        if a <= 0:
            return
        c = self.c
        w = text_width(s, size) + 34
        c.save()
        c.rotate(rot, x, y)
        k = 1 + 0.25 * (1 - ease_out(prog(self.t, at, 0.18)))
        c.translate(x, y)
        c.scale(k, k)
        self.ink(rect(-w / 2, -size * 0.75, w, size * 1.5, 8), col, 5, alpha=a, double=False)
        self.text([(s, col)], 0, 2, size, "middle", alpha=a, bold=1.4)
        c.restore()

    def travel(self, lane, t0, dur, what="dot", col=GRAPHITE, reverse=False, mark=None, size=1.0):
        """A thing moving along `lane` between t0 and t0 + dur: a request dot, a paper ticket, or a coin."""
        p = (self.t - t0) / dur
        if not 0 <= p < 1:
            return
        x, y = lane.at(lane.len * (1 - p if reverse else p))
        if what == "dot":
            self.dot(x, y, 12 * size, col)
        elif what == "coin":
            self.coin(x, y, 0.45 * size)
        else:
            self.ticket(x, y, 0.75 * size, mark=mark, fill_col=WHITE if col == GRAPHITE else col)

    def checklist(self, items, x, y, at, span, dy=50, size=30, alpha=1.0):
        """Where it fits and where it does not: (text, ok) rows, each ticked or crossed as it is said."""
        for i, (s, ok) in enumerate(items):
            a = at + i * span / max(1, len(items))
            (self.check if ok else self.cross)(x + 20, y + i * dy, a, PEN if ok else ACCENT, 0.9, alpha)
            self.note(s, x + 55, y + i * dy, a + 0.1, size, alpha=alpha)

    def stat(self, value, sub, at, x=1470, y=300, size=88, loop_until=None, strike_at=None, new=None, new_at=None):
        """The number that hurts, written large and circled in orange; later struck through and answered."""
        self.text(value, x, y, size, "end", at, 0.05, bold=2.2)
        w = text_width(value, size)
        if loop_until is not None:
            self.ink(loop(x - w / 2, y - 4, w / 2 + 30, size * 0.58, grow=0.04), ACCENT, 9, at + 0.6, 0.45,
                     self.hide(loop_until, 0.2), double=False)
        self.text(sub, x, y + 68, 32, "end", at + 0.4)
        if strike_at is not None:
            self.ink(lines((x - w - 12, y + 2, x + 10, y - 8)), ACCENT, 9, strike_at, 0.35, double=False)
        if new:
            self.text([(new, PEN)], x, y + 132, 64, "end", new_at, 0.05, bold=1.6)

    # -- props: each draws its construction, then its line, then its marker, starting at `at`
    def phone(self, clock, notif_title, notif_line, x=1540, y=110, buzz=0.0, notif_alpha=1.0, screen=None):
        c = self.c
        self.guide(lines((x, y - 32, x, y + 472), (x + 240, y - 32, x + 240, y + 472), (x - 32, y, x + 272, y),
                         (x - 32, y + 440, x + 272, y + 440)))
        self.guide(lines((x + 120, y - 44, x + 120, y + 484)), centre=True)
        self.marker(rect(x + 18, y + 18, 240, 440, 36), MK1, alpha=0.9)
        c.save()
        c.translate(buzz, 0)
        body = rect(x, y, 240, 440, 36)
        self.fill(body, PAPER)
        self.ink(body, GRAPHITE, 6)
        self.fill(rect(x + 85, y + 16, 70, 12, 6), GRAPHITE)
        self.text(clock, x + 120, y + 90, 46, "middle", bold=1.0)
        self.text("TUESDAY", x + 120, y + 136, 20, "middle")
        if screen:
            screen(self, x, y)
        elif notif_alpha > 0:
            card = rect(x + 12, y + 178, 216, 98, 16)
            self.fill(card, WHITE, alpha=notif_alpha)
            self.ink(card, GRAPHITE, 3, alpha=notif_alpha, double=False)
            self.fill(circle(x + 34, y + 204, 8), ACCENT, alpha=notif_alpha)
            self.text(notif_title, x + 50, y + 205, 17, alpha=notif_alpha)
            self.text(notif_line, x + 26, y + 242, 20, alpha=notif_alpha, bold=0.6)
        c.restore()

    def app(self, x, y, at, label="YOUR APP", w=290, h=250, col=GRAPHITE, ground=True, alpha=1.0):
        """'Your app' as a little building in front elevation; (x, y) is the top-left of its wall."""
        cx, rise = x + w / 2, 90 * w / 290
        self.guide(lines((x, y - rise - 20, x, y + h + 30), (x + w, y - rise - 20, x + w, y + h + 30),
                         (x - 45, y, x + w + 45, y)), at, alpha=alpha)
        self.guide(lines((cx, y - rise - 34, cx, y + h + 30)), at + 0.05, centre=True, alpha=alpha)
        self.ink(lines((x, y, x + w, y), (x, y, x, y + h), (x + w, y, x + w, y + h), over=10), col, 6, at + 0.25,
                 alpha=alpha)
        self.ink(lines((x - 20, y, cx, y - rise), (cx, y - rise, x + w + 20, y), over=12), col, 6, at + 0.35, 0.4,
                 alpha=alpha)
        if ground:
            self.ink(lines((x - 75, y + h, x + w + 75, y + h), over=14), col, 6, at + 0.4, 0.4, alpha=alpha)
        dw, dh = 70 * w / 290, 120 * h / 250
        self.ink(box(cx - dw / 2, y + h - dh, dw, dh, over=6), col, 4, at + 0.55, 0.35, alpha=alpha)
        self.marker(rect(cx - dw / 2 + 3, y + h - dh + 3, dw - 6, dh - 6), MK2, at + 0.85, 0.3, alpha)
        self.marker(poly((x + w, y + 6), (x + w + 49, y + 36), (x + w + 49, y + h), (x + w, y + h)), MK1,
                    at + 0.9, alpha=alpha)
        if label:
            self.label(label, cx, y + 48, at + 0.7, size=int(40 * min(1, w / 290)), bold=1.2, alpha=alpha)

    def robot(self, cx, y, at, label="RUNAWAY SCRIPT", col=GRAPHITE, alpha=1.0):
        """A script that runs by itself: a robot head, its top edge at y."""
        self.guide(lines((cx - 100, y, cx + 100, y), (cx - 100, y + 110, cx + 100, y + 110), (cx - 70, y - 30,
                         cx - 70, y + 140), (cx + 70, y - 30, cx + 70, y + 140)), at, alpha=alpha)
        self.guide(lines((cx, y - 66, cx, y + 170)), at + 0.05, centre=True, alpha=alpha)
        self.ink(rect(cx - 70, y, 140, 110, 24), col, 6, at + 0.2, 0.45, alpha=alpha)
        for i, p in enumerate([lines((cx, y, cx, y - 28)), circle(cx, y - 38, 10), circle(cx - 28, y + 45, 9),
                               circle(cx + 28, y + 45, 9), lines((cx - 28, y + 80, cx + 28, y + 80))]):
            self.ink(p, col, 3, at + 0.45 + i * 0.05, 0.3, alpha=alpha, double=False)
        self.fill(circle(cx - 28, y + 45, 6), col, at + 0.7, alpha=alpha)
        self.fill(circle(cx + 28, y + 45, 6), col, at + 0.7, alpha=alpha)
        self.marker(oval(cx + 16, y + 128, 80, 10), MK1, at + 0.8, alpha=alpha)
        if label:
            self.label(label, cx, y + 158, at + 0.6, size=30, col=col, alpha=alpha)

    def person(self, cx, y, at, label=None, col=PEN, alpha=1.0, size=1.0):
        """A person in ballpoint: head and shoulders, the head's centre at (cx, y)."""
        self.ink(circle(cx, y, 24 * size), col, 5, at, 0.4, alpha=alpha)
        self.ink(parse(f"M{cx - 45 * size} {y + 72 * size} Q{cx} {y + 22 * size} {cx + 45 * size} {y + 72 * size}"),
                 col, 5, at + 0.12, 0.4, alpha=alpha)
        if label:
            self.label(label, cx, y + 117 * size, at + 0.4, size=32, col=col, alpha=alpha)

    def server(self, x, y, at, label=None, w=150, h=190, lights=(GRAPHITE, GRAPHITE, GRAPHITE), alpha=1.0,
               col=GRAPHITE):
        """A server box with three drive slots and their status lights; (x, y) is its top-left."""
        self.guide(lines((x - 30, y, x + w + 30, y), (x - 30, y + h, x + w + 30, y + h), (x, y - 30, x, y + h + 30),
                         (x + w, y - 30, x + w, y + h + 30)), at, alpha=alpha)
        self.marker(poly((x + w, y + 6), (x + w + 30, y + 26), (x + w + 30, y + h), (x + w, y + h)), MK1, at + 0.7,
                    alpha=alpha)
        self.ink(box(x, y, w, h, over=8), col, 6, at + 0.15, 0.45, alpha=alpha)
        for i in range(3):
            sy = y + 30 + i * (h - 40) / 3
            self.ink(lines((x + 18, sy + 18, x + w - 48, sy + 18)), col, 3, at + 0.45 + i * 0.06, 0.25,
                     alpha=alpha, double=False)
            self.fill(circle(x + w - 26, sy + 18, 8), lights[i], at + 0.6 + i * 0.05, alpha=alpha)
        if label:
            self.label(label, x + w / 2, y + h + 34, at + 0.55, size=28, col=col, alpha=alpha)

    def db(self, cx, y, at, label=None, rx=80, ry=18, h=120, alpha=1.0, col=GRAPHITE, hero=False):
        """A database cylinder in three-quarter view; y is the centre of its top ellipse."""
        self.guide(lines((cx, y - 50, cx, y + h + 50)), at, centre=True, alpha=alpha)
        self.guide(half_oval(cx, y + h, rx, ry, front=False), at + 0.05, alpha=alpha)
        body = poly((cx - rx, y), (cx + rx, y), (cx + rx, y + h), (cx - rx, y + h))
        self.marker(body, MK1, at + 0.6, alpha=alpha * (0.6 if hero else 0.35))
        if hero:
            self.marker(poly((cx + rx * 0.45, y), (cx + rx, y), (cx + rx, y + h), (cx + rx * 0.45, y + h)), MK2,
                        at + 0.7, alpha=alpha)
        self.marker(oval(cx + 24, y + h + 16, rx + 10, ry * 0.7), MK1, at + 0.75, alpha=alpha)
        self.ink(oval(cx, y, rx, ry), col, 6, at + 0.15, 0.4, alpha=alpha)
        self.ink(lines((cx - rx, y, cx - rx, y + h), (cx + rx, y, cx + rx, y + h)), col, 6, at + 0.3, 0.35,
                 alpha=alpha)
        self.ink(half_oval(cx, y + h, rx, ry), col, 6, at + 0.4, 0.3, alpha=alpha)
        self.ink(half_oval(cx, y + h * 0.45, rx, ry), col, 3, at + 0.5, 0.3, alpha=alpha, double=False)
        if label:
            self.label(label, cx, y + h + 58, at + 0.5, size=28, col=col, alpha=alpha)

    def bucket(self, cx, at, col=GRAPHITE, hero=True, y=450, alpha=1.0):
        """A pail in three-quarter view: an open rim ellipse, tapered sides, the near half of the base."""
        b = y + 140
        self.guide(lines((cx, y - 90, cx, b + 50)), at + 0.1, centre=True, alpha=alpha)
        self.guide(oval(cx, b, 55, 12), at + 0.15, alpha=alpha)
        body = poly((cx - 75, y), (cx + 75, y), (cx + 55, b + 6), (cx - 55, b + 6))
        self.marker(body, MK1, at + 0.85, alpha=alpha * (0.55 if hero else 0.35))
        if hero:
            self.marker(poly((cx + 28, y + 2), (cx + 75, y), (cx + 55, b + 6), (cx + 22, b + 10)), MK2, at + 1.0,
                        alpha=alpha)
            self.marker(oval(cx + 26, b + 14, 74, 12), MK1, at + 1.05, 0.3, alpha)
        self.ink(oval(cx, y, 75, 16), col, 6 if hero else 5, at + 0.2, 0.4, alpha=alpha)
        self.ink(lines((cx - 75, y, cx - 55, b), (cx + 75, y, cx + 55, b)), col, 6 if hero else 5, at + 0.35, 0.35,
                 alpha=alpha)
        self.ink(half_oval(cx, b, 55, 12), col, 6 if hero else 5, at + 0.45, 0.3, alpha=alpha)
        self.ink(parse(f"M{cx - 70} {y + 2} Q{cx} {y - 78} {cx + 70} {y + 2}"), col, 3, at + 0.55, 0.3, alpha=alpha,
                 double=False)
        if hero:
            self.ink(lines((cx - 60, y + 16, cx - 48, b - 16)), WHITE, 5, at + 1.15, 0.25, alpha * 0.85, double=False)

    def sign(self, cx, cy, at, label, r=62, post_to=None, size=34, alpha=1.0, ring=14):
        """A round sign with an orange marker ring, on a post down to `post_to` if given."""
        self.guide(lines((cx - r, cy - r, cx + r, cy - r), (cx + r, cy - r, cx + r, cy + r), (cx + r, cy + r, cx - r,
                         cy + r), (cx - r, cy + r, cx - r, cy - r), (cx - r - 18, cy, cx + r + 18, cy)), at, alpha=alpha)
        if post_to:
            self.ink(lines((cx, post_to, cx, cy + r), over=6), GRAPHITE, 6, at + 0.1, 0.3, alpha=alpha)
            self.marker(oval(cx + 18, post_to + 6, 42, 6), MK1, at + 0.7, 0.3, alpha)
        self.fill(circle(cx, cy, r), PAPER, at + 0.3, alpha=alpha)
        self.ink(circle(cx, cy, r), ACCENT, ring, at + 0.3, alpha=alpha, double=False)
        self.ink(circle(cx, cy, r - ring / 2 - 2), GRAPHITE, 2.5, at + 0.55, 0.35, alpha=alpha, double=False)
        self.label(label, cx, cy + 2, at + 0.8, size=size, bold=1.0, alpha=alpha)

    def board(self, x, y, w, h, at, title=None, alpha=1.0):
        """A ruled panel or clipboard: an outlined box with a title row."""
        self.guide(lines((x - 30, y, x + w + 30, y), (x - 30, y + h, x + w + 30, y + h)), at, alpha=alpha)
        self.marker(poly((x + w, y + 8), (x + w + 22, y + 26), (x + w + 22, y + h + 18), (x + 18, y + h + 18),
                         (x, y + h)), MK1, at + 0.6, alpha=alpha)
        self.fill(rect(x, y, w, h), PAPER, at, alpha=alpha)
        self.ink(box(x, y, w, h, over=8), GRAPHITE, 5, at + 0.1, 0.45, alpha=alpha)
        if title:
            self.ink(lines((x, y + 56, x + w, y + 56)), GRAPHITE, 2.5, at + 0.35, 0.3, alpha=alpha, double=False)
            self.label(title, x + w / 2, y + 30, at + 0.45, size=30, alpha=alpha)

    def title_block(self, at, number, title, x=760, y=935, alpha=1.0):
        """The drawing sheet's title block."""
        self.guide(box(x, y, 380, 80, over=0), at, 0.4, alpha=alpha)
        self.ink(box(x, y, 380, 80, over=0), GRAPHITE, 2.5, at + 0.1, alpha=alpha, double=False)
        self.ink(lines((x, y + 37, x + 380, y + 37), (x + 140, y, x + 140, y + 37)), GRAPHITE, 2, at + 0.4, 0.3,
                 alpha=alpha, double=False)
        self.text(f"SKILL {number:02d}", x + 70, y + 19, 22, "middle", at + 0.6, face="sans", alpha=alpha)
        self.text(title.upper(), x + 260, y + 19, 22 if len(title) < 18 else 18, "middle", at + 0.7, face="sans",
                  alpha=alpha)
        self.text([("SHEET 1 OF 1 · NOT TO SCALE", PEN)], x + 190, y + 59, 22, "middle", at + 0.9, alpha=alpha)


# ---- narration, audio, encode ----------------------------------------------------------------------------------------
def narrate(folder, cfg):
    """Voice every phrase (cached by text, voice and speed) and lay the phrases end to end. Returns cues and length."""
    voice_dir = folder / "voice"
    voice_dir.mkdir(exist_ok=True)
    cache_path = voice_dir / "cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    tts, cues, t = None, {}, cfg.get("lead", 0.6)
    for scene in cfg["scenes"]:
        for i, ph in enumerate(scene["phrases"]):
            out = voice_dir / f"{ph['id']}.wav"
            key = {"text": ph["text"], "voice": cfg["voice"], "speed": cfg["speed"]}
            if not (cache.get(ph["id"], {}).get("key") == key and out.exists()):
                if tts is None:
                    from kokoro_onnx import Kokoro
                    tts = Kokoro(str(KOKORO / "models/kokoro-v1.0.onnx"), str(KOKORO / "voices/voices-v1.0.bin"))
                import soundfile as sf
                samples, sr = tts.create(ph["text"], voice=cfg["voice"], speed=cfg["speed"], lang="en-us")
                sf.write(out, samples, sr)
                cache[ph["id"]] = {"key": key, "duration": round(len(samples) / sr, 3)}
            dur = cache[ph["id"]]["duration"]
            cues[ph["id"]] = (t, t + dur)
            t += dur + (cfg.get("phraseGap", 0.25) if i < len(scene["phrases"]) - 1 else scene.get("gap", 0.7))
    cache_path.write_text(json.dumps(cache, indent=1))
    return cues, max(end for _, end in cues.values()) + cfg.get("tail", 3.2)


def resolve(expr, cues):
    m = re.fullmatch(r"([a-z]+-\d+)(\.end)?([+-]\d+(?:\.\d+)?)?", expr)
    if not m or m.group(1) not in cues:
        raise SystemExit(f"bad cue expression: {expr}")
    return cues[m.group(1)][1 if m.group(2) else 0] + float(m.group(3) or 0)


def decode(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32)


def mix(folder, cfg, cues, total, out):
    """Voice and effects summed at their cues into one mono float track."""
    buf = np.zeros(int(math.ceil(total * SR)) + SR, np.float32)

    def place(samples, start, gain):
        i = max(0, int(round(start * SR)))
        n = min(len(samples), len(buf) - i)
        buf[i:i + n] += samples[:n] * gain

    for pid, (start, _) in cues.items():
        place(decode(folder / "voice" / f"{pid}.wav"), start, 1.0)
    for s in cfg.get("sfx", []):
        place(decode(ENGINE / "sfx" / s["file"]), resolve(s["at"], cues), s.get("volume", 0.3))
    out.write_bytes(buf[: int(math.ceil(total * SR))].tobytes())


def loudnorm_params(track):
    """Two-pass loudness: measure the mix so the encode can normalise it to -16 LUFS without clipping."""
    res = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "1",
                          "-i", str(track), "-af", "loudnorm=I=-16:TP=-1.5:LRA=7:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True)
    m = json.loads(re.findall(r"\{[^{}]*\}", res.stderr)[-1])
    return (f"loudnorm=I=-16:TP=-1.5:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
            f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}")


# ---- the video ------------------------------------------------------------------------------------------------------------
FULL = (960, 540, 1.0)


class Video:
    """Subclass it: set `start_cam`, add camera moves in `setup()` with `self.cam()`, and draw in `board()`.
    The closing (camera back, felt eraser, the one line beside an emblem) comes from script.json's `closing`."""

    start_cam = FULL

    def __init__(self, folder, cfg, cues, total):
        self.folder, self.cfg, self.cues, self.total = folder, cfg, cues, total
        self.number = int(folder.name[:3])
        self.cams = []
        self._cam_now = self.start_cam
        self.setup()
        if "close-1" in cues:
            self.cam(FULL, self.S("close-1") - 1.4, 0.6)

    def S(self, pid):
        return self.cues[pid][0]

    def E(self, pid):
        return self.cues[pid][1]

    def cam(self, to, at, dur=0.9):
        self.cams.append((at, dur, self._cam_now, to))
        self._cam_now = to

    def camera(self, t):
        cam = self.start_cam
        for at, dur, a, b in self.cams:
            if t >= at + dur:
                cam = b
                continue
            if t > at:
                p = ease_in_out((t - at) / dur)
                cam = tuple(lerp(x, y, p) for x, y in zip(a, b))
            break
        return cam

    def setup(self):
        pass

    def board(self, sh):
        raise NotImplementedError

    def render(self, c, t):
        sh = Sheet(c, t)
        c.clear(color(PAPER))
        cx, cy, cs = self.camera(t)
        c.save()
        c.translate(960 - cs * cx, 540 - cs * cy)
        c.scale(cs, cs)
        c.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), skia.Paint(Color=color(PAPER)))
        c.drawRect(skia.Rect.MakeLTRB(-600, -600, W + 600, H + 600), skia.Paint(Shader=TOOTH, Alpha=60))
        smudge = skia.Paint(AntiAlias=True, Color=color(MK2, 0.07),
                            MaskFilter=skia.MaskFilter.MakeBlur(skia.BlurStyle.kNormal_BlurStyle, 40))
        c.drawOval(skia.Rect.MakeLTRB(240, 860, 820, 1000), smudge)
        c.drawOval(skia.Rect.MakeLTRB(1300, 40, 1860, 150), smudge)
        close = self.cues.get("close-1", (1e9,))[0]
        erase_at = close - 0.85
        if t >= erase_at:  # the felt eraser takes the sheet away, left to right
            c.clipRect(skia.Rect.MakeLTRB(lerp(-200, 2140, ease_in_out(prog(t, erase_at, 0.95))), -1e4, 1e4, 1e4))
        for g in GHOSTS:
            sh.ink(g, GRAPHITE, 8, alpha=0.05, double=False)
        self.board(sh)
        c.restore()
        if close < 1e9:
            self.closing(sh, close)
            if erase_at <= t < erase_at + 1.0:
                x = lerp(-200, 2140, ease_in_out(prog(t, erase_at, 0.95)))
                c.save()
                c.translate(x, 540)
                for r, col in ((rect(-95, -42, 190, 56, 12), MK2), (rect(-95, 14, 190, 30, 6), MK3)):
                    sh.fill(r, col)
                    sh.ink(r, GRAPHITE, 4, double=False)
                c.restore()

    def closing(self, sh, close):
        """The one line, written once the sheet is clean: kicker, two big lines (|...| marks the underlined words)."""
        k = self.cfg["closing"]
        sh.text([(k["kicker"], PEN)], 160, 380, 50, at=close + 0.05, per=0.04, bold=0.8)
        y = 520
        for i, line in enumerate(k["lines"]):
            plain = line.replace("|", "")
            at = close + 0.75 + i * 0.7
            if "|" in line:
                pre, mark = line.split("|")[0], line.split("|")[1]
                x0 = 160 + text_width(pre, 104)
                sh.ink(lines((x0 - 6, y + 52, x0 + text_width(mark, 104) + 10, y + 44)), ACCENT, 18,
                       at + len(plain) * 0.035 + 0.2, 0.4, 0.9, double=False)
            sh.text(plain, 160, y, 104, at=at, bold=2.6)
            y += 140
        e = k["emblem"]
        sh.guide(lines((1330, 390, 1670, 390), (1670, 390, 1670, 730), (1670, 730, 1330, 730), (1330, 730, 1330, 390),
                       (1300, 560, 1700, 560), (1500, 360, 1500, 760)), close + 0.7, 0.35)
        sh.ink(lines((1500, 730, 1500, 950), over=8), GRAPHITE, 9, close + 0.9, 0.3)
        sh.fill(circle(1500, 560, 170), PAPER, close + 1.1)
        sh.ink(circle(1500, 560, 170), ACCENT, 26, close + 1.1, 0.6, double=False)
        sh.ink(circle(1500, 560, 150), GRAPHITE, 3, close + 1.45, 0.4, double=False)
        size = 86 if len(e) <= 6 else max(44, int(86 * 6 / len(e)))
        sh.text(e, 1500, 566, size, "middle", close + 1.6, 0.06, bold=2.4)


def run(file, cls):
    folder = Path(file).resolve().parent
    ap = argparse.ArgumentParser()
    ap.add_argument("--stills", help="comma-separated seconds; write PNGs instead of the video")
    args = ap.parse_args()
    cfg = json.loads((folder / "script.json").read_text())
    cues, total = narrate(folder, cfg)
    video = cls(folder, cfg, cues, total)
    surface = skia.Surface(W, H)
    if args.stills:
        out = folder / "stills"
        out.mkdir(exist_ok=True)
        times = [float(s) for s in args.stills.split(",")]
        cols, tw, th = 3, 640, 360
        sheet = skia.Surface(tw * cols, th * math.ceil(len(times) / cols))
        sheet.getCanvas().clear(skia.ColorBLACK)
        for i, s in enumerate(times):
            video.render(surface.getCanvas(), s)
            img = surface.makeImageSnapshot()
            img.save(str(out / f"t{s:05.1f}.png"), skia.kPNG)
            sheet.getCanvas().drawImageRect(img, skia.Rect.MakeXYWH((i % cols) * tw, (i // cols) * th, tw - 4, th - 4),
                                            skia.SamplingOptions(skia.FilterMode.kLinear))
        sheet.makeImageSnapshot().save(str(out / "sheet.jpg"), skia.kJPEG)
        print(f"{folder.name}: {len(times)} stills -> stills/sheet.jpg, film {total:.1f} s")
        return
    track = folder / "mix.f32"
    mix(folder, cfg, cues, total, track)
    out = folder / f"{folder.name}.mp4"
    enc = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", str(track), "-af", loudnorm_params(track) + f",aresample={SR}",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-tune", "animation", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "160k", "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)],
        stdin=subprocess.PIPE)
    for i in range(int(math.ceil(total * FPS))):
        video.render(surface.getCanvas(), i / FPS)
        enc.stdin.write(surface.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg failed")
    track.unlink()
    print(f"{folder.name}: {total:.1f} s -> {out.name}")
