"""Tiny software 3D: convex toon-shaded primitives drawn into the 2D sketch."""
import math

from util import rgb, shade, keys_of, track

LIGHT = (-0.45, 0.65, -0.62)  # direction towards the light (y up, -z towards viewer)
HARD = ("cube", "pyramid", "prism")


def _rot(v, rx, ry, rz):
    x, y, z = v
    c, s = math.cos(ry), math.sin(ry)
    x, z = x * c + z * s, -x * s + z * c
    c, s = math.cos(rx), math.sin(rx)
    y, z = y * c - z * s, y * s + z * c
    c, s = math.cos(rz), math.sin(rz)
    x, y = x * c - y * s, x * s + y * c
    return (x, y, z)


def _norm(v):
    l = math.sqrt(sum(a * a for a in v)) or 1.0
    return tuple(a / l for a in v)


def _newell(vs):
    nx = ny = nz = 0.0
    n = len(vs)
    for i in range(n):
        a, b = vs[i], vs[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return (nx, ny, nz)


def _hull(pts):
    P = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(P) < 3:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lo = []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    up = []
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _prim(shape):
    """Unit convex solid centred on the origin, y up. Returns (verts, faces)."""
    if shape == "pyramid":
        v = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, -.5, .5), (-.5, -.5, .5), (0, .5, 0)]
        return v, [[0, 1, 2, 3], [0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4]]
    if shape == "prism":
        v = [(-.5, -.5, -.5), (.5, -.5, -.5), (0, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (0, .5, .5)]
        return v, [[0, 1, 2], [3, 4, 5], [0, 1, 4, 3], [0, 2, 5, 3], [1, 2, 5, 4]]
    if shape in ("cylinder", "cone"):
        n = 16
        ring = [(.5 * math.cos(2 * math.pi * i / n), -.5, .5 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        if shape == "cone":
            v = ring + [(0, .5, 0)]
            f = [[i, (i + 1) % n, n] for i in range(n)] + [list(range(n))]
            return v, f
        top = [(x, .5, z) for (x, _, z) in ring]
        v = ring + top
        f = [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        f += [list(range(n)), list(range(n, 2 * n))]
        return v, f
    if shape == "sphere":
        rings, seg = 8, 14
        v = []
        for i in range(rings + 1):
            phi = math.pi * i / rings
            y, r = .5 * math.cos(phi), .5 * math.sin(phi)
            for j in range(seg):
                th = 2 * math.pi * j / seg
                v.append((r * math.cos(th), y, r * math.sin(th)))
        f = []
        for i in range(rings):
            for j in range(seg):
                a = i * seg + j
                b = i * seg + (j + 1) % seg
                c = (i + 1) * seg + (j + 1) % seg
                d = (i + 1) * seg + j
                f.append([a, b, c, d])
        return v, f
    v = [(x, y, z) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]
    f = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
    return v, f


def build(parts, rot, cx, cy, S):
    """Transform parts and return them sorted far -> near with shaded faces."""
    L = _norm(LIGHT)
    R = [math.radians(a) for a in rot]
    out = []
    for part in parts:
        shape = part.get("shape", "cube")
        verts, faces = _prim(shape)
        sz = part.get("size", [1, 1, 1])
        if isinstance(sz, (int, float)):
            sz = [sz, sz, sz]
        pos = part.get("pos", [0, 0, 0])
        pr = [math.radians(a) for a in part.get("rot", [0, 0, 0])]
        T = []
        for (x, y, z) in verts:
            v = _rot((x * sz[0], y * sz[1], z * sz[2]), *pr)
            v = (v[0] + pos[0], v[1] + pos[1], v[2] + pos[2])
            T.append(_rot(v, *R))
        ctr = _rot((pos[0], pos[1], pos[2]), *R)

        def proj(v):
            f = 1.0 / (1.0 + 0.10 * v[2])
            return (cx + v[0] * S * f, cy - v[1] * S * f)

        P = [proj(v) for v in T]
        base = rgb(part.get("color", "red"))
        fl = []
        for fi in faces:
            vs = [T[i] for i in fi]
            n = _newell(vs)
            fc = [sum(v[k] for v in vs) / len(vs) for k in range(3)]
            if sum(n[k] * (fc[k] - ctr[k]) for k in range(3)) < 0:
                n = tuple(-a for a in n)
            n = _norm(n)
            if n[2] >= 0.02:
                continue  # facing away
            dot = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
            k = 1.15 if dot > 0.72 else 1.0 if dot > 0.4 else 0.82 if dot > 0.12 else 0.66
            fl.append((fc[2], [P[i] for i in fi], shade(base, k)))
        fl.sort(key=lambda e: -e[0])
        out.append({"z": ctr[2], "faces": [(pts, col) for _, pts, col in fl],
                    "hull": _hull(P), "hard": shape in HARD})
    out.sort(key=lambda e: -e["z"])
    return out


def draw_prop(c, p, t):
    keys = keys_of(p)
    x = track(keys, "x", t, p.get("x", 0.5)) * c.W
    y = track(keys, "y", t, p.get("y", 0.5)) * c.H
    S = track(keys, "size", t, p.get("size", 0.2)) * c.M
    base = list(p.get("rot", [0, 0, 0])) + [0, 0, 0]
    spin = list(p.get("spin", [0, 0, 0])) + [0, 0, 0]
    rot = [track(keys, n, t, base[i]) + spin[i] * t for i, n in enumerate(("rx", "ry", "rz"))]
    parts = p.get("parts") or [{"shape": p.get("shape", "cube"), "color": p.get("color", "red"),
                                "size": p.get("dims", [1, 1, 1])}]
    if p.get("ground") is not None:
        gy = float(p["ground"]) * c.H
        w, h = S * 0.9, S * 0.12
        c.d.ellipse((x - w / 2, gy - h / 2, x + w / 2, gy + h / 2), fill=shade(c.paper, 0.88))
    for it in build(parts, rot, x, y, S):
        for pts, fill in it["faces"]:
            c.d.polygon(pts, fill=fill)
        if it["hard"]:
            for pts, _ in it["faces"]:
                c.line(pts, 4, None, seed=3, closed=True, pencil=False)
        c.line(it["hull"], 5, None, seed=2, closed=True)
