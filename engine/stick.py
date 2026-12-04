"""Sketchbook stickman: pose library, skeleton and drawing."""
import math

from util import rgb, shade, ease, keys_of, track, step


def P(**k):
    d = dict(lean=0, head=0, lua=8, lel=12, rua=-8, rel=12,
             lth=3, lkn=4, rth=-3, rkn=4, yoff=0.0, mouth=None)
    d.update(k)
    return d


def pose(name, t):
    s, c = math.sin, math.cos
    if name == "walk":
        p = t * 2 * math.pi * 1.7
        return P(lean=4, lua=-28 * s(p), lel=20, rua=28 * s(p), rel=20,
                 lth=32 * s(p), lkn=max(0, 42 * c(p)), rth=-32 * s(p), rkn=max(0, -42 * c(p)))
    if name == "run":
        p = t * 2 * math.pi * 2.5
        return P(lean=14, lua=-60 * s(p), lel=80, rua=60 * s(p), rel=80,
                 lth=55 * s(p), lkn=10 + max(0, 85 * c(p)), rth=-55 * s(p), rkn=10 + max(0, -85 * c(p)))
    if name == "wave":
        return P(lean=2, rua=135, rel=40 + 35 * s(t * 10), lua=6, lel=10, mouth="smile")
    if name == "point":
        return P(lean=3, rua=85, rel=0, lua=6, lel=10)
    if name == "think":
        return P(lean=-2, head=-8, rua=40, rel=125, lua=6, lel=10, mouth="flat")
    if name == "shrug":
        return P(head=6, lua=35, lel=100, rua=35, rel=100, mouth="flat")
    if name == "celebrate":
        return P(lua=165 + 10 * s(t * 8), lel=10, rua=165 - 10 * s(t * 8), rel=10,
                 lth=12, rth=-12, lkn=6, rkn=6, yoff=0.35 * abs(s(t * 7)), mouth="open")
    if name == "jump":
        ph = (t * 1.1) % 1.0
        tuck = s(math.pi * ph)
        return P(lua=100 * tuck, rua=100 * tuck, lel=15, rel=15, lth=35 * tuck, rth=20 * tuck,
                 lkn=60 * tuck, rkn=60 * tuck, yoff=2.2 * 4 * ph * (1 - ph), mouth="open")
    if name == "sit":
        return P(lth=88, lkn=0, rth=86, rkn=0, lua=20, lel=15, rua=20, rel=15)
    if name == "scared":
        return P(lean=-8 + 3 * s(t * 40), lua=100, lel=70, rua=100, rel=70,
                 lth=10, lkn=25, rth=-6, rkn=25, mouth="open")
    if name == "talk":
        return P(head=4 * s(t * 2), lua=15 + 12 * s(t * 2.7), lel=40, rua=35 + 25 * s(t * 3.1),
                 rel=55 + 30 * s(t * 2.3 + 1), mouth="talk")
    if name == "carry":
        return P(lua=80, lel=20, rua=80, rel=20, lean=-3)
    if name == "dance":
        return P(lua=100 + 60 * s(t * 8), lel=30, rua=100 - 60 * s(t * 8), rel=30,
                 lth=15 * s(t * 4), rth=-15 * s(t * 4), lkn=10, rkn=10,
                 lean=5 * s(t * 4), yoff=0.1 * abs(s(t * 8)), mouth="open")
    return P(lean=1.5 * s(t * 2.2), lua=6 + 2 * s(t * 2.2), rua=-6 - 2 * s(t * 2.2))


def get_params(a, keys, t):
    seq = [(float(k.get("t", 0)), k["pose"]) for k in keys if "pose" in k]
    names = [(-1e9, a.get("pose", "idle"))] + seq
    i = 0
    for j, (tk, _) in enumerate(names):
        if tk <= t:
            i = j
    tk, cur = names[i]
    p = pose(cur, t)
    if i > 0 and t - tk < 0.25:
        q = pose(names[i - 1][1], t)
        u = ease("smooth", (t - tk) / 0.25)
        for key in p:
            if key != "mouth" and isinstance(p[key], (int, float)):
                p[key] = q[key] + (p[key] - q[key]) * u
    return p


