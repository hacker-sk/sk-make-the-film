"""Hand-drawn look: wobbly pencil/pen strokes, marker fills, fonts and text."""
import glob
import math

from PIL import Image, ImageDraw, ImageFont

from util import rgb, shade, ease


def _n(seed, i):
    v = math.sin(seed * 12.9898 + i * 78.233) * 43758.5453
    return (v - math.floor(v)) - 0.5


def wobble(pts, seed, amp, step):
    out = []
    for k in range(len(pts) - 1):
        x0, y0 = pts[k]
        x1, y1 = pts[k + 1]
        dx, dy = x1 - x0, y1 - y0
        L = math.hypot(dx, dy)
        if L < 1e-6:
            continue
        n = max(1, int(L / max(1.0, step)))
        nx, ny = -dy / L, dx / L
        for i in range(n):
            u = i / n
            j = 0.0 if i == 0 else _n(seed + k * 7.31, i) * 2 * amp
            out.append((x0 + dx * u + nx * j, y0 + dy * u + ny * j))
    out.append(pts[-1])
    return out


class Ctx:
    """Drawing context on a supersampled canvas. Widths passed in are in
    reference pixels (1080 short side) and get scaled by U."""

    def __init__(self, im, ss, W, H, frame, ink, paper):
        self.im = im
        self.d = ImageDraw.Draw(im)
        self.W = W * ss
        self.H = H * ss
        self.M = min(W, H) * ss
        self.U = self.M / 1080.0
        self.boil = (frame // 2) % 3
        self.ink = ink
        self.paper = paper

    def _stroke(self, p, wpx, col):
        if len(p) < 2:
            return
        wpx = max(1, int(round(wpx)))
        self.d.line(p, fill=col, width=wpx, joint="curve")
        r = wpx / 2.0
        for (x, y) in (p[0], p[-1]):
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col)

    def line(self, pts, w=6, col=None, seed=0, closed=False, amp=1.2, pencil=True):
        col = rgb(col) if col is not None else self.ink
        U = self.U
        s = seed * 3.7 + self.boil * 17.3
        pts = [(float(x), float(y)) for x, y in pts]
        if closed and pts:
            pts = pts + [pts[0]]
        if len(pts) < 2:
            return
        self._stroke(wobble(pts, s, amp * U, 28 * U), w * U, col)
        if pencil and w * U > 3:
            lc = shade(col, 1.5) if sum(col) < 450 else shade(col, 0.75)
            self._stroke(wobble(pts, s + 5.5, amp * U * 1.4, 36 * U), max(1.0, w * U * 0.3), lc)

    def poly(self, pts, fill=None, outline=True, w=5, col=None, off=0, seed=0):
        if fill is not None:
            o = off
            self.d.polygon([(x + o, y + o) for x, y in pts], fill=rgb(fill))
        if outline:
            self.line(pts, w, col, seed, closed=True)

    def circle_pts(self, cx, cy, r, seed=0, n=None):
        n = n or max(20, min(90, int(r / (1.6 * self.U))))
        p1 = seed * 1.7 + self.boil * 2.1
        p2 = seed * 2.9 + self.boil * 1.3
        pts = []
        for i in range(n):
            a = 2 * math.pi * i / n
            rr = r * (1 + 0.025 * math.sin(2 * a + p1) + 0.018 * math.sin(3 * a + p2))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
        return pts

    def circle(self, cx, cy, r, fill=None, w=5, col=None, off=0, seed=0):
        self.poly(self.circle_pts(cx, cy, r, seed), fill, True, w, col, off, seed)

    def blob(self, circles, fill, ow=5):
        o = ow * self.U
        for (x, y, r) in circles:
            self.d.ellipse((x - r - o, y - r - o, x + r + o, y + r + o), fill=self.ink)
        f = rgb(fill)
        for (x, y, r) in circles:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=f)


# ---------------------------------------------------------------- text

