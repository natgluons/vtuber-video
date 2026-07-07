# Video Workflow

## Folder Layout

- `script/helper_render_with_audio.py`
  Shared helper script for reusable render/audio flow.
- `script/`
  Stores one Python file per video.
- `audio/`
  Stores generated narration, captions, and temporary audio assets.
- `output/`
  Stores rendered video files.
- `sample_voice.mpeg`
  Reusable source voice sample for voice cloning.

## Naming Format

Each new video gets its own script in `script/`:

- `script/video1_retries_ddos_video.py`
- `script/video2_some_other_topic.py`
- `script/video3_another_topic.py`

Recommended pattern:

- `video<number>_<short_topic_slug>.py`

Output files should follow the same base slug:

- `output/video1_retries_ddos_video_landscape.mp4`
- `output/video1_retries_ddos_video_potrait.mp4`

If raw intermediates are kept, use:

- `output/video1_retries_ddos_video_landscape_raw.mp4`
- `output/video1_retries_ddos_video_potrait_raw.mp4`

## Per-Video Script Responsibilities

Each file in `script/` is self-contained for that video and should define:

- title
- narration lines
- animation scenes
- caption generation
- final landscape and portrait exports

## Standard Workflow

1. Copy the latest video script template into a new numbered file.
2. Rename the file using the next video number and topic slug.
3. Update:
   - `TITLE`
   - `VIDEO_SLUG`
   - narration text
   - scene visuals and timing
4. Build the video:

```bash
.venv/bin/python script/video1_retries_ddos_video.py --build
```

5. If only captions need to be regenerated:

```bash
.venv/bin/python script/video1_retries_ddos_video.py --captions-only
```

## Notes

- `VIDEO_SLUG` should match the filename intent, for example `video2_cache_stampede`.
- Keep generated models, temporary audio, and rendered outputs out of Git unless there is a specific reason to commit them.
- The current convention uses `potrait` in output filenames because that is the requested project naming format.
