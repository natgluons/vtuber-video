from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from manim import *


TITLE = "Why retries can accidentally DDoS your own system"
SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
TEMP_AUDIO_DIR = AUDIO_DIR / "segments"
MEDIA_DIR = OUTPUT_DIR / "manim_media"

VOICE_NAME = "Daniel"
VOICE_RATE_WPM = "210"
SILENCE_SECONDS = 0.14
SAMPLE_VOICE_REFERENCE = ROOT / "sample_voice.mpeg"
VOICE_PROMPT_WAV = AUDIO_DIR / "voice_prompt.wav"
LOCAL_CHATTERBOX_TURBO = ROOT / "models" / "chatterbox-turbo"

LANDSCAPE_RESOLUTION = "854,480"
PORTRAIT_RESOLUTION = "480,854"

VIDEO_SLUG = "video1_retries_ddos_video"
LANDSCAPE_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape_raw.mp4"
PORTRAIT_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait_raw.mp4"
LANDSCAPE_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape.mp4"
PORTRAIT_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait.mp4"
NARRATION_WAV = AUDIO_DIR / "narration.wav"
CAPTIONS_SRT = AUDIO_DIR / "narration.srt"
WHISPER_MODEL = "base"

NARRATION_LINES = [
    "I just read this AWS Builders Library post, and the most surprising part was about retries.",
    "Because retries sound harmless, right?",
    "Request failed, just try again.",
    "But at scale, that can accidentally DDoS your own backend.",
    "Imagine one thousand clients all calling the same service.",
    "The service slows down for a moment, and suddenly requests start timing out.",
    "Now every client retries.",
    "And because they all timed out at almost the same moment, they also retry at almost the same moment.",
    "So the backend gets hit by the original traffic plus the retry traffic.",
    "If those retries fail too, the next wave gets even bigger.",
    "That is the nasty part.",
    "Retries can turn a small failure into a traffic amplifier.",
    "The fix is not never retry.",
    "It is retry carefully, with reasonable timeouts, exponential backoff, and jitter.",
    "Backoff means waiting longer between attempts.",
    "Jitter means adding randomness so clients do not all retry in sync.",
    "Retries are medicine, but without the right dose, they become poison.",
    "Add backoff. Add jitter.",
    "Do not let your clients form a synchronized panic orchestra.",
]


def run(cmd: list[str]) -> None:
    print("+", " ".join(str(part) for part in cmd))
    subprocess.run(cmd, check=True)


def capture(cmd: list[str]) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def ensure_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required tool: {name}")


def media_duration(path: Path) -> float:
    return float(
        capture(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=nw=1:nk=1",
                str(path),
            ]
        )
    )


