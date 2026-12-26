# ExplainThisPaper — Video Production Instructions

Complete workflow, specifications, and reusable prompt for producing AI/ML explainer videos in **two formats**—**Shorts** (45–60s portrait) and **Long-form Videos** (5–8 min landscape)—with a **VTuber-style animated speaker**, **deep female English voiceover**, **clean & subtitled renders**, and **SRT captions**.

---

## Video Formats

Every project uses the **exact same workflow, voice, VTuber speaker, naming convention, and deliverables**—only the duration, aspect ratio, and script length differ by format:

| Format | Duration | Resolution & Aspect Ratio | Script Length (~145–160 WPM) | Layout Notes |
| --- | --- | --- | --- | --- |
| **1. Shorts** | **45–60 seconds** | Portrait `1080x1920` (9:16) | ~115–150 words | Visual diagrams in upper/middle safe zone (`y: 120–1180px`); VTuber speaker in lower region above Shorts UI |
| **2. Videos** | **5–8 minutes** | Landscape `1920x1080` (16:9) | ~750–1,250 words | Visual diagrams on left/center (~70–75% width); VTuber speaker framed cleanly on bottom-right (picture-in-picture / host corner) |

All other rules (deep female English voice, VTuber head/expression/lip-sync animation, paper link, Subscribe button 5s before the end, 2 videos + 1 SRT + 1 audio + 1 script) are identical for both formats.

---

## 1. Repository Structure & Naming Rules

Keep this repository clean. It should contain **only** these directories and docs:

```text
manim-video/
├── instructions.md                        # Master instructions & prompt (read this first)
├── TODO.md                                # Active setup & production checklist
├── assets/
│   └── vtuber-assets/                     # Transparent PNG sprites for the VTuber speaker
├── scripts/
│   ├── trending_topics.md                 # Brainstormed trending AI topics & backlog
│   └── video_[number]_[topic].md          # Script, paper link, expression cues & summary
├── videos-clean/
│   └── video_[number]_[topic]_clean.mp4       # Video + audio, NO subtitles
├── videos-subtitled/
│   └── video_[number]_[topic]_subtitled.mp4   # Video + audio + burned-in subtitles
├── subtitles/
│   └── video_[number]_[topic].srt         # Word-aligned SRT subtitle file
└── audio/
    ├── example_deep_female_ava.mp3        # Reference default deep female English voice
    └── video_[number]_[topic].wav         # Final voiceover audio (or .mp3)
```

### Naming Convention
Every deliverable for a video MUST share the exact same base name:

```text
video_[number]_[topic]
```

- `[number]`: Next sequential integer (e.g., `13`, `14`, `15` — check `scripts/trending_topics.md` for the latest number).
- `[topic]`: Concise `snake_case` topic slug (e.g., `recursive_language_models`).
- Example for Video 13:
  - Script: `scripts/video_13_recursive_language_models.md`
  - Video (clean, no subtitles): `videos-clean/video_13_recursive_language_models_clean.mp4`
  - Video (burn-in subtitles): `videos-subtitled/video_13_recursive_language_models_subtitled.mp4`
  - Subtitle: `subtitles/video_13_recursive_language_models.srt`
  - Audio: `audio/video_13_recursive_language_models.wav`

---

## 2. End-to-End Production Flow

Every new video follows these exact steps:

### Step 1 — Read Instructions & Pick/Brainstorm Topic
1. Read `instructions.md` and `scripts/trending_topics.md`.
2. Brainstorm or search for a **new trending topic in AI/ML development** (prefer recent arXiv papers or breakthroughs not yet covered in `scripts/`).
3. Find **one primary research paper** (verify exact title, authors, and direct URL such as `https://arxiv.org/abs/...`).
4. Add the new idea to `scripts/trending_topics.md` (or mark an existing idea as `In Progress`).

