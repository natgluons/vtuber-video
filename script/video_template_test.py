from __future__ import annotations

import sys
from pathlib import Path

from video_template_longform import AutoLongformLandscape as TemplateLandscape
from video_template_longform import AutoLongformPortrait as TemplatePortrait
import video_template_longform as template


template.TITLE = "Template YAML Test"
template.VIDEO_SLUG = "video_template_test"
template.RAW_SCRIPT_TEXT = """
=== TTS_LONGFORM_S02 ===
File name: S02.wav

Timeouts define when waiting stops and failure handling begins.

If the timeout is too high, resources stay stuck for too long.

If the timeout is too low, normal requests can fail and trigger retries.

Start with latency percentiles and choose a false-timeout rate you can tolerate.
"""

template.ANIMATION_YAML = """
- id: "S02"
  title: "Timeouts are failure boundaries"
  estimated_duration_seconds: 36
  tts_file_name: "S02.wav"
  voiceover_ref: "TTS_LONGFORM_S02"
  purpose: "Explain that every remote call needs a timeout and that the value should come from latency data."
  on_screen_text:
    - "Resources get stuck"
    - "Too high: slow failure"
    - "Too low: false failure"
    - "Start from percentiles"
  visual_plan: "Show one oversized wait timeline, then a large too-high versus too-low comparison, then a simple latency curve with a timeout threshold. Keep the primary visual large in portrait."
  manim_objects:
    - id: "request_timeline"
      type: "timeline"
      description: "Horizontal wait timeline for a remote call."
    - id: "resource_tokens"
      type: "tokens"
      description: "Memory, thread, connection, and port tokens held while waiting."
    - id: "latency_curve"
      type: "graph"
      description: "Simple latency distribution with percentile markers."
    - id: "timeout_threshold"
      type: "vertical_line"
      description: "Line showing chosen timeout value."
  animation_beats:
    - beat: 1
      description: "A request waits and holds resource tokens."
    - beat: 2
      description: "Move the timeout threshold too far right, then too far left."
    - beat: 3
      description: "Place timeout near p99.9 after choosing an acceptable false-timeout rate."
  sync_anchors:
    - id: "S02_A01"
      phrase: "a timeout is a boundary"
      visual_action: "Draw a vertical boundary on the request timeline."
    - id: "S02_A02"
      phrase: "too high, and failure takes forever"
      visual_action: "Move timeout line far right and keep resource tokens locked."
    - id: "S02_A03"
      phrase: "too low, and normal slow requests look broken"
      visual_action: "Move timeout line left so valid requests cross it."
    - id: "S02_A04"
      phrase: "start with the latency metrics of the downstream service"
      visual_action: "Reveal latency curve and percentile markers."
  manim_notes: "Do not place text inside boxes. Keep labels floating next to visuals. Make the main animation fill most of the portrait frame. Burn captions from narration timestamps so subtitle timing follows audio instead of fixed scene windows. End with a centered read-more citation stack, with title, author, and DOI large enough to read comfortably in Shorts."
"""

template.SCRIPT_PATH = Path(__file__).resolve()
template.SCRIPT_DIR = template.SCRIPT_PATH.parent
template.refresh_template_state()


class AutoLongformLandscape(TemplateLandscape):
    pass


class AutoLongformPortrait(TemplatePortrait):
    pass


def main() -> None:
    if "--build" in sys.argv:
        template.build_outputs()
    elif "--captions-only" in sys.argv:
        template.rebuild_captions_only()
    else:
        print("Usage:")
        print("  .venv/bin/python script/video_template_test.py --build")
        print("  .venv/bin/python script/video_template_test.py --captions-only")


if __name__ == "__main__":
    main()
