"""Gemini TTS, synthesized sfx and bgm, ducking mix, wav writer."""
import base64
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import wave

import numpy as np

SR = 48000
TTS_MODELS = ["gemini-2.5-flash-preview-tts", "gemini-2.5-flash-tts", "gemini-2.5-pro-preview-tts"]


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def resample(x, sr_in, sr_out=SR):
    if sr_in == sr_out or len(x) == 0:
        return x.astype(np.float32)
    n = int(len(x) * sr_out / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


def tts(text, voice="Kore", style="", model=None, key=None):
    """Return mono float32 audio at SR, or None if unavailable."""
    key = key or os.environ.get("GEMINI_API_KEY")
    if not key:
        log("GEMINI_API_KEY not set")
        return None
    models = []
    for m in [model, os.environ.get("GEMINI_TTS_MODEL")] + TTS_MODELS:
        if m and m not in models:
            models.append(m)
    prompt = f"{style}: {text}" if style else text
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }).encode()
    for m in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        for attempt in range(4):
            try:
                req = urllib.request.Request(url, data=body, headers={
                    "Content-Type": "application/json", "x-goog-api-key": key})
                with urllib.request.urlopen(req, timeout=180) as r:
                    j = json.load(r)
                part = j["candidates"][0]["content"]["parts"][0]["inlineData"]
                pcm = base64.b64decode(part["data"])
                mm = re.search(r"rate=(\d+)", part.get("mimeType", ""))
                rate = int(mm.group(1)) if mm else 24000
                x = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
                return resample(x, rate)
            except urllib.error.HTTPError as e:
                log(f"TTS {m} HTTP {e.code}")
                if e.code in (400, 403, 404):
                    break
                time.sleep(3 * (attempt + 1))
            except Exception as e:  # noqa
                log(f"TTS {m} error: {type(e).__name__}: {e}")
                time.sleep(3 * (attempt + 1))
    return None


def movavg(x, k):
    k = max(1, int(k))
    cs = np.cumsum(np.concatenate([np.zeros(k, np.float32), x.astype(np.float64)]))
    return ((cs[k:] - cs[:-k]) / k).astype(np.float32)


def _t(d):
    return np.arange(int(d * SR)) / SR


def sfx(name):
    rng = np.random.default_rng(7)
    if name == "pop":
        x = _t(0.14)
        ph = 2 * np.pi * np.cumsum(700 - 450 * x / 0.14) / SR
        return (np.sin(ph) * np.exp(-x * 28) * 0.9).astype(np.float32)
    if name == "whoosh":
        x = _t(0.6)
        n = np.convolve(rng.standard_normal(len(x)), np.ones(24) / 24, "same")
        return (n * np.sin(np.pi * x / 0.6) ** 2 * 3).astype(np.float32)
    if name == "thud":
        x = _t(0.35)
        ph = 2 * np.pi * np.cumsum(95 - 55 * x / 0.35) / SR
        y = np.sin(ph) * np.exp(-x * 14)
        y[: int(0.01 * SR)] += rng.standard_normal(int(0.01 * SR)) * 0.3
        return (y * 0.9).astype(np.float32)
    if name == "ding":
        x = _t(1.0)
        return ((np.sin(2 * np.pi * 1318 * x) * np.exp(-x * 5) + 0.4 * np.sin(2 * np.pi * 2637 * x) * np.exp(-x * 9)) * 0.5).astype(np.float32)
    if name == "boom":
        x = _t(1.2)
        n = np.convolve(rng.standard_normal(len(x)), np.ones(60) / 60, "same") * 4
        return ((n + np.sin(2 * np.pi * 48 * x)) * np.exp(-x * 3.5) * 0.7).astype(np.float32)
    if name == "click":
        x = _t(0.05)
        return ((rng.standard_normal(len(x)) * 0.3 + np.sin(2 * np.pi * 2000 * x)) * np.exp(-x * 100) * 0.5).astype(np.float32)
    if name == "tada":
        y = np.zeros(int(1.5 * SR), np.float32)
        for i, f in enumerate([523.25, 659.25, 783.99, 1046.5]):
            x = _t(0.8)
            s = int(i * 0.11 * SR)
            y[s:s + len(x)] += (np.sin(2 * np.pi * f * x) * np.exp(-x * 4) * 0.35).astype(np.float32)
        return y
    if name == "step":
        x = _t(0.09)
        n = np.convolve(rng.standard_normal(len(x)), np.ones(30) / 30, "same") * 4
        return (n * np.exp(-x * 50) * 0.6).astype(np.float32)
    if name == "fail":
        x = _t(0.7)
        ph = 2 * np.pi * np.cumsum(420 - 250 * x / 0.7) / SR
        return (np.sin(ph) * np.exp(-x * 3) * 0.6).astype(np.float32)
    if name == "sparkle":
        y = np.zeros(int(1.0 * SR), np.float32)
        for i in range(7):
            f = float(rng.uniform(2000, 4200))
            x = _t(0.25)
            s = int(i * 0.07 * SR)
            y[s:s + len(x)] += (np.sin(2 * np.pi * f * x) * np.exp(-x * 14) * 0.2).astype(np.float32)
        return y
    return None


