# To-Do List — `manim-video`

## 1. Repository Cleanup & Organization
- [x] Clean up legacy build folders (`output/`, `script/`, `docs/`, `media/`, `models/`, starter notebook)
- [x] Standardize folder layout to `assets/`, `scripts/`, `videos-landscape/`, `videos-potrait/`, `subtitles/`, `audio/`
- [x] Rename all completed deliverables to `video_[number]_[topic]` convention (`video_4` through `video_12`)
- [x] Extract missing audio track for `video_10_basic_learning_models_architecture`
- [x] Create `scripts/trending_topics.md` with curated 2026 AI development video ideas
- [x] Update `instructions.md` with complete VTuber + deep female voice workflow and reusable prompt

## 2. Voice Selection
- [x] Generate example deep female English voice clips in `audio/`
- [x] Select default voice: **Deep Female Ava** (`en-US-AvaMultilingualNeural`, `--pitch="-14Hz" --rate="+0%"`) — reference kept at `audio/example_deep_female_ava.mp3`
- [x] Delete unused example audio clips (`aria`, `sonia`) and lock Ava preset into `instructions.md`

## 3. VTuber Assets Setup
- [x] Add transparent PNG VTuber sprites into `assets/vtuber-assets/` (`neutral`, `happy`, `thinking`, `surprised`, `blink`, etc.)
- [ ] Optional: adjust VTuber screen placement or animation intensity after reviewing `video_13`

## 4. Environment Check
- [x] Confirm `ffmpeg`, `Pillow`, `NumPy`, and `edge-tts` work cleanly with `python3`

## 5. Video 13 (`video_13_recursive_language_models`) — Completed
- [x] Choose format: **Shorts** (45–60s portrait `1080x1920`)
- [x] Pick topic & verify paper: *Recursive Language Models* (`https://arxiv.org/abs/2512.24601`)
- [x] Write script with VTuber cues in `scripts/video_13_recursive_language_models.md`
- [x] Generate all deliverables:
  - `audio/video_13_recursive_language_models.wav` (53.97s, deep female Ava voice)
  - `subtitles/video_13_recursive_language_models.srt` (and breakdown appended to script)
  - `videos-potrait/video_13_recursive_language_models_subtitled.mp4` (1080x1920, VTuber animated, Subscribe CTA at -5s, burned-in subtitles)

## 6. Video 14 (`video_14_parallel_agent_teams`) — Completed
- [x] Smooth damped VTuber rig (subtle sway/nods, restrained head-shake, hysteresis lip-sync) + dynamic presence (avatar smoothly glides out during full-screen middle diagrams/graphs and returns for results & outro)
- [x] Generate all deliverables (`scripts/video_14_parallel_agent_teams.md`, `audio/`, `subtitles/`, `videos-potrait/`, 56.93s)

## 7. Video 15 (`video_15_llm_agent_verification_gap`) — Revised
- [x] Format: **Long-form Landscape Video** (`1920x1080`, 16:9, 7m 15s, **no burned-in subtitles**) — *Benchmark Test-Time Scaling of General LLM Agents* (`https://arxiv.org/abs/2602.18998`)
- [x] Upgraded VTuber choreography: large centered avatar on hook → disappears for slides/graphs → smaller bottom-right explainer avatar with intermittent hide on transitions → returns at end, with full 7-shape viseme lip-sync and sparing smiles
- [x] Output to `videos-landscape/video_15_llm_agent_verification_gap_clean.mp4` and `thumbnails/video_15_llm_agent_verification_gap.png`

## 8. Video 16 (`video_16_hidden_chain_of_thought_safety`) - Completed
- [x] Format: **Long-form Landscape Video** (`1920x1080`, 16:9, 7m 09s, no burned-in subtitles) on *Controllable Chains of Thought Can Reveal Less, Even Without Evasion Training* (`https://arxiv.org/abs/2611.21799`)
- [x] Output to `videos-landscape/video_16_hidden_chain_of_thought_safety_clean.mp4` and `thumbnails/video_16_hidden_chain_of_thought_safety.png` (zero em dashes, natural expressions, 7-viseme lip-sync)

## 9. Next Up (`video_17`)
- [ ] Pick Option A (45-60s Short: `diffusion_speculative_decoding`) or Option B (5-8 min Landscape Video: `terminal_bench_coding_agents`) from `scripts/trending_topics.md`
