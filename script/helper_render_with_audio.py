from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path


SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
SCENE_FILE = SCRIPT_DIR / "video1_retries_ddos_video.py"
SCENE_NAME = "RetryStormVideo"
TITLE = "Why retries can accidentally DDoS your own system"
MEDIA_DIR = ROOT / "output" / "manim_media"
VIDEO_PATH = MEDIA_DIR / "videos" / "retries_ddos_video" / "720p30" / f"{TITLE}.mp4"
FINAL_VIDEO_PATH = ROOT / "output" / f"{TITLE}.mp4"
AUDIO_DIR = ROOT / "audio"
NARRATION_TEXT = AUDIO_DIR / "narration.txt"
NARRATION_AIFF = AUDIO_DIR / "narration.aiff"
NARRATION_WAV = AUDIO_DIR / "narration.wav"
NARRATION_FIT_WAV = AUDIO_DIR / "narration_fit.wav"
VOICE_RATE_WPM = "210"


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required tool: {name}")


def media_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=nw=1:nk=1",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return float(result.stdout.strip())


def generate_narration() -> None:
    require_tool("say")
    require_tool("ffmpeg")
    if not NARRATION_TEXT.exists():
        raise SystemExit(f"Missing narration text: {NARRATION_TEXT}")
    run(["say", "-f", str(NARRATION_TEXT), "-r", VOICE_RATE_WPM, "-o", str(NARRATION_AIFF)])
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(NARRATION_AIFF),
            "-ar",
            "48000",
            "-ac",
            "2",
            str(NARRATION_WAV),
        ]
    )


def fit_narration_to_video() -> None:
    require_tool("ffprobe")
    require_tool("ffmpeg")
    video_source = FINAL_VIDEO_PATH if FINAL_VIDEO_PATH.exists() else VIDEO_PATH
    if not video_source.exists() or not NARRATION_WAV.exists():
        return

    audio_seconds = media_duration(NARRATION_WAV)
    video_seconds = media_duration(video_source)
    speed_ratio = audio_seconds / video_seconds

    if speed_ratio <= 1.02:
        shutil.copy2(NARRATION_WAV, NARRATION_FIT_WAV)
        return

    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(NARRATION_WAV),
            "-filter:a",
            f"atempo={speed_ratio:.6f}",
            str(NARRATION_FIT_WAV),
        ]
    )
    shutil.copy2(NARRATION_FIT_WAV, NARRATION_WAV)


def render_video() -> None:
    manim_bin = ROOT / ".venv" / "bin" / "manim"
    if not manim_bin.exists():
        raise SystemExit(f"Missing Manim binary: {manim_bin}")
    (ROOT / "output").mkdir(exist_ok=True)
    run(
        [
            str(manim_bin),
            "-qm",
            "--media_dir",
            str(MEDIA_DIR),
            "-o",
            f"{TITLE}.mp4",
            str(SCENE_FILE),
            SCENE_NAME,
        ]
    )
    shutil.copy2(VIDEO_PATH, FINAL_VIDEO_PATH)


def main() -> None:
    generate_only = "--generate-only" in sys.argv
    render_only = "--render-only" in sys.argv

    if not render_only:
        generate_narration()
        fit_narration_to_video()
    if not generate_only:
        render_video()

    print(f"Final video: {FINAL_VIDEO_PATH}")
    print(f"Narration: {NARRATION_WAV}")


if __name__ == "__main__":
    main()