def facing(a, keys, t):
    if any("facing" in k for k in keys):
        return 1 if step(keys, "facing", t, a.get("facing", 1)) >= 0 else -1
    base = 1 if a.get("facing", 1) >= 0 else -1
    x0 = a.get("x", 0.5)
    for i in range(12):
        t1 = t - 0.2 * i
        d = track(keys, "x", t1, x0) - track(keys, "x", t1 - 0.2, x0)
        if abs(d) > 0.002:
            return 1 if d > 0 else -1
    return base


def _hat(c, kind, hc, R, f, color, wu):
    hx, hy = hc
    if kind == "cap":
        pts = [(hx + 1.06 * R * math.cos(math.radians(a)), hy - 0.1 * R + 1.06 * R * math.sin(math.radians(a)))
               for a in range(180, 361, 15)]
        c.poly(pts, color, True, wu * 0.8, seed=11)
        c.line([(hx, hy - 0.12 * R), (hx + f * 1.6 * R, hy - 0.12 * R)], wu * 1.3, None, seed=12, pencil=False)
    elif kind == "tophat":
        base = hy - 0.85 * R
        c.poly([(hx - 0.7 * R, base), (hx - 0.7 * R, base - 1.1 * R), (hx + 0.7 * R, base - 1.1 * R), (hx + 0.7 * R, base)],
               color or "#2b2b2b", True, wu * 0.8, seed=13)
        c.line([(hx - 1.2 * R, base), (hx + 1.2 * R, base)], wu * 1.2, None, seed=14, pencil=False)
    elif kind == "crown":
        base = hy - 0.8 * R
        pts = [(-0.8, 0), (-0.8, -1.0), (-0.4, -0.5), (0, -1.1), (0.4, -0.5), (0.8, -1.0), (0.8, 0)]
        c.poly([(hx + px * R, base + py * R) for px, py in pts], color or "yellow", True, wu * 0.8, seed=15)


def _hold(c, what, wr, u, f, wu):
    x, y = wr
    cx, cy = x + f * 0.12 * u, y - 0.22 * u
    def rect(hw, hh, fill, seed):
        c.poly([(cx - hw, cy - hh), (cx + hw, cy - hh), (cx + hw, cy + hh), (cx - hw, cy + hh)],
               fill, True, wu * 0.7, seed=seed)
    if what == "phone":
        rect(0.17 * u, 0.3 * u, "#2b2b2b", 21)
        c.poly([(cx - 0.12 * u, cy - 0.24 * u), (cx + 0.12 * u, cy - 0.24 * u), (cx + 0.12 * u, cy + 0.2 * u), (cx - 0.12 * u, cy + 0.2 * u)],
               "sky", False)
    elif what == "book":
        rect(0.35 * u, 0.26 * u, "blue", 22)
        c.line([(cx - 0.25 * u, cy - 0.26 * u), (cx - 0.25 * u, cy + 0.26 * u)], wu * 0.6, None, seed=23, pencil=False)
    elif what == "bag":
        rect(0.33 * u, 0.4 * u, "brown", 24)
    elif what == "ball":
        c.circle(cx, cy, 0.3 * u, "red", wu * 0.7, seed=25)
    elif what == "coin":
        c.circle(cx, cy, 0.26 * u, "yellow", wu * 0.7, seed=26)
    elif what == "bulb":
        c.circle(cx, cy - 0.05 * u, 0.28 * u, "yellow", wu * 0.7, seed=27)
        rect(0.1 * u, 0.08 * u, "grey", 28) if False else None
    elif what == "flag":
        c.line([(x, y), (x, y - 1.7 * u)], wu * 0.7, None, seed=29, pencil=False)
        c.poly([(x, y - 1.7 * u), (x + f * 0.8 * u, y - 1.45 * u), (x, y - 1.2 * u)], "red", True, wu * 0.6, seed=30)