def srt_timestamp(seconds: float) -> str:
    total_ms = int(round(seconds * 1000))
    hours, rem = divmod(total_ms, 3_600_000)
    minutes, rem = divmod(rem, 60_000)
    secs, ms = divmod(rem, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{ms:03}"


def write_srt(segments: list[tuple[float, float, str]], srt_path: Path) -> None:
    lines: list[str] = []
    for index, (start, end, text) in enumerate(segments, start=1):
        lines.append(str(index))
        lines.append(f"{srt_timestamp(start)} --> {srt_timestamp(end)}")
        lines.append(text)
        lines.append("")
    srt_path.write_text("\n".join(lines))


def normalize_caption_text(text: str) -> str:
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    replacements = {
        "AW St.": "AWS",
        "Builder's library": "Builders Library",
        "deduce your own": "DDoS your own",
        "back-end": "backend",
        "the next way": "the next wave",
        "that is the nasty part.": "That is the nasty part.",
        "Retrieves can": "Retries can",
        "back-off": "backoff",
        "retry and sink": "retry in sync",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text


def chunk_word_timestamps(words: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    chunks: list[tuple[float, float, str]] = []
    current: list[tuple[float, float, str]] = []

    def flush() -> None:
        nonlocal current
        if not current:
            return
        start = current[0][0]
        end = current[-1][1]
        text = normalize_caption_text("".join(word for _, _, word in current))
        if text:
            chunks.append((start, end, text))
        current = []

    for word in words:
        current.append(word)
        start = current[0][0]
        end = current[-1][1]
        text = normalize_caption_text("".join(token for _, _, token in current))
        word_count = len(current)
        duration = end - start
        punct_break = current[-1][2].strip().endswith((".", "!", "?", ","))
        if punct_break or word_count >= 6 or duration >= 1.8 or len(text) >= 38:
            flush()

    flush()
    return chunks


def transcribe_audio_to_captions(audio_path: Path) -> list[tuple[float, float, str]]:
    import whisper

    model = whisper.load_model(WHISPER_MODEL)
    result = model.transcribe(
        str(audio_path),
        language="en",
        fp16=False,
        word_timestamps=True,
        condition_on_previous_text=False,
    )

    words: list[tuple[float, float, str]] = []
    for segment in result.get("segments", []):
        for word in segment.get("words", []):
            words.append((float(word["start"]), float(word["end"]), str(word["word"])))

    if words:
        return chunk_word_timestamps(words)

    fallback_segments: list[tuple[float, float, str]] = []
    for segment in result.get("segments", []):
        text = normalize_caption_text(str(segment["text"]))
        if text:
            fallback_segments.append((float(segment["start"]), float(segment["end"]), text))
    return fallback_segments


def prepare_reference_audio() -> None:
    ensure_tool("ffmpeg")
    if not SAMPLE_VOICE_REFERENCE.exists():
        raise SystemExit(f"Missing reference audio: {SAMPLE_VOICE_REFERENCE}")
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(SAMPLE_VOICE_REFERENCE),
            "-ar",
            "24000",
            "-ac",
            "1",
            str(VOICE_PROMPT_WAV),
        ]
    )


def build_narration() -> None:
    ensure_tool("ffmpeg")
    ensure_tool("ffprobe")
    prepare_reference_audio()

    import torchaudio as ta
    import torch
    from chatterbox.tts_turbo import ChatterboxTurboTTS

    # Chatterbox Turbo currently hits a float64-on-MPS issue on this Mac path,
    # so force CPU for stable voice-cloned narration generation.
    device = "cpu"
    if LOCAL_CHATTERBOX_TURBO.exists():
        model = ChatterboxTurboTTS.from_local(LOCAL_CHATTERBOX_TURBO, device=device)
    else:
        model = ChatterboxTurboTTS.from_pretrained(device=device)

    AUDIO_DIR.mkdir(exist_ok=True)
    if TEMP_AUDIO_DIR.exists():
        shutil.rmtree(TEMP_AUDIO_DIR)
    TEMP_AUDIO_DIR.mkdir()

    silence_wav = TEMP_AUDIO_DIR / "silence.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "anullsrc=r=24000:cl=mono",
            "-t",
            f"{SILENCE_SECONDS:.2f}",
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(silence_wav),
        ]
    )

    concat_lines: list[str] = []

    for index, line in enumerate(NARRATION_LINES):
        wav_path = TEMP_AUDIO_DIR / f"line_{index:02}.wav"
        wav = model.generate(
            line,
            audio_prompt_path=str(VOICE_PROMPT_WAV),
        ).detach().cpu()
        ta.save(str(wav_path), wav, model.sr)

        concat_lines.append(f"file '{wav_path.resolve()}'")
        if index < len(NARRATION_LINES) - 1:
            concat_lines.append(f"file '{silence_wav.resolve()}'")

    concat_file = TEMP_AUDIO_DIR / "concat.txt"
    concat_file.write_text("\n".join(concat_lines))
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(NARRATION_WAV),
        ]
    )


def fit_audio_to_video(video_path: Path) -> None:
    audio_seconds = media_duration(NARRATION_WAV)
    video_seconds = media_duration(video_path)
    speed_ratio = audio_seconds / video_seconds
    if speed_ratio <= 1.01:
        return

    fitted = AUDIO_DIR / "narration_fit.wav"
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(NARRATION_WAV),
            "-filter:a",
            f"atempo={speed_ratio:.6f}",
            str(fitted),
        ]
    )
    shutil.move(fitted, NARRATION_WAV)