_FONTS = {}
LAT = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/**/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/**/DejaVuSans-Bold.ttf",
]
DEV = [
    "/usr/share/fonts/**/NotoSansDevanagari-Bold.ttf",
    "/usr/share/fonts/**/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/**/*Devanagari*.ttf",
]


def _pick(pats):
    for p in pats:
        g = sorted(glob.glob(p, recursive=True))
        if g:
            return g[0]
    return None


def has_dev(s):
    return any("\u0900" <= ch <= "\u097f" for ch in s)


def get_font(word, size):
    dev = has_dev(word)
    key = (dev, size)
    f = _FONTS.get(key)
    if f is None:
        path = _pick(DEV if dev else LAT) or _pick(LAT)
        try:
            f = ImageFont.truetype(path, size) if path else ImageFont.load_default()
        except Exception:
            f = ImageFont.load_default()
        _FONTS[key] = f
    return f


def _space(size):
    return get_font("a", size).getlength(" ")


def line_w(words, size):
    if not words:
        return 0
    return sum(get_font(w, size).getlength(w) for w in words) + _space(size) * (len(words) - 1)


def wrap(text, size, maxw):
    lines = []
    for para in text.split("\n"):
        cur = []
        for w in para.split():
            if cur and line_w(cur + [w], size) > maxw:
                lines.append(cur)
                cur = [w]
            else:
                cur.append(w)
        lines.append(cur)
    return lines


def draw_text(img, o, t, W, H, ink, paper):
    """Screen-space text (captions, titles, speech boxes) on the final frame."""
    t0 = float(o.get("t0", 0))
    t1 = o.get("t1")
    if t < t0 or (t1 is not None and t > float(t1)):
        return
    text = str(o.get("text", ""))
    u = t - t0
    anim = o.get("anim", "pop")
    size = float(o.get("size", 0.06)) * min(W, H)
    if anim == "pop":
        k = ease("back", u / 0.35)
        if k < 0.03:
            return
        size *= k
    elif anim == "type":
        td = float(o.get("type_dur", max(0.4, len(text) * 0.045)))
        text = text[: int(len(text) * min(1.0, u / td))]
    size = int(size)
    if size < 6 or not text.strip():
        return
    maxw = float(o.get("maxw", 0.86)) * W
    lines = wrap(text, size, maxw)
    lh = int(size * 1.35)
    pad = int(size * 0.5)
    bw = int(max([line_w(l, size) for l in lines] + [1]))
    lw, lhh = bw + 2 * pad + 12, lh * len(lines) + 2 * pad + 12
    layer = Image.new("RGBA", (lw, lhh), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    box = bool(o.get("box"))
    if box:
        ld.rounded_rectangle(
            (4, 4, lw - 4, lhh - 4),
            radius=int(size * 0.5),
            fill=rgb(o.get("boxcolor", "white")) + (255,),
            outline=tuple(ink) + (255,),
            width=max(3, int(size * 0.07)),
        )
    fillc = rgb(o.get("color", "ink")) + (255,)
    strokec = (rgb(o["stroke"]) if o.get("stroke") else tuple(paper)) + (255,)
    sw = 0 if box else max(2, int(size * 0.09))
    for i, words in enumerate(lines):
        if not words:
            continue
        x = (lw - line_w(words, size)) / 2.0
        yb = pad + 6 + i * lh + size
        for wd in words:
            f = get_font(wd, size)
            ld.text((x, yb), wd, font=f, fill=fillc, anchor="ls", stroke_width=sw, stroke_fill=strokec)
            x += f.getlength(wd) + _space(size)
    rot = float(o.get("rot", 0))
    if rot:
        layer = layer.rotate(rot, expand=True, resample=Image.BICUBIC)
    px = int(float(o.get("x", 0.5)) * W - layer.width / 2)
    py = int(float(o.get("y", 0.5)) * H - layer.height / 2)
    img.paste(layer, (px, py), layer)
