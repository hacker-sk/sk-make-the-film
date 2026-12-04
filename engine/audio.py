"""Gemini TTS (same key rotation and model handling as stickman-renderer), synthesized sfx and bgm, ducking mix, wav writer."""
import base64
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave

import numpy as np

SR = 48000
TTS_MODELS = ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"]

_GEM = {"cur": 0, "dead": {}}
_DV = {}
DESIGN_NAME = "Deep warm Hindi baritone storyteller"
DESIGN_DESC = ("A deep, warm, resonant Indian male baritone in his 30s speaking fluent conversational Hindi, with strong "
               "close-mic studio presence and high vocal clarity. A wise, engaging storyteller with a rich, full chest voice "
               "and a steady pace. Not nasal, not thin, no husky rasp, not a formal newsreader.")


def log(*a):
    print("[tts]", *a, file=sys.stderr, flush=True)


def resample(x, sr_in, sr_out=SR):
    if sr_in == sr_out or len(x) == 0:
        return x.astype(np.float32)
    n = int(len(x) * sr_out / sr_in)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)


# ---------------------------------------------------------------- Gemini keys + calls

def gemini_keys():
    """GEMINI_API_KEY, GEMINI_API_KEY_2 ... _6 (the same secrets the stickman renderer uses)."""
    keys = []
    seen = set()
    for suffix in ("", "_2", "_3", "_4", "_5", "_6"):
        k = os.environ.get("GEMINI_API_KEY" + suffix, "").strip()
        if k and k not in seen:
            seen.add(k)
            keys.append(("gemini key " + (suffix[1:] if suffix else "1"), k))
    return keys


def _http(method, url, key, body=None, timeout=300):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method,
                                 headers={"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.read().decode("utf-8", "ignore")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "ignore")


def gemini_call(model, build, timeout=300):
    """POST generateContent. Rotates to another key on HTTP 429 / RESOURCE_EXHAUSTED / quota errors.
    Exhausted keys are skipped (65s for per-minute limits, 6h for daily limits). Never loops forever."""
    keys = gemini_keys()
    if not keys:
        raise RuntimeError("No GEMINI_API_KEY secret is set")
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
    waits = 0
    while True:
        now = time.time()
        live = [i for i, kk in enumerate(keys) if _GEM["dead"].get(kk[0] + "|" + model, 0) <= now]
        if not live:
            soon = min(_GEM["dead"].get(kk[0] + "|" + model, 0) for kk in keys)
            wait = soon - now
            if wait <= 75 and waits < 2:
                waits += 1
                log("every Gemini key is rate limited, waiting " + str(int(wait) + 2) + "s")
                time.sleep(wait + 2)
                continue
            raise RuntimeError("Gemini quota: all " + str(len(keys)) + " API keys are exhausted for " + model)
        cur = _GEM["cur"]
        idx = cur if cur in live else live[0]
        label, key = keys[idx]
        status, text = _http("POST", url, key, build(label, key), timeout)
        if status == 200:
            _GEM["cur"] = idx
            return json.loads(text)
        low = text.lower()
        if status == 429 or "resource_exhausted" in low or "quota" in low:
            compact = low.replace(" ", "").replace("_", "")
            daily = ("perday" in compact) or ("daily" in compact)
            _GEM["dead"][label + "|" + model] = time.time() + (6 * 3600 if daily else 65)
            nxt = [x for x in live if x != idx]
            if nxt:
                _GEM["cur"] = nxt[0]
            log(label + " hit its limit (HTTP " + str(status) + ", " + ("daily" if daily else "per minute") + "), rotating to the next key")
            continue
        raise RuntimeError("Gemini HTTP " + str(status) + ": " + text[:200])


def designed_voice_id(label, key):
    """Saved Gemini designed voice for the project behind this key (looked up by name, created once when missing)."""
    if _DV.get(label):
        return _DV[label]
    base = "https://generativelanguage.googleapis.com/v1beta/voices"

    def vid_of(v):
        return str(v.get("id") or v.get("voice_id") or v.get("name") or "").split("/")[-1]

    vid = ""
    try:
        st, tx = _http("GET", base + "?" + urllib.parse.urlencode({"type": "prompted"}), key, None, 60)
        if st == 200:
            for v in json.loads(tx).get("voices") or []:
                if v.get("display_name") == DESIGN_NAME and vid_of(v).startswith("voice_"):
                    vid = vid_of(v)
                    break
            if not vid:
                body = {"store": True, "voice": {"model": "gemini-3.8-flash-tts", "type": "prompted",
                                                "display_name": DESIGN_NAME, "gender": "male", "language_code": "hi-IN",
                                                "prompted": {"input": DESIGN_DESC}}}
                st2, tx2 = _http("POST", base, key, body, 180)
                if st2 == 200:
                    vid = vid_of(json.loads(tx2))
                    log("created the designed Hindi voice for " + label + ": " + vid)
                else:
                    log("designed voice create HTTP " + str(st2) + ": " + tx2[:160])
        else:
            log("designed voice list HTTP " + str(st) + ": " + tx[:120])
    except Exception as e:  # noqa
        log("designed voice lookup failed: " + str(e)[:150])
    if vid:
        _DV[label] = vid
    return vid


def pcm_from_audio(raw):
    """Mono 16-bit 24 kHz PCM: the 3.x models answer with a WAV file, the 2.5 models with raw PCM."""
    if raw[:4] == b"RIFF":
        p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "pipe:0", "-f", "s16le", "-ar", "24000", "-ac", "1", "pipe:1"],
                           input=raw, capture_output=True)
        if p.returncode != 0 or not p.stdout:
            raise RuntimeError("could not decode the Gemini WAV audio: " + p.stderr.decode("utf-8", "ignore")[:120])
        return p.stdout
    return raw