### Step 2 — Write the Script (`scripts/video_[number]_[topic].md`)
Match the spoken word count to the chosen format at natural speaking pace (~145–160 WPM):
- **Shorts (45–60s portrait):** **115–150 words** — tight 5-beat pacing (Hook 0–5s → Problem 5–15s → Core Paper Idea 15–38s → Result 38–50s → Outro/CTA 50–60s).
- **Videos (5–8 min landscape):** **750–1,250 words** — deeper walkthrough (Hook & Motivation → Background/Problem → Architecture/Method Step-by-Step → Walkthrough Example → Experiments, Benchmarks & Limitations → Takeaways & Outro/CTA).

Required ending for **both** formats:
> `"The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns."`

Include in `scripts/video_[number]_[topic].md`:
- Paper title, authors, and direct link at the top
- Full script paragraphs
- Beat-by-beat visual & VTuber expression cues (`[neutral]`, `[happy]`, `[thinking]`, `[surprised]`, `[head_shake]`, `[nod]`)
- After audio/SRT generation, append the **Caption / Minutes Breakdown** (SRT cue list) for easy YouTube description copy-pasting.

### Step 3 — Generate Deep Female English Voiceover (`audio/video_[number]_[topic].wav`)
- **Voice Style:** Deep, warm, confident **female voice in English** (locked default: **Ava** — reference sample at `audio/example_deep_female_ava.mp3`).
- **Engine:** `edge-tts` (free Microsoft neural TTS, installed via `python3 -m pip install --user edge-tts`).
- **Default Voice Command:**
  ```bash
  python3 -m edge_tts --voice "en-US-AvaMultilingualNeural" --pitch="-14Hz" --rate="+0%" \
    --text "..." --write-media audio/video_[number]_[topic].mp3
  ```
- Convert to clean 48 kHz mono WAV if needed for Manim/ffmpeg alignment:
  ```bash
  ffmpeg -y -i audio/video_[number]_[topic].mp3 -ar 48000 -ac 1 audio/video_[number]_[topic].wav
  ```
- Verify total audio duration matches the target format (`ffprobe`): **45–60 seconds** for Shorts, or **5–8 minutes** for Videos. Tighten or expand the script if outside that range.

### Step 4 — Generate Subtitle File (`subtitles/video_[number]_[topic].srt`)
- Generate accurately timed SRT captions (2–6 words per cue, max 2 lines, natural phrase breaks — avoid splitting articles/prepositions awkwardly).
- Use `edge-tts --write-subtitles` or Whisper word-level alignment mapped back to exact script spelling/punctuation.
- Save to `subtitles/video_[number]_[topic].srt`.

### Step 5 — Create Video With VTuber Speaker (`videos-clean/` & `videos-subtitled/`)
- **Format:**
  - **Shorts:** Portrait `1080x1920` (9:16), **45–60 seconds**, `30` or `60` fps, dark modern background (`#10121A`). Visual diagrams (Manim) in the upper/middle safe zone (`y: 120px–1180px`) and the **VTuber speaker** in the lower region (e.g., bottom-right or lower-center above YouTube Shorts UI safe margins, with subtitles kept clear of the face).
  - **Videos:** Landscape `1920x1080` (16:9), **5–8 minutes**, `30` or `60` fps, dark modern background (`#10121A`). Visual diagrams (Manim) across the main canvas (left/center) and the **VTuber speaker** cleanly framed in the bottom-right corner, with subtitles positioned at bottom-center clear of the avatar.
- **VTuber Speaker Animation (`assets/vtuber-assets/`):**
  Animate the avatar so it feels alive like an actual VTuber host explaining the paper:
  - **Lip-sync / Speaking:** Open/close mouth frames driven by the voiceover RMS amplitude envelope (frame-by-frame energy threshold).
  - **Idle Breathing & Subtle Bobbing:** Continuous gentle vertical sine-wave float (±6–10 px) and slight scale breathing (1.00–1.015).
  - **Head Movement:**
    - Gentle sway/tilt (±3°–5°) during normal explanation.
    - Emphasized **head nod** on key takeaways or bullet points.
    - Subtle **head shake** (±6°–8° quick horizontal/rotational shake) on "myth / problem / misconception" beats (e.g., *"Reading is not learning"*).
  - **Expression Changes:** Swap expression sprites (`neutral`, `thinking`, `surprised`, `happy`) aligned to each script segment's mood tag.
  - **Natural Blinking:** Automatic brief eye-blink (~120 ms every 3–5 seconds) if blink sprites are provided.
