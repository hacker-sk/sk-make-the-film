#!/usr/bin/env python3
"""Render a film package (JSON) to MP4: sketch stickmen + toon 3D props + Gemini voice.

Usage: python engine/render.py packages/foo.json --out out
"""
import argparse
import json
import multiprocessing
import os
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from util import rgb, shade, ease, lerp  # noqa: E402
import sketch  # noqa: E402
import doodles  # noqa: E402
import stick  # noqa: E402
import mesh3d  # noqa: E402
import audio  # noqa: E402

W = H = FPS = SS = 0
PAPER = INK = None
SCENES = []
G = V = None
_BASE = {"si": None, "img": None}
_WARNED = set()


def safe(fn, *a):
    try:
        fn(*a)
    except Exception as e:  # keep rendering, report once
        k = f"{fn.__name__}: {type(e).__name__}: {e}"
        if k not in _WARNED:
            _WARNED.add(k)
            print("::warning::" + k[:300], file=sys.stderr, flush=True)


def vis(o, t):
    if t < float(o.get("t0", 0)):
        return False
    t1 = o.get("t1")
    return t1 is None or t <= float(t1)


def get_base(si, paper, bg):
    if _BASE["si"] == si:
        return _BASE["img"]
    im = Image.new("RGB", (W * SS, H * SS), paper)
    c = sketch.Ctx(im, SS, W, H, 0, INK, paper)
    U = c.U
    typ = bg.get("type", "plain")
    col = shade(paper, 0.9)
    stp = max(8, int(64 * U))
    lw = max(1, int(2 * U))
    if typ == "grid":
        for x in range(0, c.W, stp):
            c.d.line([(x, 0), (x, c.H)], fill=col, width=lw)
        for y in range(0, c.H, stp):
            c.d.line([(0, y), (c.W, y)], fill=col, width=lw)
    elif typ == "lined":
        for y in range(stp, c.H, stp):
            c.d.line([(0, y), (c.W, y)], fill=col, width=lw)
    elif typ == "dots":
        r = 2.5 * U
        for x in range(stp, c.W, stp):
            for y in range(stp, c.H, stp):
                c.d.ellipse((x - r, y - r, x + r, y + r), fill=shade(paper, 0.82))
    g = bg.get("ground")
    if g is not None:
        gy = float(g) * c.H
        floor = rgb(bg["floor"]) if bg.get("floor") else shade(paper, 0.94)
        c.d.rectangle((0, gy, c.W, c.H), fill=floor)
        c.line([(-20 * U, gy), (c.W + 20 * U, gy)], 6, None, seed=5)
        for x in range(0, c.W, int(90 * U)):
            c.line([(x, gy + 10 * U), (x - 18 * U, gy + 34 * U)], 3, shade(INK, 1.6), seed=x, pencil=False)
    _BASE["si"] = si
    _BASE["img"] = im
    return im


def draw_scene(si, lf):
    sc = SCENES[si]
    t = lf / FPS
    dur = sc["_dur"]
    bg = sc.get("bg") or {}
    paper = rgb(bg["color"]) if bg.get("color") else PAPER
    ground = float(bg.get("ground", 0.78))
    im = get_base(si, paper, bg).copy()
    c = sketch.Ctx(im, SS, W, H, lf, INK, paper)

    items = bg.get("items") or []
    for o in items:
        if o.get("layer") != "front" and vis(o, t):
            safe(doodles.draw_doodle, c, o, t)

    ents = []
    for a in sc.get("actors") or []:
        ents.append((float(a.get("z", a.get("y", ground))), 0, a))
    for p in sc.get("props3d") or []:
        ents.append((float(p.get("z", p.get("y", 0.5))), 1, p))
    ents.sort(key=lambda e: (e[0], e[1]))
    for _, kind, o in ents:
        if not vis(o, t):
            continue
        if kind == 0:
            safe(stick.draw_actor, c, o, t, ground)
        else:
            safe(mesh3d.draw_prop, c, o, t)

    for o in items:
        if o.get("layer") == "front" and vis(o, t):
            safe(doodles.draw_doodle, c, o, t)

    # camera
    Wd, Hd = W * SS, H * SS
    cam = sc.get("cam", {})
    if cam is False:
        cam = {"from": {"zoom": 1.0}, "to": {"zoom": 1.0}}
    elif not cam:
        cam = {"from": {"zoom": 1.0}, "to": {"zoom": 1.05}}
    fr, to = cam.get("from", {}), cam.get("to", {})
    u = ease("smooth", t / max(0.01, dur))
    zoom = max(1.0, lerp(float(fr.get("zoom", 1.0)), float(to.get("zoom", 1.0)), u))
    cx = lerp(float(fr.get("x", 0.5)), float(to.get("x", 0.5)), u)
    cy = lerp(float(fr.get("y", 0.5)), float(to.get("y", 0.5)), u)
    shk = sc.get("shake")
    if isinstance(shk, dict) and float(shk.get("t0", 0)) <= t <= float(shk.get("t1", 0)):
        amp = float(shk.get("amp", 0.01))
        cx += amp * np.sin(t * 61.7)
        cy += amp * np.sin(t * 53.3 + 1.3)
    cw, ch = Wd / zoom, Hd / zoom
    left = min(max(cx * Wd - cw / 2, 0), Wd - cw)
    top = min(max(cy * Hd - ch / 2, 0), Hd - ch)
    img = im.resize((W, H), Image.LANCZOS, box=(left, top, left + cw, top + ch))

    # paper grain + vignette
    arr = np.asarray(img, dtype=np.float32) * V + G
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    for o in sc.get("texts") or []:
        safe(sketch.draw_text, img, o, t, W, H, INK, paper)
    cap = sc.get("caption")
    if cap:
        safe(sketch.draw_text, img, {"text": cap, "x": 0.5, "y": 0.86 if H > W else 0.88, "size": 0.052,
                                     "anim": "none", "color": "white", "stroke": "ink", "maxw": 0.88},
             t, W, H, INK, paper)

    # fades through paper colour
    a = 0.0
    if sc.get("transition") == "fade" and t < 0.3:
        a = max(a, 1 - t / 0.3)
    last = si == len(SCENES) - 1
    nxt_fade = (not last) and SCENES[si + 1].get("transition") == "fade"
    rem = dur - t
    fo = 0.5 if last else 0.3
    if (last or nxt_fade) and rem < fo:
        a = max(a, 1 - rem / fo)
    if a > 0:
        img = Image.blend(img, Image.new("RGB", (W, H), paper), min(1.0, a))
    return img


