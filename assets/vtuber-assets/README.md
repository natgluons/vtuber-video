# VTuber Speaker Assets

Place your transparent-background PNG avatar assets in this folder (`assets/vtuber-assets/`) so the video generator can animate the VTuber speaker on screen.

## Recommended Files (PNG, transparent background, consistent canvas size e.g. 1024x1024)

### Option A: Expression Sprites (Simplest — works immediately)
Drop whole upper-body/bust PNGs with the same framing so switching expressions never jumps:

- `neutral_closed.png` — default resting expression, mouth closed
- `neutral_open.png` — default expression, mouth open (speaking)
- `happy_closed.png` / `happy_open.png` — smiling / excited (hook, CTA, breakthroughs)
- `thinking_closed.png` / `thinking_open.png` — curious / analytical (explaining mechanisms)
- `surprised_closed.png` / `surprised_open.png` — amazed / dramatic reveal (key numbers or plot twist)
- `blink.png` — optional closed-eyes frame (triggered every 3–5 seconds for ~120ms)

### Option B: Layered Parts (Richer head-shake & motion)
If you have separated layers, place them with these names so the animator can independently tilt the head, bob the torso, and swap eyes/mouths:

- `body.png` — shoulders/torso base
- `head.png` — head base (rotates ±4°–8° for head-tilt / nods / gentle head-shake)
- `eyes_open.png`, `eyes_blink.png`, `eyes_happy.png`, `eyes_surprised.png`
- `mouth_closed.png`, `mouth_half.png`, `mouth_open.png`, `mouth_smile.png`

## Minimum Viable Setup
Even if you only add **2–4 PNGs** (e.g., `neutral_closed.png`, `neutral_open.png`, `happy_open.png`, `thinking_open.png`), the pipeline will automatically add:
- Smooth idle breathing & subtle vertical bobbing
- Gentle head sway, nodding on emphasized beats, and subtle head-shake on "problem / myth" lines
- Audio-driven mouth open/close lip-sync from the voiceover waveform amplitude
- Expression switching tied to script segment mood tags (`hook`, `problem`, `insight`, `result`, `cta`)
