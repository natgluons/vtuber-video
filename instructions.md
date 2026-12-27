# ExplainThisPaper: Video Production Instructions

Complete workflow, specifications, and reusable prompt for producing AI/ML explainer videos in **two formats**: **Shorts** (45-60s portrait) and **Long-form Videos** (5-8 min landscape), with a **VTuber-style animated speaker**, **deep female English voiceover**, and **SRT captions**.

---

## Video Formats

Every project uses the **exact same workflow, voice, VTuber speaker, naming convention, and deliverables**; only the duration, aspect ratio, subtitle burn-in, and script length differ by format:

| Format | Duration | Resolution & Aspect Ratio | Script Length (~145-160 WPM) | Video Output Folder & Subtitles | Layout Notes |
| --- | --- | --- | --- | --- | --- |
| **1. Shorts** | **45-60 seconds** | Portrait `1080x1920` (9:16) | ~115-150 words | `videos-potrait/` (**burned-in subtitles**) + `thumbnails/` (Portrait `1080x1920` PNG) | Visual diagrams in upper/middle safe zone; VTuber starts centered on hook, hides for dense graphs, returns for reactions & outro |
| **2. Videos** | **5-8 minutes** | Landscape `1920x1080` (16:9) | ~750-1,250 words | `videos-landscape/` (**NO burned-in subtitles**; use the `.srt` file) + `thumbnails/` (Landscape `1280x720` PNG) | VTuber appears large & centered in the middle for the hook, disappears for slides/graphs, reappears as a smaller bottom-right explainer avatar, disappears intermittently on slide/graph changes, and returns at the end |

All other rules (deep female English Ava voice, smooth dynamic VTuber animation with multi-viseme lip-sync, paper link, Subscribe button 5s before the end, 1 SRT + 1 audio + 1 script, no em dashes, and updating `scripts/trending_topics.md` after every video) are identical for both formats.

---

## 1. Repository Structure & Naming Rules

Keep this repository clean. It should contain **only** these directories and docs:

```text
vtuber-video/
├── README.md                              # Channel homepage & links
├── instructions.md                        # Master instructions & prompt (read this first)
├── TODO.md                                # Active setup & production checklist
├── assets/
│   └── vtuber-assets/                     # Transparent PNG sprites for the VTuber speaker
├── scripts/
│   ├── trending_topics.md                 # Brainstormed trending AI topics & backlog
│   └── video_[number]_[topic].md          # Script, paper link, expression cues & summary
├── videos-landscape/
│   └── video_[number]_[topic]_clean.mp4       # Landscape 5-8 min videos (NO burned-in subtitles)
├── videos-potrait/
│   └── video_[number]_[topic]_subtitled.mp4   # Portrait 45-60s Shorts (WITH burned-in subtitles)
├── thumbnails/
│   └── video_[number]_[topic].png             # Portrait 1080x1920 (Shorts) or Landscape 1280x720 (Videos)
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

- `[number]`: Next sequential integer (e.g., `13`, `14`, `15`; check `scripts/trending_topics.md` for the latest number).
- `[topic]`: Concise `snake_case` topic slug (e.g., `recursive_language_models`).
- Example for a Portrait Short (`video_17_diffusion_speculative_decoding`):
  - Script: `scripts/video_17_diffusion_speculative_decoding.md`
  - Video (burned-in subtitles): `videos-potrait/video_17_diffusion_speculative_decoding_subtitled.mp4`
  - Thumbnail (portrait `1080x1920`): `thumbnails/video_17_diffusion_speculative_decoding.png`
  - Subtitle: `subtitles/video_17_diffusion_speculative_decoding.srt`
  - Audio: `audio/video_17_diffusion_speculative_decoding.wav`
- Example for a Landscape 5-8 min Video (`video_16_hidden_chain_of_thought_safety`):
  - Script: `scripts/video_16_hidden_chain_of_thought_safety.md`
  - Video (no burned-in subtitles): `videos-landscape/video_16_hidden_chain_of_thought_safety_clean.mp4`
  - Thumbnail (landscape `1280x720`): `thumbnails/video_16_hidden_chain_of_thought_safety.png`
  - Subtitle: `subtitles/video_16_hidden_chain_of_thought_safety.srt`
  - Audio: `audio/video_16_hidden_chain_of_thought_safety.wav`

---

## 2. End-to-End Production Flow

Every new video follows these exact steps:

### Step 1: Read Instructions & Pick/Brainstorm Topic
1. Read `instructions.md` and `scripts/trending_topics.md`.
2. Brainstorm or search for a **new trending topic in AI/ML development** (prefer recent arXiv papers or breakthroughs not yet covered in `scripts/`).
3. Find **one primary research paper** (verify exact title, authors, and direct URL such as `https://arxiv.org/abs/...`).
4. Add the new idea to `scripts/trending_topics.md` (or mark an existing idea as `In Progress`).

