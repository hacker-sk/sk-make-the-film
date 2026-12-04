# Film engine (JSON package -> MP4)

Sketchbook stickman + toon-shaded 3D props, rendered on a GitHub Action.
Push a JSON file into `packages/` and the **Make film** workflow renders it.
Output: workflow artifact + a GitHub Release with the MP4 and a thumbnail.

Setup: add the repo secrets `GEMINI_API_KEY`, `GEMINI_API_KEY_2` ... `GEMINI_API_KEY_6`
(same names as the stickman-renderer repo; keys rotate on quota errors). Without any key the film renders silent (a warning is shown).

## Voice (same behaviour as stickman-renderer)

`voice.model` may be a name or a list; default order is `gemini-3.8-flash-tts`, then `gemini-2.5-flash-preview-tts`.
`voice.name` is a prebuilt voice (default `Puck`), or `designed` for the saved Hindi baritone voice (created once per key's project).
`voice.style` is the delivery style (speech_metadata on 3.x models, a spoken prefix on 2.5).

## Package schema

```jsonc
{
  "width": 1080, "height": 1920, "fps": 24, "supersample": 2,
  "paper": "#f3ecdc", "ink": "#1b1b1b",
  "voice": {"name": "Puck|designed|<voice>", "style": "warm and energetic", "model": ["gemini-3.8-flash-tts", "gemini-2.5-flash-preview-tts"], "enabled": true},
  "bgm": {"style": "calm|upbeat|tense|none", "volume": 0.14},   // or false
  "scenes": [{
    "duration": 4.0,            // grows to fit narration
    "narration": "text", "voice": "optional voice name", "delay": 0.2,
    "caption": "burned-in text",
    "transition": "cut|fade",
    "bg": {"type": "plain|grid|lined|dots", "color": "#hex", "ground": 0.8, "floor": "#hex", "items": [DOODLE]},
    "actors": [ACTOR], "props3d": [PROP3D], "texts": [TEXT],
    "sfx": [{"t": 0.5, "name": "pop", "gain": 1}],
    "cam": {"from": {"zoom": 1, "x": 0.5, "y": 0.5}, "to": {"zoom": 1.15}},   // false = static
    "shake": {"t0": 1, "t1": 1.4, "amp": 0.01}
  }]
}
```

All positions are fractions of the frame (x of width, y of height); sizes are fractions of the short side.
Any object may carry `t0` / `t1` (visible window, seconds in scene) and `keys`.

**Keyframes** `keys: [{"t": 1.5, "x": .6, "y": .7, "scale": 1, "ease": "smooth|linear|in|out|back|bounce", "pose": "walk", "mouth": "talk", "facing": 1}]`.
Numbers interpolate from the base value; `pose`, `mouth`, `facing` switch at the key time.

**ACTOR** (stickman): `x, y` (feet), `scale, color, shirt, fill, hat (cap|tophat|crown), hatcolor, hold (phone|book|bag|ball|coin|bulb|flag), mouth (smile|sad|flat|open|talk|wow), facing, z`.
Poses: idle walk run wave point think shrug celebrate jump sit scared talk carry dance.

**PROP3D**: `x, y` (centre), `size, rot [rx,ry,rz], spin [deg/s x3], ground (shadow y), z`, plus either `shape + color + dims`
or `parts: [{shape, pos[x,y,z], size[x,y,z], rot, color}]`. Shapes: cube pyramid prism cylinder cone sphere.
Keyable: `x y size rx ry rz`.

**DOODLE**: `kind` sun cloud tree mountain star bulb building rect circle line arrow; `x y size color outline w drift`, `x2 y2` for line/arrow, `layer: front`.

**TEXT** (screen space): `text, x, y, size, color, stroke, box, boxcolor, anim (pop|type|none), rot, t0, t1, maxw`. Hindi (Devanagari) is supported.

**SFX**: pop whoosh thud ding boom click tada step fail sparkle.