def burn_captions(video_input: Path, output_path: Path, subtitle_path: Path, font_size: int) -> None:
    subtitle_filter = (
        f"subtitles={subtitle_path.as_posix()}:"
        f"force_style='FontName=Arial,FontSize={font_size},PrimaryColour=&H00FFFFFF,"
        f"OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=28'"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_input),
            "-i",
            str(NARRATION_WAV),
            "-vf",
            subtitle_filter,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-c:a",
            "aac",
            "-shortest",
            str(output_path),
        ]
    )


def clear_media_dir() -> None:
    if MEDIA_DIR.exists():
        shutil.rmtree(MEDIA_DIR)


def render_scene(scene_name: str, resolution: str, output_path: Path) -> None:
    manim_bin = ROOT / ".venv" / "bin" / "manim"
    if not manim_bin.exists():
        raise SystemExit(f"Missing Manim binary: {manim_bin}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    clear_media_dir()
    run(
        [
            str(manim_bin),
            "-ql",
            "--disable_caching",
            "-r",
            resolution,
            "--media_dir",
            str(MEDIA_DIR),
            "-o",
            output_path.name,
            str(ROOT / "script" / "video1_retries_ddos_video.py"),
            scene_name,
        ]
    )


class RetryStormBase(Scene):
    PORTRAIT = False

    def title_size(self) -> int:
        return 30 if self.PORTRAIT else 40

    def client_layout(self) -> tuple[int, int]:
        return (5, 4) if self.PORTRAIT else (4, 5)

    def make_clients(self):
        rows, cols = self.client_layout()
        clients = VGroup()
        if self.PORTRAIT:
            x_start, x_step = -1.4, 0.9
            y_start, y_step = -1.0, 0.7
        else:
            x_start, x_step = -5.0, 0.45
            y_start, y_step = 1.7, 0.95

        for row in range(rows):
            for col in range(cols):
                dot = Dot(radius=0.08 if self.PORTRAIT else 0.08, color=BLUE_E, fill_opacity=1)
                dot.move_to(RIGHT * (x_start + col * x_step) + UP * (y_start - row * y_step))
                clients.add(dot)
        return clients

    def server_center(self):
        return UP * 2.0 if self.PORTRAIT else RIGHT * 4.3

    def make_wave(self, clients, server, color, stroke_width=3):
        arrows = VGroup()
        for client in clients:
            arrow = Arrow(
                start=client.get_center(),
                end=server.get_center(),
                buff=0.28 if self.PORTRAIT else 0.22,
                stroke_width=stroke_width,
                max_tip_length_to_length_ratio=0.12,
                color=color,
            )
            arrows.add(arrow)
        return arrows

    def make_timeout_icons(self, arrows):
        icons = VGroup()
        for arrow in arrows[::3]:
            badge = Circle(radius=0.16, color=YELLOW, fill_color=YELLOW_E, fill_opacity=1)
            badge.move_to(arrow.point_from_proportion(0.62))
            bang = Text("!", font_size=22, color=BLACK, weight=BOLD).move_to(badge)
            icons.add(VGroup(badge, bang))
        return icons

    def timeline_length(self) -> float:
        return 3.8 if self.PORTRAIT else 10

    def timeline_shift(self):
        return DOWN * 2.4 if self.PORTRAIT else DOWN * 0.4

    def healthy_server_pos(self):
        return UP * 3.2 if self.PORTRAIT else (RIGHT * 4.5 + UP * 2.05)

    def summary_size(self) -> tuple[int, int, int, float, float]:
        if self.PORTRAIT:
            return (28, 28, 20, 4.2, 4.4)
        return (42, 40, 28, 10.8, 4.2)

    def construct(self):
        title = Text(TITLE, font_size=self.title_size(), weight=BOLD)
        title.to_edge(UP, buff=0.35)

        clients = self.make_clients()
        clients_label = Text("1,000 clients", font_size=22 if self.PORTRAIT else 28, color=BLUE_D)
        clients_label.next_to(clients, DOWN, buff=0.35)

        server_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.4 if self.PORTRAIT else 2.9,
            height=1.8 if self.PORTRAIT else 2.2,
            color=GREEN_C,
            fill_color=GREEN_E,
            fill_opacity=0.85,
            stroke_width=4,
        ).move_to(self.server_center())
        server_text = VGroup(
            Text("Backend", font_size=24 if self.PORTRAIT else 30, weight=BOLD),
            Text("healthy", font_size=20 if self.PORTRAIT else 25, color=GREEN_A),
        ).arrange(DOWN, buff=0.16).move_to(server_box.get_center())
        server = VGroup(server_box, server_text)

        healthy_wave = self.make_wave(clients, server_box, color=BLUE_B, stroke_width=2.5)
        timeout_icons = self.make_timeout_icons(healthy_wave)

        self.play(FadeIn(title, shift=DOWN * 0.2), run_time=0.8)
        self.play(FadeIn(clients, lag_ratio=0.05), FadeIn(clients_label), FadeIn(server), run_time=1.4)
        self.play(LaggedStart(*[Create(arrow) for arrow in healthy_wave], lag_ratio=0.04), run_time=2.0)
        self.wait(4.6)

        slow_label = Text("slow / overloaded", font_size=22 if self.PORTRAIT else 26, color=RED_A, weight=BOLD)
        slow_label.next_to(server_box, UP, buff=0.22)
        self.play(
            server_box.animate.set_color(RED_C).set_fill(RED_E, opacity=0.9),
            FadeIn(slow_label, shift=UP * 0.1),
            run_time=0.7,
        )
        self.play(server.animate.shift(LEFT * (0.08 if self.PORTRAIT else 0.14)), run_time=0.12)
        self.play(server.animate.shift(RIGHT * (0.16 if self.PORTRAIT else 0.28)), run_time=0.18)
        self.play(
            server.animate.shift(LEFT * (0.08 if self.PORTRAIT else 0.14)),
            FadeIn(timeout_icons, lag_ratio=0.12),
            run_time=0.45,
        )
        self.wait(4.3)

        storm_text = Text("Retry storm", font_size=30 if self.PORTRAIT else 38, color=RED_A, weight=BOLD)
        storm_text.move_to(UP * 3.45 if self.PORTRAIT else (UP * 2.15 + RIGHT * 0.3))
        storm_wave = self.make_wave(clients, server_box, color=RED_B, stroke_width=5)
        storm_flash = Circle(radius=1.4 if self.PORTRAIT else 1.6, color=RED, stroke_width=8).move_to(server_box.get_center())
        storm_flash.set_opacity(0)

        self.play(
            AnimationGroup(*[client.animate.scale(1.18).set_color(YELLOW) for client in clients], lag_ratio=0.02),
            run_time=0.35,
        )
        self.play(
            LaggedStart(*[Create(arrow) for arrow in storm_wave], lag_ratio=0.0),
            FadeIn(storm_text, scale=1.05),
            storm_flash.animate.set_opacity(0.7).scale(1.15),
            run_time=1.8,
        )
        self.play(
            storm_flash.animate.set_opacity(0),
            AnimationGroup(*[client.animate.scale(1 / 1.18).set_color(BLUE_E) for client in clients], lag_ratio=0.02),
            run_time=0.35,
        )
        self.wait(4.4)

        system_group = VGroup(clients, clients_label, server, healthy_wave, timeout_icons, storm_wave, storm_text, slow_label)
        self.play(FadeOut(system_group, shift=UP * 0.15), run_time=0.8)

        timeline = NumberLine(
            x_range=[0, 10, 1],
            length=self.timeline_length(),
            include_numbers=False,
            include_ticks=False,
            color=GRAY_B,
        ).shift(self.timeline_shift())
        timeline_label = Text("Retry timeline", font_size=24 if self.PORTRAIT else 30, weight=BOLD).next_to(timeline, UP, buff=0.3)
        attempts = [1.0, 2.2, 4.5, 8.4]
        attempt_labels = VGroup()
        attempt_marks = VGroup()
        for i, x in enumerate(attempts, start=1):
            point = timeline.n2p(x)
            mark = Line(point + UP * 0.25, point + DOWN * 0.25, color=BLUE_B, stroke_width=5)
            label = Text(f"try {i}", font_size=18 if self.PORTRAIT else 22, color=BLUE_D).next_to(mark, DOWN, buff=0.15)
            attempt_marks.add(mark)
            attempt_labels.add(label)

        gap_1 = BraceBetweenPoints(timeline.n2p(attempts[0]), timeline.n2p(attempts[1]), UP, color=GRAY_C)
        gap_2 = BraceBetweenPoints(timeline.n2p(attempts[1]), timeline.n2p(attempts[2]), UP, color=GRAY_C)
        gap_3 = BraceBetweenPoints(timeline.n2p(attempts[2]), timeline.n2p(attempts[3]), UP, color=GRAY_C)
        gap_labels = VGroup(
            Text("1x", font_size=18 if self.PORTRAIT else 22).next_to(gap_1, UP, buff=0.05),
            Text("2x", font_size=18 if self.PORTRAIT else 22).next_to(gap_2, UP, buff=0.05),
            Text("4x", font_size=18 if self.PORTRAIT else 22).next_to(gap_3, UP, buff=0.05),
        )

        self.play(FadeIn(timeline_label, shift=DOWN * 0.15), Create(timeline), run_time=0.8)
        self.play(LaggedStart(*[Create(mark) for mark in attempt_marks], lag_ratio=0.35), run_time=2.8)
        self.play(FadeIn(attempt_labels, lag_ratio=0.2), run_time=0.6)
        self.play(Create(gap_1), Create(gap_2), Create(gap_3), FadeIn(gap_labels), run_time=1.0)
        self.wait(4.3)

        jitter_points = [
            [1.0, 2.3, 4.6, 8.2],
            [1.0, 2.0, 4.0, 7.3],
            [1.0, 2.6, 5.0, 8.8],
            [1.0, 1.8, 3.9, 7.8],
            [1.0, 2.4, 4.2, 8.5],
        ]
        jitter_rows = VGroup()
        row_colors = [BLUE_B, TEAL_B, GREEN_B, YELLOW_B, PURPLE_B]
        y_start = 1.1 if self.PORTRAIT else 1.4
        y_step = 0.46 if self.PORTRAIT else 0.55
        for idx, row in enumerate(jitter_points):
            y = y_start - idx * y_step
            line = Line(timeline.n2p(0) + UP * y, timeline.n2p(10) + UP * y, color=GRAY_E, stroke_opacity=0.4)
            dots = VGroup()
            for x in row:
                dots.add(Dot(timeline.n2p(x) + UP * y, radius=0.06 if self.PORTRAIT else 0.07, color=row_colors[idx]))
            jitter_rows.add(VGroup(line, dots))

        jitter_title = Text("Jitter spreads retries out", font_size=22 if self.PORTRAIT else 30, color=TEAL_A, weight=BOLD)
        jitter_title.next_to(timeline_label, DOWN, buff=0.08)
        healthy_server = RoundedRectangle(
            corner_radius=0.18,
            width=1.8 if self.PORTRAIT else 2.4,
            height=1.2 if self.PORTRAIT else 1.5,
            color=GREEN_C,
            fill_color=GREEN_E,
            fill_opacity=0.85,
            stroke_width=4,
        ).move_to(self.healthy_server_pos())
        healthy_server_text = Text("service recovers", font_size=18 if self.PORTRAIT else 24, color=GREEN_A, weight=BOLD).move_to(healthy_server)

        self.play(FadeIn(jitter_title, shift=UP * 0.1), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(row, shift=RIGHT * 0.15) for row in jitter_rows], lag_ratio=0.18), run_time=2.4)
        self.play(FadeIn(healthy_server, scale=0.95), FadeIn(healthy_server_text), run_time=0.6)
        self.wait(7.8)

        headline_size, sub_size, foot_size, card_width, card_height = self.summary_size()
        summary = VGroup(
            Text("Timeouts + Backoff + Jitter", font_size=headline_size, weight=BOLD),
            Text("= safer retries", font_size=sub_size, color=GREEN_A, weight=BOLD),
            Text("Do not let every client panic in sync.", font_size=foot_size, color=GRAY_A),
        ).arrange(DOWN, buff=0.28)
        summary_card = RoundedRectangle(
            corner_radius=0.24,
            width=card_width,
            height=card_height,
            color=GRAY_B,
            fill_color="#111827",
            fill_opacity=0.96,
        )
        summary.move_to(summary_card.get_center())
        summary_group = VGroup(summary_card, summary)

        fade_group = VGroup(
            timeline,
            timeline_label,
            attempt_marks,
            attempt_labels,
            gap_1,
            gap_2,
            gap_3,
            gap_labels,
            jitter_rows,
            jitter_title,
            healthy_server,
            healthy_server_text,
            title,
        )
        self.play(FadeOut(fade_group), run_time=0.8)
        self.play(FadeIn(summary_group, scale=0.96), run_time=0.8)
        self.wait(6.0)
        self.play(FadeOut(summary_group), run_time=0.8)