### Step 2: Write the Script (`scripts/video_[number]_[topic].md`)
Match the spoken word count to the chosen format at natural speaking pace (~145-160 WPM):
- **Shorts (45-60s portrait):** **115-150 words**, tight 5-beat pacing (Hook 0-5s -> Problem 5-15s -> Core Paper Idea 15-38s -> Result 38-50s -> Outro/CTA 50-60s).
- **Videos (5-8 min landscape):** **750-1,250 words**, deeper walkthrough (Hook & Motivation -> Background/Problem -> Architecture/Method Step-by-Step -> Walkthrough Example -> Experiments, Benchmarks & Limitations -> Takeaways & Outro/CTA).

**Writing Style Rules (Strict):**
- **NEVER use em dashes** anywhere in scripts, titles, descriptions, on-screen visual labels, or subtitles. Use commas, periods, colons, or parentheses instead.
- Keep sentences crisp, natural, and easy to speak aloud.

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
- Format: <Shorts (45-60 seconds, Portrait 1080x1920, 9:16) | Video (5-8 minutes, Landscape 1920x1080, 16:9)>
- Voice: Default Deep Female English (en-US-AvaMultilingualNeural, --pitch="-14Hz" --rate="+0%")
```

Followed by:
- Full script paragraphs (zero em dashes)
- Beat-by-beat visual & VTuber direction (staging, motion cues like `[head_shake]`, `[nod]`, and natural `neutral` 7-viseme speaking)
- After audio/SRT generation, append the **Caption / Minutes Breakdown** (SRT cue list) for easy YouTube description copy-pasting.

### Step 3: Generate Deep Female English Voiceover (`audio/video_[number]_[topic].wav`)
- **Voice Style:** Deep, warm, confident **female voice in English** (locked default: **Ava**, reference sample at `audio/example_deep_female_ava.mp3`).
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
- Verify total audio duration matches the target format (`ffprobe`): **45-60 seconds** for Shorts, or **5-8 minutes** for Videos. Tighten or expand the script if outside that range.

### Step 4: Generate Subtitle File (`subtitles/video_[number]_[topic].srt`)
- Generate accurately timed SRT captions (2-6 words per cue for Shorts, 5-10 words for Landscape, max 2 lines, natural phrase breaks, zero em dashes, and avoid splitting articles/prepositions awkwardly).
- Use `edge-tts` WordBoundary alignment mapped back to exact script spelling/punctuation.
- Save to `subtitles/video_[number]_[topic].srt`.

### Step 5: Create Video With VTuber Speaker (`videos-potrait/` or `videos-landscape/`)
- **Format:**
  - **Shorts (`videos-potrait/`):** Portrait `1080x1920` (9:16), **45-60 seconds**, `30` or `60` fps, dark modern background (`#10121A`), **WITH burned-in subtitles**.
  - **Videos (`videos-landscape/`):** Landscape `1920x1080` (16:9), **5-8 minutes**, `30` or `60` fps, dark modern background (`#10121A`), **NO burned-in subtitles** (YouTube uses the `.srt` file directly).