def bgm(style, dur):
    n = int(dur * SR)
    out = np.zeros(n, np.float32)
    if style in (None, "none", False) or n <= 0:
        return out
    bpm, beat = {"calm": (72, False), "upbeat": (112, True), "tense": (84, False)}.get(style, (80, False))
    spb = 60.0 / bpm
    bar = 4 * spb
    prog = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (130.81, 164.81, 196.0), (196.0, 246.94, 293.66)]
    if style == "tense":
        prog = [(110.0, 130.81, 164.81), (103.83, 123.47, 155.56)] * 2
    for b in range(int(dur / bar) + 1):
        s0 = int(b * bar * SR)
        s1 = min(n, int((b + 1) * bar * SR))
        if s0 >= n:
            break
        m = s1 - s0
        x = np.arange(m) / SR
        ch = prog[b % len(prog)]
        pad = np.zeros(m)
        for f in ch:
            pad += np.sin(2 * np.pi * f * x) + 0.3 * np.sin(2 * np.pi * 2 * f * x)
        env = np.minimum(1, x / 0.4) * np.minimum(1, np.maximum(0, (m / SR - x)) / 0.5)
        seg = pad * env * 0.12
        if style == "tense":
            seg = seg * (0.7 + 0.3 * np.sin(2 * np.pi * 5 * x))
        out[s0:s1] += seg.astype(np.float32)
        if style in ("upbeat", "calm"):
            stp = spb / 2 if style == "upbeat" else spb
            k = 0
            while k * stp < m / SR - 0.05:
                f = ch[k % 3] * 2
                st = int(k * stp * SR)
                ln = min(int(0.35 * SR), m - st)
                if ln > 0:
                    tt = np.arange(ln) / SR
                    out[s0 + st:s0 + st + ln] += (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) * 0.07).astype(np.float32)
                k += 1
        if beat:
            for kb in range(4):
                st = int(kb * spb * SR)
                ln = min(int(0.18 * SR), m - st)
                if ln <= 0:
                    continue
                tt = np.arange(ln) / SR
                ph = 2 * np.pi * np.cumsum(110 - 60 * tt / 0.18) / SR
                out[s0 + st:s0 + st + ln] += (np.sin(ph) * np.exp(-tt * 18) * 0.35).astype(np.float32)
    return out


def build_track(total_s, narr, fx, style, vol):
    n = int(round(total_s * SR))
    voice = np.zeros(n, np.float32)
    for off, x in narr:
        i = int(off * SR)
        j = min(n, i + len(x))
        if 0 <= i < n:
            voice[i:j] += x[: j - i]
    fxb = np.zeros(n, np.float32)
    for off, name, gain in fx:
        y = sfx(name)
        if y is None:
            log(f"unknown sfx {name}")
            continue
        i = int(off * SR)
        j = min(n, i + len(y))
        if 0 <= i < n:
            fxb[i:j] += y[: j - i] * gain
    m = bgm(style, total_s)[:n] * vol / 0.14 * 0.14
    if len(m) < n:
        m = np.pad(m, (0, n - len(m)))
    env = movavg(np.abs(voice), int(0.12 * SR))[:n]
    duck = 1 - 0.6 * np.clip(env * 10, 0, 1)
    mix = voice + fxb * 0.6 + m * duck
    fade = int(0.3 * SR)
    if n > fade:
        mix[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(mix))) if n else 0.0
    if peak > 0.89:
        mix *= 0.89 / peak
    return mix.astype(np.float32)


def write_wav(path, x):
    y = (np.clip(x, -1, 1) * 32767).astype("<i2")
    st = np.repeat(y[:, None], 2, axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(st.tobytes())