def render_frame(gi):
    si = 0
    for i, sc in enumerate(SCENES):
        if sc["_start"] <= gi:
            si = i
    return draw_scene(si, gi - SCENES[si]["_start"]).tobytes()


def main():
    global W, H, FPS, SS, PAPER, INK, SCENES, G, V
    ap = argparse.ArgumentParser()
    ap.add_argument("package")
    ap.add_argument("--out", default="out")
    args = ap.parse_args()
    t_start = time.time()

    with open(args.package, encoding="utf-8") as f:
        pkg = json.load(f)
    W = int(pkg.get("width", 1080))
    H = int(pkg.get("height", 1920))
    W -= W % 2
    H -= H % 2
    FPS = int(pkg.get("fps", 24))
    SS = max(1, min(3, int(pkg.get("supersample", 2))))
    PAPER = rgb(pkg.get("paper", "#f3ecdc"))
    INK = rgb(pkg.get("ink", "ink"))
    SCENES = pkg["scenes"]
    os.makedirs(args.out, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.package))[0]
    print(f"[{stem}] {W}x{H}@{FPS} ss={SS} scenes={len(SCENES)}", flush=True)

    # ---- voice + timing
    voice = pkg.get("voice") or {}
    total = 0
    for i, sc in enumerate(SCENES):
        text = sc.get("narration")
        a = None
        if text and voice.get("enabled", True):
            a = audio.tts(text, sc.get("voice") or voice.get("name", "Kore"),
                          sc.get("style") or voice.get("style", ""), voice.get("model"))
            if a is None:
                print(f"::warning::TTS unavailable for scene {i}; rendering without voice-over", flush=True)
        sc["_a"] = a
        delay = float(sc.get("delay", 0.2))
        dur = float(sc.get("duration") or 0)
        if a is not None:
            dur = max(dur, delay + len(a) / audio.SR + float(sc.get("pad", 0.4)))
        elif text and dur <= 0:
            dur = max(2.5, len(str(text).split()) * 0.4)
        if dur <= 0:
            dur = 3.0
        nf = max(1, int(round(dur * FPS)))
        sc["_delay"] = delay
        sc["_dur"] = nf / FPS
        sc["_nf"] = nf
        sc["_start"] = total
        total += nf
    total_s = total / FPS
    print(f"frames={total} duration={total_s:.1f}s", flush=True)

    # ---- audio mix
    narr = [(sc["_start"] / FPS + sc["_delay"], sc["_a"]) for sc in SCENES if sc.get("_a") is not None]
    fx = []
    for sc in SCENES:
        for e in sc.get("sfx") or []:
            fx.append((sc["_start"] / FPS + float(e.get("t", 0)), e.get("name", "pop"), float(e.get("gain", 1.0))))
    bg = pkg.get("bgm", {})
    if bg is False:
        bg = {"style": "none"}
    mix = audio.build_track(total_s, narr, fx, bg.get("style", "calm"), float(bg.get("volume", 0.14)))
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, stem + ".wav")
    audio.write_wav(wav, mix)

    # ---- paper grain + vignette (shared by all frames)
    rng = np.random.default_rng(3)
    G = (rng.standard_normal((H, W, 1)) * 5).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
    V = (1 - 0.12 * np.clip(d - 0.55, 0, 1)).astype(np.float32)[:, :, None]

    # ---- thumbnail doubles as an early smoke test
    ti = min(total - 1, int(FPS * 1.0))
    Image.frombytes("RGB", (W, H), render_frame(ti)).save(os.path.join(args.out, stem + ".png"))

    # ---- encode
    outp = os.path.join(args.out, stem + ".mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-map", "0:v", "-map", "1:a",
           "-c:v", "libx264", "-preset", "faster", "-crf", "18", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", outp]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    ctx = multiprocessing.get_context("fork")
    batch = 48
    try:
        with ctx.Pool(os.cpu_count() or 2) as pool:
            for b0 in range(0, total, batch):
                frames = pool.map(render_frame, range(b0, min(total, b0 + batch)), chunksize=4)
                for fb in frames:
                    proc.stdin.write(fb)
                print(f"  rendered {min(total, b0 + batch)}/{total}", flush=True)
        proc.stdin.close()
    except BrokenPipeError:
        print("::error::ffmpeg closed the pipe early", flush=True)
    rc = proc.wait()
    if rc != 0:
        print(f"::error::ffmpeg failed with code {rc}", flush=True)
        sys.exit(rc)
    print(f"done: {outp} ({os.path.getsize(outp) / 1e6:.1f} MB) in {time.time() - t_start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
