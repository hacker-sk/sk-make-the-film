"""Narration with Microsoft Edge neural voices (edge-tts: free, no API key, no Gemini).
Reads the script sections from narrate.py (SECTIONS), speaks each paragraph, fits every section to its slot in the film
(by speaking faster, never above +28%), then mixes the voice over the music / ambience / sfx stems with ducking -> final_mix.wav"""
import ast, asyncio, os, subprocess, sys, wave
import numpy as np
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
TOTAL = 410.0
VOICE = os.environ.get('NARRATOR_VOICE', 'en-GB-RyanNeural')   # e.g. en-US-AndrewNeural, en-US-GuyNeural, en-GB-ThomasNeural
MAX_RATE = 28
PARA_GAP = 0.42

SECTIONS = None
for node in ast.parse(open(os.path.join(HERE, 'narrate.py'), encoding='utf-8').read()).body:
    if isinstance(node, ast.Assign) and getattr(node.targets[0], 'id', '') == 'SECTIONS':
        SECTIONS = ast.literal_eval(node.value)
assert SECTIONS, 'script sections not found'


async def _save(text, rate, path):
    await edge_tts.Communicate(text, VOICE, rate='%+d%%' % rate).save(path)


def speak(text, rate):
    last = None
    for attempt in range(5):
        try:
            asyncio.run(_save(text, rate, '_v.mp3'))
            p = subprocess.run(['ffmpeg', '-v', 'error', '-i', '_v.mp3', '-ac', '1', '-ar', str(SR), '-f', 's16le', 'pipe:1'], capture_output=True, check=True)
            x = np.frombuffer(p.stdout, dtype='<i2').astype(np.float32) / 32768.0
            if len(x) < 0.15 * SR:
                raise RuntimeError('empty audio')
            return x
        except Exception as e:  # noqa
            last = e
            print('edge-tts try %d failed: %s' % (attempt + 1, str(e)[:150]), file=sys.stderr, flush=True)
            import time; time.sleep(3 * (attempt + 1))
    print('ERROR: narration could not be generated: %s' % last, file=sys.stderr)
    sys.exit(1)


def section_audio(text, rate):
    gap = np.zeros(int(PARA_GAP * SR * (1 - rate / 100.0 * 0.6)), np.float32)
    parts = []
    for para in [q.strip().replace('\n', ' ') for q in text.split('\n\n') if q.strip()]:
        parts.append(speak(para, rate)); parts.append(gap)
    return np.concatenate(parts[:-1])


def movavg(x, k):
    cs = np.cumsum(np.concatenate([np.zeros(k, np.float64), x.astype(np.float64)]))
    return ((cs[k:] - cs[:-k]) / k).astype(np.float32)


def read_stem(path):
    with wave.open(path, 'rb') as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype='<i2').reshape(-1, w.getnchannels())[:, 0]
    return x.astype(np.float32) / 32768.0


def main():
    N = int(TOTAL * SR)
    voice = np.zeros(N, np.float32)
    cursor = 0.0
    for i, (start, text) in enumerate(SECTIONS):
        end_plan = SECTIONS[i + 1][0] if i + 1 < len(SECTIONS) else TOTAL - 1.0
        window = end_plan - start - 0.8
        x = section_audio(text, 0)
        dur = len(x) / SR
        rate = 0
        if dur > window:
            rate = min(MAX_RATE, int(np.ceil((dur / window - 1) * 100)) + 1)
            x = section_audio(text, rate)
            dur = len(x) / SR
        at = max(float(start), cursor + 0.5)
        print('section %d: %.1fs speech (rate +%d%%), placed at %.1fs -> %.1fs' % (i + 1, dur, rate, at, at + dur), flush=True)
        a = int(at * SR); b = min(N, a + len(x))
        voice[a:b] += x[:b - a]
        cursor = at + dur
    if cursor > TOTAL - 0.5:
        print('WARNING: narration ends at %.1fs, the film is %.0fs; the tail will be faded' % (cursor, TOTAL), file=sys.stderr)
    music = read_stem('stem_music.wav')[:N]; amb = read_stem('stem_ambience.wav')[:N]; sfx = read_stem('stem_sfx.wav')[:N]
    n = min(len(music), len(amb), len(sfx), N)
    bed = 0.26 * music[:n] + 0.16 * amb[:n] + 0.42 * sfx[:n]
    env = movavg(np.abs(voice), int(0.15 * SR))[:n]
    duck = 1 - 0.55 * np.clip(env * 8, 0, 1)
    mix = voice[:n] * 1.0 + bed * duck
    fade = int(1.5 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(mix)))
    if peak > 0.89:
        mix *= 0.89 / peak
    y = (np.clip(mix, -1, 1) * 32767).astype('<i2')
    with wave.open('final_mix.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.repeat(y[:, None], 2, axis=1).tobytes())
    print('final_mix.wav written')


if __name__ == '__main__':
    main()