def gemini_tts_audio(text, voice, model, style=""):
    """One Gemini TTS call returning mono 24 kHz PCM. gemini-3.x: style in speech_metadata, voice name (or the saved
    designed voice) in voiceConfig.voice. gemini-2.5: style as a sentence before the script, prebuiltVoiceConfig name."""
    voice = voice or "Puck"
    designed = voice == "designed" or voice.startswith("voice_")
    modern = model.startswith("gemini-3")

    def build(label, key):
        if modern:
            v = voice
            if designed:
                v = designed_voice_id(label, key)
                if not v:
                    raise RuntimeError("designed voice is not available for " + label)
            part = {"text": text}
            if style:
                part["speech_metadata"] = {"style": style}
            vc = {"voice": v}
        else:
            part = {"text": ("Say this in a " + style + " voice: " + text) if style else text}
            vc = {"prebuiltVoiceConfig": {"voiceName": "Sadachbia" if designed else voice}}
        return {"contents": [{"parts": [part]}],
                "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": vc}}}

    data = gemini_call(model, build, timeout=300)
    cands = data.get("candidates") or [{}]
    for p in ((cands[0].get("content") or {}).get("parts")) or []:
        inl = p.get("inlineData") or p.get("inline_data")
        if inl and inl.get("data"):
            return pcm_from_audio(base64.b64decode(inl["data"]))
    raise RuntimeError("Gemini TTS returned no audio: " + json.dumps(data)[:200])


def tts(text, voice="Puck", style="", model=None):
    """Return mono float32 audio at SR, or None if every model fails.
    `model` may be a model name, a list of names, or None for the default order."""
    if not gemini_keys():
        log("no GEMINI_API_KEY secret is set")
        return None
    if isinstance(model, (list, tuple)) and model:
        models = list(model)
    elif isinstance(model, str) and model:
        models = [model] + [m for m in TTS_MODELS if m != model]
    else:
        models = list(TTS_MODELS)
    nwords = len(text.split())
    last = ""
    for m in models:
        for attempt in range(2):
            try:
                pcm = gemini_tts_audio(text, voice, m, style)
                secs = len(pcm) / 48000.0
                if secs < nwords * 0.18:
                    raise RuntimeError("Gemini audio too short (" + str(round(secs, 1)) + "s for " + str(nwords) + " words)")
                x = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
                log("voice " + str(voice) + " made with " + m)
                return resample(x, 24000)
            except Exception as e:  # noqa
                last = str(e)
                log("voice try " + str(attempt + 1) + " failed (" + m + "): " + last[:160])
                if "API keys are exhausted" in last:
                    break
                time.sleep(6 * (attempt + 1))
    log("all TTS models failed: " + last[:200])
    return None


# ---------------------------------------------------------------- sound design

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
            log("unknown sfx " + str(name))
            continue
        i = int(off * SR)
        j = min(n, i + len(y))
        if 0 <= i < n:
            fxb[i:j] += y[: j - i] * gain
    m = bgm(style, total_s)[:n] * vol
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