- **Paper Link & Outro Card:**
  - Show the paper title, authors, and URL/arXiv ID cleanly near the end.
  - **Subscribe Button:** Reveal an animated red/accent **Subscribe** button **5 seconds before the end of the video**.
- **Export BOTH video files:**
  1. `videos-clean/video_[number]_[topic]_clean.mp4` — final video + voiceover audio, **no** burned-in subtitles.
  2. `videos-subtitled/video_[number]_[topic]_subtitled.mp4` — identical video + audio **with** bold, readable burned-in subtitles (white text + dark outline/pill, positioned in the lower-middle safe zone so it doesn't cover the VTuber's eyes or YouTube Shorts bottom UI).

### Step 6 — Final Verification Checklist
Before finishing any video, verify all 5 files exist and match `video_[number]_[topic]`:
- [ ] `scripts/video_[number]_[topic].md` (paper link + full script + caption breakdown)
- [ ] `audio/video_[number]_[topic].wav` (deep female English voice, 45–60s for Shorts / 5–8 min for Videos)
- [ ] `subtitles/video_[number]_[topic].srt` (cleanly synced SRT)
- [ ] `videos-clean/video_[number]_[topic]_clean.mp4` (`1080x1920` 45–60s Shorts OR `1920x1080` 5–8 min Video, VTuber animated, subscribe button at -5s, no subtitles)
- [ ] `videos-subtitled/video_[number]_[topic]_subtitled.mp4` (same + burned-in subtitles)
- [ ] `scripts/trending_topics.md` updated to mark the topic completed.

---

## 3. Complete Copy-Paste Prompt (For Creating a New Video)

Use this prompt whenever you want an AI agent to produce the next video end-to-end:

```text
Read /Users/natasha/coding-projects/manim-video/instructions.md and /Users/natasha/coding-projects/manim-video/scripts/trending_topics.md first.

Then create the next video following the full workflow:
- **Format:** `[SHORTS (45-60s portrait 1080x1920) | VIDEO (5-8 min landscape 1920x1080)]`
- **Topic (optional):** `[OPTIONAL TOPIC — otherwise pick the top unproduced idea from scripts/trending_topics.md]`

Steps:
1. Research and brainstorm a new trending topic in AI development (or use the topic above). Find one real, verifiable research paper for it and include its exact title, authors, and link.
2. Assign the next sequential filename stem using the format `video_[number]_[topic]` and write the complete script (~115–150 words for Shorts, or ~750–1,250 words for a 5–8 min Video) with VTuber expression/motion cues to `scripts/video_[number]_[topic].md`.
3. End the narration with:
   "The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns."
4. Generate the voiceover audio using the default deep female English voice (`edge-tts` `en-US-AvaMultilingualNeural` with `--pitch="-14Hz" --rate="+0%"`, reference in `audio/example_deep_female_ava.mp3`) and save it to `audio/video_[number]_[topic].wav`. Verify total duration matches the chosen format (45–60s for Shorts, 5–8 min for Videos).
5. Generate the synced subtitle file `subtitles/video_[number]_[topic].srt` and append the caption/minutes breakdown to `scripts/video_[number]_[topic].md`.
6. Create the video in the chosen format (45–60s portrait `1080x1920` for Shorts, or 5–8 min landscape `1920x1080` for Videos), combining clear visual diagrams with an animated VTuber speaker built from `assets/vtuber-assets/` (audio-driven lip-sync, subtle idle bobbing, gentle head-tilt/nod/head-shake on emphasis and problem beats, natural blinking, and expression changes matched to each section). Reveal a Subscribe button 5 seconds before the end of the video.
7. Export BOTH final videos into their separate folders:
   - `videos-clean/video_[number]_[topic]_clean.mp4` (with audio, without subtitles)
   - `videos-subtitled/video_[number]_[topic]_subtitled.mp4` (with audio and burned-in subtitles)
8. Update `scripts/trending_topics.md` to mark the topic completed, and keep all temporary/scratch files cleaned up so the repo stays tidy.
```
