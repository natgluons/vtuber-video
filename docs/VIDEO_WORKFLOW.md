# Video Workflow

Short-form (YouTube Shorts, portrait 1080x1920) videos generated from a JSON
storyboard: cloned-voice narration + Manim animations + burned-in captions.

## Repository Layout

```
.
├── .gitignore
├── instructions.txt          # Task brief for the current video
├── docs/
│   └── VIDEO_WORKFLOW.md      # This file
├── script/                    # All Python: generator, per-video builders, JSON storyboards
│   ├── generate_manim_from_json.py   # Core JSON -> Manim generator
│   ├── build_videoN.py               # Per-video build pipeline (TTS + render + captions)
│   ├── videoN_<topic>.py             # Generated Manim scene (do not hand-edit)
│   ├── videoN.json                   # Storyboard (narration + visuals)
│   ├── sample_voice.mpeg             # Reference voice for cloning
│   └── narration/                    # Source narration text for older videos
├── output/
│   ├── videoN_<topic>/               # One folder per finished video
│   │   ├── videoN_<topic>_captioned.mp4   # audio + burn-in subtitles
│   │   ├── videoN_<topic>_clean.mp4       # audio, no subtitles
│   │   ├── videoN_<topic>.srt             # subtitle text
│   │   └── videoN_<topic>_audio.wav       # audio only
├── models/                    # Local Chatterbox TTS weights (gitignored)
└── assets/                    # Reference SVGs / notebooks (misc)
```

`audio/` and `media/` are regenerable scratch dirs recreated automatically by
the build scripts; they are gitignored and do not need to be kept.

## How to run

```bash
# activate the venv used by the repo
source .venv/bin/activate

# generate the Manim scene from a storyboard (optional standalone step)
python script/generate_manim_from_json.py script/video6.json

# full build: narration -> render -> captions -> 4 outputs
.venv/bin/python script/build_video11.py
```

Only edit `script/generate_manim_from_json.py` when you want prettier / custom
animations. The per-video `videoN_<topic>.py` file is auto-generated.

## Standard Workflow (new video)

1. Copy an existing storyboard, e.g. `script/video11.json` -> `script/video12.json`.
2. Update the JSON: `video_id`, `slug`, `title`, narration `text`, and `visuals`.
3. Copy `script/build_video11.py` -> `script/build_video12.py` and update the
   top-level constants (`JSON_PATH`, `VIDEO_SLUG`, output paths, final CTA text).
4. Run the build:

   ```bash
   .venv/bin/python script/build_video12.py
   ```

5. The build writes the standard 4 outcomes into `output/video12_<topic>/`.
   Move/rename outputs into that folder shape if the script targets the flat dir.

## Output Contract

Every finished video should live in `output/videoN_<topic>/` and provide four
outcomes:

| File | Contents |
| --- | --- |
| `videoN_<topic>_captioned.mp4` | Video with audio **and** burn-in subtitles |
| `videoN_<topic>_clean.mp4` | Video with audio, **no** subtitles |
| `videoN_<topic>.srt` | Subtitle text track |
| `videoN_<topic>_audio.wav` | Audio only |

## Visual Templates

The generator supports reusable visual types referenced from the JSON
`visuals[].type`, e.g.:

`text_card`, `roadmap_steps`, `benchmark_score_bars`, `synthesis_funnel`,
`action_space_menu`, `reference_card`, plus several ML-specific diagrams.

`reference_card` is the outro card; set `show_subscribe: true` and
`subscribe_cue_seconds` to reveal the subscribe button that many seconds before
the end of the segment.

## Notes

- `slug` should match the topic, e.g. `video11_getting_into_ai_engineering`.
- Keep `models/`, `media/`, `output/`, and audio scratch out of Git.
- The caption burner draws each SRT cue as a PNG and overlays it with ffmpeg,
  because some Homebrew ffmpeg builds ship without the libass `subtitles` filter.
