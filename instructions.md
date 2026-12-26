# ExplainThisPaper — Video Production Instructions

Complete workflow, specifications, and reusable prompt for producing AI/ML explainer videos in **two formats**—**Shorts** (45–60s portrait) and **Long-form Videos** (5–8 min landscape)—with a **VTuber-style animated speaker**, **deep female English voiceover**, **clean & subtitled renders**, and **SRT captions**.

---

## Video Formats

Every project uses the **exact same workflow, voice, VTuber speaker, naming convention, and deliverables**—only the duration, aspect ratio, and script length differ by format:

| Format | Duration | Resolution & Aspect Ratio | Script Length (~145–160 WPM) | Video Output Folder & Subtitles | Layout Notes |
| --- | --- | --- | --- | --- | --- |
| **1. Shorts** | **45–60 seconds** | Portrait `1080x1920` (9:16) | ~115–150 words | `videos-potrait/` (**burned-in subtitles**) | Visual diagrams in upper/middle safe zone; VTuber starts centered on hook, hides for dense graphs, returns for reactions & outro |
| **2. Videos** | **5–8 minutes** | Landscape `1920x1080` (16:9) | ~750–1,250 words | `videos-landscape/` (**NO burned-in subtitles** — use the `.srt` file) | VTuber appears large & centered in the middle for the hook, disappears for slides/graphs, reappears as a smaller bottom-right explainer avatar, disappears intermittently on slide/graph changes, and returns at the end |

All other rules (deep female English Ava voice, smooth dynamic VTuber animation with multi-viseme lip-sync, paper link, Subscribe button 5s before the end, 1 SRT + 1 audio + 1 script, and updating `scripts/trending_topics.md` after every video) are identical for both formats.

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
├── videos-landscape/
│   └── video_[number]_[topic]_clean.mp4       # Landscape 5–8 min videos (NO burned-in subtitles)
├── videos-potrait/
│   └── video_[number]_[topic]_subtitled.mp4   # Portrait 45–60s Shorts (WITH burned-in subtitles)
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
- Example for a Portrait Short (`video_16_diffusion_speculative_decoding`):
  - Script: `scripts/video_16_diffusion_speculative_decoding.md`
  - Video (burned-in subtitles): `videos-potrait/video_16_diffusion_speculative_decoding_subtitled.mp4`
  - Subtitle: `subtitles/video_16_diffusion_speculative_decoding.srt`
  - Audio: `audio/video_16_diffusion_speculative_decoding.wav`
- Example for a Landscape 5–8 min Video (`video_15_llm_agent_verification_gap`):
  - Script: `scripts/video_15_llm_agent_verification_gap.md`
  - Video (no burned-in subtitles): `videos-landscape/video_15_llm_agent_verification_gap_clean.mp4`
  - Subtitle: `subtitles/video_15_llm_agent_verification_gap.srt`
  - Audio: `audio/video_15_llm_agent_verification_gap.wav`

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

Include at the top of `scripts/video_[number]_[topic].md` a plain-text **Title**, **Description**, and **Other info** section (with **no bold formatting**, so Title & Description can be copy-pasted directly into YouTube). **Do NOT include `- Word Count:` or `- Status:` lines in script files.**

```text
Title: <Video title / hook>

Description:
- Paper: <Exact paper title>
- Authors: <Authors and affiliation>
- Link: <Direct paper URL>

Other info:
- ID: video_[number]_[topic]
- Format: <Shorts (45–60 seconds, Portrait 1080x1920, 9:16) | Video (5–8 minutes, Landscape 1920x1080, 16:9)>
- Voice: Default Deep Female English (en-US-AvaMultilingualNeural, --pitch="-14Hz" --rate="+0%")
```

Followed by:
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

### Step 5 — Create Video With VTuber Speaker (`videos-potrait/` or `videos-landscape/`)
- **Format:**
  - **Shorts (`videos-potrait/`):** Portrait `1080x1920` (9:16), **45–60 seconds**, `30` or `60` fps, dark modern background (`#10121A`), **WITH burned-in subtitles**.
  - **Videos (`videos-landscape/`):** Landscape `1920x1080` (16:9), **5–8 minutes**, `30` or `60` fps, dark modern background (`#10121A`), **NO burned-in subtitles** (YouTube uses the `.srt` file directly).
- **VTuber Speaker Animation, Mouth Movement & Dynamic Presence (`assets/vtuber-assets/`):**
  Animate the avatar cleanly so it feels alive, expressive, and never distracting:
  - **Dynamic Staging & Size Variation (Not Always On Screen):**
    1. **Hook (Center Stage):** Show the avatar **large and centered in the middle** of the frame for the opening hook to connect with the viewer.
    2. **Slide/Graph Transitions:** Smoothly slide/fade her **out** (~0.45–0.55 s cubic ease) when transitioning into dense graphs, charts, or slide changes so the visuals get full focus.
    3. **Explainer Mode (Smaller Bottom-Right):** Reintroduce her as a **smaller avatar in the bottom-right corner** while explaining slides, **hiding her again intermittently** on slide/graph transitions for pacing variety.
    4. **Outro Return:** Smoothly bring her back at the end for the closing takeaway and **Subscribe CTA**.
  - **Rich Multi-Viseme Mouth Movement:** Use all mouth-shape sprites (`neutral_closed.png`, `neutral_open_small.png`, `neutral_open.png`, `neutral_open_large.png`, `neutral_open_i.png`, `neutral_open_o.png`, `neutral_open_u.png`) driven by spoken word vowel/phoneme cues + audio RMS energy (with smooth ~70–90 ms transition damping so mouth movement is lively and natural, never stiff or flickering).
  - **Natural, Restrained Expressions (Do Not Overdo Reactions):**
    - **Default / Majority of Screen Time:** Use mostly **`neutral`** (with full 7-shape viseme lip-sync), **`thinking`** (`thinking_closed` / `thinking_open`) for analytical points, **`happy_closed`** for subtle warm moments/pauses, and **`blink`** (`blink.png`) **occasionally—not too often** (e.g., ~115 ms once every 6–8 seconds).
    - **Rare Accent Expressions (Only When Truly Earned):**
      - **`surprised`:** Only for a genuine "wow" moment—use **once** and hold smoothly for ~2–3 seconds (never repeat over and over).
      - **`happy_open`:** Only when something is genuinely exciting (brief).
      - **`laughing`:** Only when something is genuinely funny (rare).
  - **Smooth, Controlled Body Motion:** Keep movements gently damped—subtle breathing (±2.5–3.5 px vertical, 1.000–1.005 scale), light head sway (±1°–1.5° around the neck pivot), subtle emphasis nods (±5–6 px, ±1.5°), and restrained head-shakes (±7–9 px horizontal, ±2.4° tilt) on "myth / problem" beats.