- **VTuber Speaker Animation, Mouth Movement & Dynamic Presence (`assets/vtuber-assets/`):**
  Animate the avatar cleanly so it feels alive, expressive, and never distracting:
  - **Dynamic Staging & Size Variation (Not Always On Screen):**
    1. **Hook (Zoomed-In Center Stage: Silent Reactions Only, No Talking Lip-Sync):** Start with a **large, zoomed-in centered avatar** reacting expressively **without talking/mouth-flapping lip-sync**: open with **`surprised` (shocked)** and transition naturally into **`confused_closed`**, **`confused_open`**, **`questioning_closed`**, or **`questioning_open`** as the hook question lands, then smoothly glide/fade her **out** (~0.45s cubic ease) so the avatar is gone right after the hook finishes.
    2. **Explainer Mode (Smaller Bottom-Right + Talking Lip-Sync Starts Here):** Save facial **talking/multi-viseme lip-sync strictly for the explanation beats** (never in the hook). When she reappears as a **smaller avatar in the bottom-right corner**, start cleanly with her normal **`neutral`** 7-viseme speaking expression explaining the concept (no forced happy face right after shocked).
    3. **Kinetic Term-Intro Moments (Never Leave the Middle Empty):** Whenever introducing a new method/term or before a full-screen diagram starts, fill the center with **large stacked kinetic words revealing word-by-word on cue** (e.g., `VECTOR` -> `POLICY` -> `OPTIMIZATION` -> `OR VPO`) alongside the **centered avatar** (talking in `neutral` 7-viseme lip-sync), then smoothly glide the avatar **out** and **move/dock the title up to the top** right before the pipeline or graph begins building.
    4. **Slide/Graph Focus & Outro Return:** Hide the avatar during dense full-screen graphs/pipelines so visuals get full focus, and smoothly bring her back on the bottom-right at the end for the closing takeaway and **Subscribe CTA**.
  - **Rich Multi-Viseme Mouth Movement (For Explanation Beats Only):** Use all mouth-shape sprites (`neutral_closed.png`, `neutral_open_small.png`, `neutral_open.png`, `neutral_open_large.png`, `neutral_open_i.png`, `neutral_open_o.png`, `neutral_open_u.png`, `thinking_closed.png`, `thinking_open.png`, plus `confused_closed.png`, `confused_open.png`, `questioning_closed.png`, `questioning_open.png`) driven by spoken word vowel/phoneme cues + audio RMS energy (with smooth ~70-90 ms transition damping so mouth movement is lively and natural, never stiff or flickering). Keep the hook reaction non-talking (silent reaction poses only).
  - **Lively, Natural Expressions (Engaging, Never Stiff or Stuck):**
    - On the **Hook**, use non-talking reaction poses: **`surprised`** (shocked) transitioning into **`confused_closed` / `confused_open` / `questioning_closed` / `questioning_open`**, then glide out and return in **`neutral`** (with full 7-shape viseme talking lip-sync) to explain (no happy face right after shocked).
    - During explanations and outro, sprinkle in occasional short natural **smiles** (`happy_closed` / `happy_open`, ~0.3-0.45s max on upbeat/outro moments, never held too long) and brief **`thinking` / `confused` / `questioning`** beats (~0.4-0.55s max) so the speaker stays lively without ever looking stuck.
    - Keep **`blink`** (`blink.png`) **occasional, not too often** (e.g., ~115 ms once every 6-8 seconds), and settle into **`happy_closed`** once she finishes speaking at the end.
  - **Dynamic, Context-Synced Visuals & Graphs (Never Empty, Stagnant, or Premature):**
    - Every graph, chart, diagram, card, and annotation MUST **appear right when its exact concept or number is spoken in the narration, never before that**. Use exact WordBoundary timestamps so each bar, curve segment, arrow, token block, or callout triggers on cue.
    - Never leave the middle of the screen blank while introducing a term or waiting for a diagram: use kinetic word-by-word title reveals with the centered avatar, then morph/dock the title to the top as the avatar exits and the diagram builds.
    - Keep graphs and diagrams **actively visualized, never stagnant**: continuously animate data drawing in (curves tracing left-to-right, bars rising smoothly, tokens/packets flowing along pipelines, active element highlights/pulses, moving playheads, and progressive stage reveals) so the screen feels alive while the narrator explains each point.
  - **Lively, Playfully Shakey Body & Head Motion:** Keep movements noticeably lively and expressive (slightly more energetic and shakey than minimal static sway, while still smoothly damped so viewers stay focused): bouncy breathing & speech-driven bob (±4.5-6.5 px vertical, 1.000-1.010 scale), lively head sway and conversational tilt (±2.2°-3.2° around the neck pivot, ±4-5.5 px horizontal drift), expressive emphasis nods (±8-10 px, ±2.5°), and punchy head-shakes (±11-13 px horizontal, ±3.5° tilt) on "myth / problem" beats.
- **Paper Link & Outro Card:**
  - Show the paper title, authors, and URL/arXiv ID cleanly near the end.
  - **Subscribe Button:** Reveal an animated red/accent **Subscribe** button **5 seconds before the end of the video**.
