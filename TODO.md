# To-Do List — `manim-video`

## 1. Repository Cleanup & Organization
- [x] Clean up legacy build folders (`output/`, `script/`, `docs/`, `media/`, `models/`, starter notebook)
- [x] Standardize folder layout to `assets/`, `scripts/`, `videos-clean/`, `videos-subtitled/`, `subtitles/`, `audio/`
- [x] Rename all completed deliverables to `video_[number]_[topic]` convention (`video_4` through `video_12`)
- [x] Extract missing audio track for `video_10_basic_learning_models_architecture`
- [x] Create `scripts/trending_topics.md` with curated 2026 AI development video ideas
- [x] Update `instructions.md` with complete VTuber + deep female voice workflow and reusable prompt

## 2. Voice Selection
- [x] Generate example deep female English voice clips in `audio/`
- [x] Select default voice: **Deep Female Ava** (`en-US-AvaMultilingualNeural`, `--pitch="-14Hz" --rate="+0%"`) — reference kept at `audio/example_deep_female_ava.mp3`
- [x] Delete unused example audio clips (`aria`, `sonia`) and lock Ava preset into `instructions.md`

## 3. VTuber Assets Setup (Action Needed From You)
- [ ] Add your transparent PNG VTuber sprites into `assets/vtuber-assets/` (see `assets/vtuber-assets/README.md` for recommended file names like `neutral_closed.png`, `neutral_open.png`, `happy_open.png`, `thinking_open.png`, `surprised_open.png`, `blink.png`)
- [ ] Confirm preferred VTuber screen placement (e.g., bottom-right corner vs. lower-center) and animation intensity (subtle vs. expressive head nods/shakes)

## 4. Environment Check (Before Generating `video_13`)
- [ ] Verify Python / Manim environment works for rendering (`.venv` currently points to miniconda Python — recreate or update `.venv` if miniconda was moved/removed)
- [ ] Confirm `ffmpeg`, `Pillow`, and `edge-tts` are available in the active Python environment

## 5. Produce Next Video (`video_13_recursive_language_models`)
- [x] Choose format: **Shorts** (45–60s portrait `1080x1920`)
- [x] Pick topic & verify paper: *Recursive Language Models* (`https://arxiv.org/abs/2512.24601`)
- [x] Write script with VTuber cues in `scripts/video_13_recursive_language_models.md`
- [ ] Generate remaining deliverables once VTuber sprites are ready:
  - `audio/video_13_recursive_language_models.wav` (45–60s, deep female Ava voice)
  - `subtitles/video_13_recursive_language_models.srt` (and append breakdown to script)
  - `videos-clean/video_13_recursive_language_models_clean.mp4` (1080x1920, VTuber animated, Subscribe CTA at -5s)
  - `videos-subtitled/video_13_recursive_language_models_subtitled.mp4` (with burned-in subtitles)