- **Paper Link & Outro Card:**
  - Show the paper title, authors, and URL/arXiv ID cleanly near the end.
  - **Subscribe Button:** Reveal an animated red/accent **Subscribe** button **5 seconds before the end of the video**.
- **Export Video (format-dependent):**
  - **Shorts (45–60s portrait):** Export to `videos-potrait/video_[number]_[topic]_subtitled.mp4` (with audio + burned-in subtitles).
  - **Videos (5–8 min landscape):** Export to `videos-landscape/video_[number]_[topic]_clean.mp4` (with audio, **NO burned-in subtitles**).

### Step 6 — Update `scripts/trending_topics.md` & Final Verification Checklist
**Always update `scripts/trending_topics.md` after every video is created:**
1. Move the finished video out of the active backlog and add it to the **Completed Videos Archive** table.
2. Increment `Next available video number`.
3. Keep fresh ideas in **both** backlog tracks (**Option A: 45–60s Shorts Ideas** and **Option B: 5–8 min Long-Form Video Ideas** — two distinct options, one suited for a quick Short and one for a deeper explanation, noting that any topic can be adapted to either format).

Before finishing any video, verify all required files exist and match `video_[number]_[topic]`:
- [ ] `scripts/video_[number]_[topic].md` (plain-text `Title:`, `Description:`, and `Other info:` with no bold and no `Word Count`/`Status` lines, full script, and caption breakdown)
- [ ] `audio/video_[number]_[topic].wav` (deep female Ava voice, 45–60s for Shorts / 5–8 min for Videos)
- [ ] `subtitles/video_[number]_[topic].srt` (cleanly synced SRT)
- [ ] Video file in the matching folder:
  - Shorts: `videos-potrait/video_[number]_[topic]_subtitled.mp4` (`1080x1920`, 45–60s, burned-in subtitles)
  - Landscape Video: `videos-landscape/video_[number]_[topic]_clean.mp4` (`1920x1080`, 5–8 min, **no burned-in subtitles**)
- [ ] `scripts/trending_topics.md` updated (finished video archived, next video number incremented, Shorts + Long-form options kept fresh).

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
2. Assign the next sequential filename stem using the format `video_[number]_[topic]` and write the complete script (~115–150 words for Shorts, or ~750–1,250 words for a 5–8 min Video) with VTuber expression/motion cues to `scripts/video_[number]_[topic].md`, starting with the plain-text `Title:`, `Description:`, and `Other info:` sections (no bold formatting, and do NOT include Word Count or Status lines).
3. End the narration with:
   "The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns."
4. Generate the voiceover audio using the default deep female English voice (`edge-tts` `en-US-AvaMultilingualNeural` with `--pitch="-14Hz" --rate="+0%"`, reference in `audio/example_deep_female_ava.mp3`) and save it to `audio/video_[number]_[topic].wav`. Verify total duration matches the chosen format (45–60s for Shorts, 5–8 min for Videos).
5. Generate the synced subtitle file `subtitles/video_[number]_[topic].srt` and append the caption/minutes breakdown to `scripts/video_[number]_[topic].md`.
6. Create the video in the chosen format (45–60s portrait `1080x1920` for Shorts, or 5–8 min landscape `1920x1080` for Videos), combining clear visual diagrams with a smoothly animated VTuber speaker built from `assets/vtuber-assets/`. Start with the avatar large and centered in the middle for the hook, smoothly hide her on slide/graph transitions, bring her back as a smaller bottom-right explainer avatar (hiding her intermittently for dense slides/graphs), and bring her back at the end. Use all multi-viseme mouth shapes (`neutral_open_small`, `neutral_open`, `neutral_open_large`, `neutral_open_i`, `neutral_open_o`, `neutral_open_u`) synced to words/audio. Keep expressions natural: mostly `neutral`, `thinking`, subtle `happy_closed`, and occasional blinking (every 6–8s, not too often); use `surprised` at most once for a genuine "wow" moment (held 2–3s, never repeated), and use `happy_open` (exciting) or `laughing` (funny) only rarely. Keep body/head motion gently damped, and reveal a Subscribe button 5 seconds before the end.
7. Export the video into the matching folder:
   - **Shorts (45–60s portrait):** `videos-potrait/video_[number]_[topic]_subtitled.mp4` (with burned-in subtitles).
   - **Videos (5–8 min landscape):** `videos-landscape/video_[number]_[topic]_clean.mp4` (**NO burned-in subtitles** — subtitles live in `subtitles/`).
8. Always update `scripts/trending_topics.md` after creating the video (move the finished topic to the Completed Archive, increment the next video number, and keep fresh Shorts and Long-Form options ready), and keep temporary/scratch files cleaned up.
```