- **Export Video & Always Create Thumbnail (`thumbnails/video_[number]_[topic].png`):**
  - **Shorts (45-60s portrait):** Export video to `videos-potrait/video_[number]_[topic]_subtitled.mp4` (with audio + burned-in subtitles), and create a **portrait `1080x1920`** thumbnail at `thumbnails/video_[number]_[topic].png`.
  - **Videos (5-8 min landscape):** Export video to `videos-landscape/video_[number]_[topic]_clean.mp4` (with audio, **NO burned-in subtitles**), and create a **landscape `1280x720`** thumbnail at `thumbnails/video_[number]_[topic].png`.
  - **Thumbnail Design Rules (Always Check Previous Thumbnails First):**
    - Always inspect recent thumbnails in `thumbnails/` before designing the new one so every thumbnail feels fresh and **variative** (never repeat the exact same template back-to-back).
    - **Strict Avatar Alternation Rule (Check Previous Thumbnail First):** Do NOT use the VTuber avatar on every thumbnail back-to-back. **Alternate cleanly with the immediately preceding video:** if the previous video's thumbnail included the avatar, the next video's thumbnail should **NOT** include the avatar (pure-graphic/diagram/chart style); if the previous video's thumbnail had **NO** avatar, the next one **SHOULD** include the avatar.
    - Vary layout (avatar left, right, bottom-center, or omitted), color accents, visual props (line graphs, bar charts, versus splits, loops, architecture grids, terminal cards), and avatar expressions; on the alternating thumbnails that include the avatar, prefer expressive curiosity/reaction faces like `confused_closed`, `confused_open`, `questioning_closed`, `questioning_open`, `surprised`, or `thinking` more often to boost curiosity and click-through.
    - Keep main headline text large, high-contrast, readable at mobile size, and with **zero em dashes**.

### Step 6: Update `scripts/trending_topics.md` & Final Verification Checklist
**Always update `scripts/trending_topics.md` after every video is created:**
1. Move the finished video out of the active backlog and add it to the **Completed Videos Archive** table.
2. Increment `Next available video number`.
3. Keep fresh ideas in **both** backlog tracks (**Option A: 45-60s Shorts Ideas** and **Option B: 5-8 min Long-Form Video Ideas**, two distinct options: one suited for a quick Short and one for a deeper explanation, noting that any topic can be adapted to either format).

Before finishing any video, verify all required files exist and match `video_[number]_[topic]`:
- [ ] `scripts/video_[number]_[topic].md` (plain-text `Title:`, `Description:`, and `Other info:` with no bold, no `Word Count`/`Status` lines, zero em dashes, full script, and caption breakdown)
- [ ] `audio/video_[number]_[topic].wav` (deep female Ava voice, 45-60s for Shorts / 5-8 min for Videos)
- [ ] `subtitles/video_[number]_[topic].srt` (cleanly synced SRT, zero em dashes)
- [ ] Video file in the matching folder:
  - Shorts: `videos-potrait/video_[number]_[topic]_subtitled.mp4` (`1080x1920`, 45-60s, burned-in subtitles)
  - Landscape Video: `videos-landscape/video_[number]_[topic]_clean.mp4` (`1920x1080`, 5-8 min, **no burned-in subtitles**)
- [ ] Thumbnail: `thumbnails/video_[number]_[topic].png` (Portrait `1080x1920` for Shorts, Landscape `1280x720` for Videos; variative vs. previous thumbnails, avatar optional, zero em dashes)
- [ ] `scripts/trending_topics.md` updated (finished video archived, next video number incremented, Shorts + Long-form options kept fresh).

---

## 3. Complete Copy-Paste Prompt (For Creating a New Video)

Use this prompt whenever you want an AI agent to produce the next video end-to-end:

```text
Read /Users/natasha/coding-projects/manim-video/instructions.md and /Users/natasha/coding-projects/manim-video/scripts/trending_topics.md first.

Then create the next video following the full workflow:
- Format: [SHORTS (45-60s portrait 1080x1920) | VIDEO (5-8 min landscape 1920x1080)]
- Topic (optional): [OPTIONAL TOPIC, otherwise pick the top unproduced idea from scripts/trending_topics.md]

Steps:
1. Research and brainstorm a new trending topic in AI development (or use the topic above). Find one real, verifiable research paper for it and include its exact title, authors, and link.
2. Assign the next sequential filename stem using the format `video_[number]_[topic]` and write the complete script (~115-150 words for Shorts, or ~750-1,250 words for a 5-8 min Video) with VTuber expression/motion cues to `scripts/video_[number]_[topic].md`, starting with the plain-text `Title:`, `Description:`, and `Other info:` sections (no bold formatting, do NOT include Word Count or Status lines, and NEVER use em dashes anywhere in scripts, titles, descriptions, visuals, or subtitles).
3. End the narration with:
   "The full paper is linked in the description. Click subscribe to follow ExplainThisPaper for more simple AI and machine learning breakdowns."
4. Generate the voiceover audio using the default deep female English voice (`edge-tts` `en-US-AvaMultilingualNeural` with `--pitch="-14Hz" --rate="+0%"`, reference in `audio/example_deep_female_ava.mp3`) and save it to `audio/video_[number]_[topic].wav`. Verify total duration matches the chosen format (45-60s for Shorts, 5-8 min for Videos).
5. Generate the synced subtitle file `subtitles/video_[number]_[topic].srt` (zero em dashes) and append the caption/minutes breakdown to `scripts/video_[number]_[topic].md`.
6. Create the video in the chosen format (45-60s portrait `1080x1920` for Shorts, or 5-8 min landscape `1920x1080` for Videos), combining lively, dynamic visual diagrams and graphs (zero em dashes) with a smoothly animated VTuber speaker built from `assets/vtuber-assets/`. Make sure graphs and visuals are actively animated (never stagnant) and only appear on screen right when their exact context or number is being spoken, never before that (sync triggers to WordBoundary timestamps). Start with a zoomed-in centered avatar reacting silently on the hook (NO talking/mouth-flapping lip-sync in the hook; save talking lip-sync strictly for explanations): open with `surprised` (shocked) and transition into `confused_closed`, `confused_open`, `questioning_closed`, or `questioning_open`, then smoothly hide her so she is gone. When she reappears smaller on the bottom-right, start cleanly in her normal `neutral` 7-viseme talking expression explaining (no forced happy face right after shocked). Whenever introducing a new term or method (so the middle of the screen is never empty), reveal large stacked kinetic words one-by-one on cue alongside the centered avatar (like `VECTOR` -> `POLICY` -> `OPTIMIZATION`), then glide the avatar out and move/dock the title up to the top right as the full-screen pipeline or graph begins building. Hide the avatar during dense full-screen slides/graphs, and bring her back on the bottom-right at the end. Use all multi-viseme mouth shapes (`neutral_open_small`, `neutral_open`, `neutral_open_large`, `neutral_open_i`, `neutral_open_o`, `neutral_open_u`, `thinking_closed`, `thinking_open`, `confused_closed`, `confused_open`, `questioning_closed`, `questioning_open`) synced to words/audio during explanations. Keep expressions lively and natural: sprinkle in brief `thinking`/`confused`/`questioning` accents (~0.4-0.55s) and occasional short smiles (~0.3-0.45s max on upbeat/outro moments, never held too long), keep blinking occasional (every 6-8s, not too often), and settle into `happy_closed` after speech finishes at the end. Keep body/head motion lively and slightly shakey/bouncy (more expressive sway, speech bob, nods, and head-shakes while staying smooth), and reveal a Subscribe button 5 seconds before the end.
7. Export the video and always create a matching thumbnail in `thumbnails/video_[number]_[topic].png`:
   - Shorts (45-60s portrait): `videos-potrait/video_[number]_[topic]_subtitled.mp4` (with burned-in subtitles) + Portrait `1080x1920` thumbnail.
   - Videos (5-8 min landscape): `videos-landscape/video_[number]_[topic]_clean.mp4` (NO burned-in subtitles; subtitles live in `subtitles/`) + Landscape `1280x720` thumbnail.
   - Before designing the thumbnail, check the previous video's thumbnail in `thumbnails/` so the new one is variative AND follows strict avatar alternation: if the previous video's thumbnail used the VTuber avatar, the next one should NOT include the avatar (pure graphic/diagram/chart); if the previous one did NOT use the avatar, the next one SHOULD include the avatar (favoring expressive faces like `confused`, `questioning`, `surprised`, or `thinking`). Vary layout, color accents, and visual props/graphs every time.
8. Always update `scripts/trending_topics.md` after creating the video (move the finished topic to the Completed Archive, increment the next video number, and keep fresh Shorts and Long-Form options ready), and keep temporary/scratch files cleaned up.
```