def draw_actor(c, a, t, ground):
    keys = keys_of(a)
    sc = float(track(keys, "scale", t, a.get("scale", 1.0)))
    u = 0.12 * c.M * sc
    x = float(track(keys, "x", t, a.get("x", 0.5))) * c.W
    gy = float(track(keys, "y", t, a.get("y", ground))) * c.H
    f = facing(a, keys, t)
    p = get_params(a, keys, t)
    wu = 0.075 * u / c.U
    col = a.get("color")

    def lim(ang, L):
        r = math.radians(ang)
        return (math.sin(r) * L * f, math.cos(r) * L)

    legs = {}
    for sd in "lr":
        th, kn = p[sd + "th"], p[sd + "kn"]
        kx, ky = lim(th, u)
        fx, fy = lim(th - kn, u)
        legs[sd] = ((kx, ky), (kx + fx, ky + fy))
    hipy = gy - max(legs["l"][1][1], legs["r"][1][1]) - p["yoff"] * u
    hip = (x, hipy)
    ln = math.radians(p["lean"])
    sh = (x + math.sin(ln) * 1.4 * u * f, hipy - math.cos(ln) * 1.4 * u)
    ha = math.radians(p["lean"] + p["head"])
    R = 0.55 * u
    hc = (sh[0] + math.sin(ha) * (0.22 * u + R) * f, sh[1] - math.cos(ha) * (0.22 * u + R))

    def arm(ua, ea):
        e = lim(ua, 0.9 * u)
        w2 = lim(ua + ea, 0.9 * u)
        el = (sh[0] + e[0], sh[1] + e[1])
        return el, (el[0] + w2[0], el[1] + w2[1])

    def leg(sd):
        kn, ft = legs[sd]
        return (x + kn[0], hipy + kn[1]), (x + ft[0], hipy + ft[1])

    # shadow
    sw = 1.25 * u * max(0.55, 1 - max(0.0, p["yoff"]) * 0.12)
    c.d.ellipse((x - sw, gy - 0.16 * u, x + sw, gy + 0.16 * u), fill=shade(c.paper, 0.9))

    la = arm(p["lua"], p["lel"])
    ra = arm(p["rua"], p["rel"])
    c.line([sh, la[0], la[1]], wu, col, seed=1)
    c.line([hip] + list(leg("l")), wu, col, seed=2)
    c.line([hip] + list(leg("r")), wu, col, seed=3)
    if a.get("shirt"):
        c.line([hip, sh], wu * 3.2, a["shirt"], seed=9, pencil=False)
    c.line([hip, sh], wu * 1.1, col, seed=4)
    c.line([sh, ra[0], ra[1]], wu, col, seed=5)
    if a.get("hold"):
        _hold(c, a["hold"], ra[1], u, f, wu)

    # head
    c.circle(hc[0], hc[1], R, a.get("fill", "#fffaf0"), wu * 0.9, col, seed=6)
    if a.get("hat"):
        _hat(c, a["hat"], hc, R, f, a.get("hatcolor", "red"), wu)

    # face
    ex = hc[0] + f * 0.28 * R
    ey = hc[1] - 0.12 * R
    gap = 0.34 * R
    er = 0.09 * R
    if (t % 3.4) < 0.12:
        for dx in (-gap / 2, gap / 2):
            c.line([(ex + dx - er, ey), (ex + dx + er, ey)], wu * 0.5, None, seed=7, pencil=False)
    else:
        for dx in (-gap / 2, gap / 2):
            c.d.ellipse((ex + dx - er, ey - er, ex + dx + er, ey + er), fill=c.ink)
    m = step(keys, "mouth", t, p["mouth"] or a.get("mouth", "smile"))
    my = hc[1] + 0.38 * R
    if m == "smile":
        pts = [(ex + 0.38 * R * math.cos(math.radians(a_)), my - 0.12 * R + 0.3 * R * math.sin(math.radians(a_)))
               for a_ in range(20, 161, 20)]
        c.line(pts, wu * 0.55, None, seed=8, pencil=False)
    elif m == "sad":
        pts = [(ex + 0.34 * R * math.cos(math.radians(a_)), my + 0.22 * R - 0.26 * R * math.sin(math.radians(a_)))
               for a_ in range(20, 161, 20)]
        c.line(pts, wu * 0.55, None, seed=8, pencil=False)
    elif m == "flat":
        c.line([(ex - 0.3 * R, my), (ex + 0.3 * R, my)], wu * 0.55, None, seed=8, pencil=False)
    elif m in ("open", "talk", "wow"):
        ry = 0.2 * R if m != "talk" else (0.06 + 0.22 * abs(math.sin(t * 12))) * R
        c.d.ellipse((ex - 0.22 * R, my - ry, ex + 0.22 * R, my + ry), fill=c.ink)