class RetryStormLandscape(RetryStormBase):
    PORTRAIT = False


class RetryStormPortrait(RetryStormBase):
    PORTRAIT = True


def build_outputs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)

    build_narration()

    render_scene("RetryStormLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW)
    landscape_rendered = MEDIA_DIR / "videos" / "retries_ddos_video" / "480p15" / LANDSCAPE_RAW.name
    fit_audio_to_video(landscape_rendered)
    write_srt(transcribe_audio_to_captions(NARRATION_WAV), CAPTIONS_SRT)
    burn_captions(landscape_rendered, LANDSCAPE_FINAL, CAPTIONS_SRT, font_size=17)

    render_scene("RetryStormPortrait", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = MEDIA_DIR / "videos" / "retries_ddos_video" / "854p15" / PORTRAIT_RAW.name
    burn_captions(portrait_rendered, PORTRAIT_FINAL, CAPTIONS_SRT, font_size=15)

    clear_media_dir()
    print(f"Landscape: {LANDSCAPE_FINAL}")
    print(f"Portrait: {PORTRAIT_FINAL}")


def rebuild_captions_only() -> None:
    if not NARRATION_WAV.exists():
        raise SystemExit(f"Missing narration audio: {NARRATION_WAV}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)

    caption_segments = transcribe_audio_to_captions(NARRATION_WAV)
    write_srt(caption_segments, CAPTIONS_SRT)

    render_scene("RetryStormLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW)
    landscape_rendered = MEDIA_DIR / "videos" / "retries_ddos_video" / "480p15" / LANDSCAPE_RAW.name
    burn_captions(landscape_rendered, LANDSCAPE_FINAL, CAPTIONS_SRT, font_size=17)

    render_scene("RetryStormPortrait", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = MEDIA_DIR / "videos" / "retries_ddos_video" / "854p15" / PORTRAIT_RAW.name
    burn_captions(portrait_rendered, PORTRAIT_FINAL, CAPTIONS_SRT, font_size=15)

    clear_media_dir()
    print(f"Landscape: {LANDSCAPE_FINAL}")
    print(f"Portrait: {PORTRAIT_FINAL}")


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--captions-only" in sys.argv:
        rebuild_captions_only()
    else:
        print("Usage:")
        print("  .venv/bin/python script/video1_retries_ddos_video.py --build")
        print("  .venv/bin/python script/video1_retries_ddos_video.py --captions-only")
