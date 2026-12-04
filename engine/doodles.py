"""Flat 2D sketch doodles for backgrounds and set dressing."""
import math

from util import rgb, shade


def _star(x, y, r, n=5):
    pts = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    return pts


def draw_doodle(c, o, t):
    k = o.get("kind", "circle")
    U = c.U
    x = (float(o.get("x", 0.5)) + float(o.get("drift", 0)) * t) * c.W
    y = float(o.get("y", 0.5)) * c.H
    s = float(o.get("size", 0.1)) * c.M
    w = float(o.get("w", 5))
    main = o.get("color")
    out = o.get("outline")
    seed = float(o.get("seed", 1))
    off = 3 * U

    if k == "sun":
        c.circle(x, y, s / 2, main or "yellow", w, out, off=off, seed=seed)
        for i in range(10):
            a = math.radians(i * 36 + t * 12)
            c.line([(x + math.cos(a) * s * 0.65, y + math.sin(a) * s * 0.65),
                    (x + math.cos(a) * s * 0.92, y + math.sin(a) * s * 0.92)], w, out or "orange", seed=i, pencil=False)
    elif k == "cloud":
        parts = [(-0.5, 0.05, 0.32), (-0.15, -0.15, 0.42), (0.25, -0.05, 0.36), (0.55, 0.08, 0.26)]
        c.blob([(x + dx * s, y + dy * s, r * s) for dx, dy, r in parts], main or "white")
    elif k == "tree":
        c.poly([(x - s * 0.06, y), (x - s * 0.06, y - s * 0.45), (x + s * 0.06, y - s * 0.45), (x + s * 0.06, y)],
               "brown", True, w, out, off=2 * U, seed=seed)
        c.blob([(x, y - s * 0.7, s * 0.3), (x - s * 0.22, y - s * 0.52, s * 0.22),
                (x + s * 0.22, y - s * 0.52, s * 0.22), (x, y - s * 0.95, s * 0.2)], main or "green")
    elif k == "mountain":
        c.poly([(x - s * 0.6, y), (x, y - s * 0.8), (x + s * 0.6, y)], main or "grey", True, w, out, off=off, seed=seed)
        c.poly([(x - s * 0.18, y - s * 0.6), (x, y - s * 0.8), (x + s * 0.18, y - s * 0.6),
                (x + s * 0.08, y - s * 0.52), (x, y - s * 0.6), (x - s * 0.08, y - s * 0.52)],
               "white", True, w * 0.8, out, seed=seed + 1)
    elif k == "star":
        c.poly(_star(x, y, s / 2), main or "yellow", True, w, out, off=off, seed=seed)
    elif k == "bulb":
        pulse = 0.08 * math.sin(t * 6)
        for i in range(9):
            a = math.radians(-170 + i * 20)
            r0, r1 = s * 0.62, s * (0.85 + pulse)
            c.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a) * r1, y + math.sin(a) * r1)],
                   w, "orange", seed=i, pencil=False)
        c.circle(x, y, s * 0.5, main or "yellow", w, out, off=off, seed=seed)
        c.poly([(x - s * 0.18, y + s * 0.48), (x + s * 0.18, y + s * 0.48),
                (x + s * 0.18, y + s * 0.72), (x - s * 0.18, y + s * 0.72)], "grey", True, w, out, seed=seed + 1)
    elif k == "building":
        bw, bh = s * 0.6, s
        c.poly([(x - bw / 2, y), (x - bw / 2, y - bh), (x + bw / 2, y - bh), (x + bw / 2, y)],
               main or "grey", True, w, out, off=off, seed=seed)
        for r in range(4):
            for q in range(2):
                wx = x - bw * 0.3 + q * bw * 0.4
                wy = y - bh * 0.85 + r * bh * 0.2
                c.poly([(wx, wy), (wx + bw * 0.2, wy), (wx + bw * 0.2, wy + bh * 0.1), (wx, wy + bh * 0.1)],
                       "#fff3b0", True, w * 0.6, out, seed=seed + r + q)
    elif k == "rect":
        hw, hh = s / 2, s * float(o.get("aspect", 1.0)) / 2
        c.poly([(x - hw, y - hh), (x + hw, y - hh), (x + hw, y + hh), (x - hw, y + hh)],
               main, True, w, out, off=off, seed=seed)
    elif k == "circle":
        c.circle(x, y, s / 2, main, w, out, off=off, seed=seed)
    elif k == "line":
        x2 = (float(o.get("x2", 0.6)) + float(o.get("drift", 0)) * t) * c.W
        y2 = float(o.get("y2", 0.5)) * c.H
        c.line([(x, y), (x2, y2)], w, main, seed=seed)
    elif k == "arrow":
        x2 = (float(o.get("x2", 0.6)) + float(o.get("drift", 0)) * t) * c.W
        y2 = float(o.get("y2", 0.5)) * c.H
        col = main or "red"
        c.line([(x, y), (x2, y2)], w, col, seed=seed)
        a = math.atan2(y2 - y, x2 - x)
        hl = max(s * 0.5, 30 * U)
        for da in (-0.5, 0.5):
            c.line([(x2, y2), (x2 - math.cos(a + da) * hl, y2 - math.sin(a + da) * hl)], w, col, seed=seed + 2, pencil=False)
