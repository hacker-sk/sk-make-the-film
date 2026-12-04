"""Colours, easing and keyframe tracks."""
import math
import re

PAL = {
    "ink": "#1b1b1b", "black": "#1b1b1b", "white": "#fffdf7", "paper": "#f3ecdc",
    "red": "#e4572e", "orange": "#f29e4c", "yellow": "#f6c945", "green": "#5aa469",
    "blue": "#3d7ea6", "purple": "#7b5ea7", "pink": "#e88fb4", "brown": "#8a5a44",
    "grey": "#9a9a96", "gray": "#9a9a96", "teal": "#2a9d8f", "sky": "#bfe3f2",
    "skin": "#ffe3c4",
}


def rgb(c, default=(27, 27, 27)):
    if isinstance(c, (list, tuple)) and len(c) >= 3:
        return (int(c[0]), int(c[1]), int(c[2]))
    if not c:
        return default
    s = str(c).strip()
    s = PAL.get(s.lower(), s)
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", s)
    if not m:
        return default
    h = m.group(1)
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def shade(c, k):
    """k < 1 darkens, 1 < k <= 2 lightens toward white."""
    r, g, b = rgb(c)
    if k <= 1:
        return (int(r * k), int(g * k), int(b * k))
    k = min(k, 2.0) - 1
    return (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k))


def lerp(a, b, u):
    return a + (b - a) * u


def ease(name, u):
    u = max(0.0, min(1.0, u))
    if name == "linear":
        return u
    if name == "in":
        return u * u
    if name == "out":
        return 1 - (1 - u) ** 2
    if name == "back":
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * (u - 1) ** 3 + c1 * (u - 1) ** 2
    if name == "bounce":
        n1, d1 = 7.5625, 2.75
        if u < 1 / d1:
            return n1 * u * u
        if u < 2 / d1:
            u -= 1.5 / d1
            return n1 * u * u + 0.75
        if u < 2.5 / d1:
            u -= 2.25 / d1
            return n1 * u * u + 0.9375
        u -= 2.625 / d1
        return n1 * u * u + 0.984375
    return u * u * (3 - 2 * u)


def keys_of(o):
    ks = [k for k in (o.get("keys") or []) if isinstance(k, dict)]
    return sorted(ks, key=lambda k: float(k.get("t", 0)))


def track(keys, prop, t, default):
    """Smoothly interpolate a numeric property between keyframes that carry it.
    Starts from `default` at t=0 when the first keyframe is later than 0."""
    pts = [(float(k.get("t", 0)), k[prop], k.get("ease")) for k in keys if prop in k]
    if not pts:
        return default
    if pts[0][0] > 0 and default is not None:
        pts.insert(0, (0.0, default, None))
    if t <= pts[0][0]:
        return pts[0][1]
    for i in range(1, len(pts)):
        if t <= pts[i][0]:
            t0, v0, _ = pts[i - 1]
            t1, v1, e = pts[i]
            return v0 + (v1 - v0) * ease(e, (t - t0) / max(1e-6, t1 - t0))
    return pts[-1][1]


def step(keys, prop, t, default):
    """Value of the latest keyframe (<= t) that carries the property."""
    val = default
    for k in keys:
        if prop in k and float(k.get("t", 0)) <= t:
            val = k[prop]
    return val
