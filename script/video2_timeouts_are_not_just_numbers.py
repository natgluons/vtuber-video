from __future__ import annotations

import math
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

from manim import *


TITLE = "Timeouts Are Not Just Numbers"
VIDEO_SLUG = "video2_timeouts_are_not_just_numbers"
RAW_SCRIPT_TEXT = """
=== TTS_LONGFORM_S02 ===
File name: S02.wav

Let’s start with timeouts.

In a distributed system, one service is constantly waiting on another service. That wait is not free.

While a client waits, it may hold memory. It may hold a thread. It may hold a connection. It may hold an ephemeral port. It may hold some other limited resource that your system quietly depends on.

So a timeout is a boundary.

It says, I am willing to wait this long, and after that I stop pretending this request is still healthy.

But choosing the timeout value is the hard part.

If the timeout is too high, and failure takes forever, the client sits around holding resources. The system can look alive while it is slowly filling up with stuck work.

If the timeout is too low, and normal slow requests look broken, the client gives up too early. Then it retries. Now the backend receives more traffic, latency gets worse, and a small latency increase can turn into a much bigger outage.

Amazon’s rule of thumb inside a region starts with the latency metrics of the downstream service.

Pick an acceptable rate of false timeouts. For example, maybe you are willing to falsely time out one request in a thousand. Then look at the matching percentile of downstream latency. In that example, you might start around p ninety-nine point nine.

That is not a magic number. It is a way of thinking.

You are not guessing a timeout because it feels reasonable. You are choosing how often you are willing to give up on a request that might have succeeded.

There are also traps.

If your clients are on the public internet, network latency can be much larger and more variable. If the service has a very tight latency distribution, where p fifty and p ninety-nine point nine are close together, a tiny shift can cause lots of false timeouts, so you may need padding.

The important idea is this. A timeout is not just a number in a config file.

It is a decision about where patience ends and failure handling begins.

=== END_TTS_LONGFORM_S02 ===
"""

SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
TEMP_AUDIO_DIR = AUDIO_DIR / "segments"
MEDIA_DIR = OUTPUT_DIR / "manim_media"

VOICE_RATE_WPM = "210"
SILENCE_SECONDS = 0.14
SAMPLE_VOICE_REFERENCE = ROOT / "sample_voice.mpeg"
VOICE_PROMPT_WAV = AUDIO_DIR / "voice_prompt.wav"
LOCAL_CHATTERBOX_TURBO = ROOT / "models" / "chatterbox-turbo"

LANDSCAPE_RESOLUTION = "854,480"
PORTRAIT_RESOLUTION = "480,854"

LANDSCAPE_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape_raw.mp4"
PORTRAIT_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait_raw.mp4"
LANDSCAPE_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape.mp4"
PORTRAIT_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait.mp4"
NARRATION_WAV = AUDIO_DIR / "narration.wav"
CAPTIONS_SRT = AUDIO_DIR / "narration.srt"
WHISPER_MODEL = "base"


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


def clean_script_text(raw_text: str) -> str:
    cleaned_lines: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("===") and stripped.endswith("==="):
            continue
        if stripped.lower().startswith("file name:"):
            continue
        cleaned_lines.append(line.rstrip())
    return "\n".join(cleaned_lines).strip()


def extract_paragraphs(raw_text: str) -> list[str]:
    text = clean_script_text(raw_text)
    blocks = re.split(r"\n\s*\n", text)
    paragraphs = [re.sub(r"\s+", " ", block).strip() for block in blocks]
    return [paragraph for paragraph in paragraphs if paragraph]


def split_sentences(paragraph: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", paragraph.strip())
    return [part.strip() for part in parts if part.strip()]


def narration_lines_from_paragraphs(paragraphs: list[str]) -> list[str]:
    chunks: list[str] = []
    for paragraph in paragraphs:
        sentences = split_sentences(paragraph)
        current: list[str] = []
        current_words = 0
        current_chars = 0
        for sentence in sentences:
            sentence_words = len(sentence.split())
            sentence_chars = len(sentence)
            would_be_words = current_words + sentence_words
            would_be_chars = current_chars + sentence_chars + (1 if current else 0)
            if current and (would_be_words > 24 or would_be_chars > 130):
                chunks.append(" ".join(current))
                current = [sentence]
                current_words = sentence_words
                current_chars = sentence_chars
            else:
                current.append(sentence)
                current_words = would_be_words
                current_chars = would_be_chars
        if current:
            chunks.append(" ".join(current))
    return chunks or ["Paste your script into RAW_SCRIPT_TEXT first."]


def display_chunks_from_paragraphs(paragraphs: list[str], max_chunks: int = 6) -> list[str]:
    if not paragraphs:
        return ["Paste your script into RAW_SCRIPT_TEXT first."]
    if len(paragraphs) <= max_chunks:
        return paragraphs

    target_size = math.ceil(len(paragraphs) / max_chunks)
    chunks: list[str] = []
    current: list[str] = []
    for paragraph in paragraphs:
        current.append(paragraph)
        if len(current) >= target_size:
            chunks.append(" ".join(current))
            current = []
    if current:
        chunks.append(" ".join(current))
    return chunks


def estimate_audio_seconds(lines: list[str]) -> float:
    words = sum(len(line.split()) for line in lines)
    speech_seconds = words / 2.65
    pause_seconds = max(0, len(lines) - 1) * SILENCE_SECONDS
    return speech_seconds + pause_seconds + 1.5


PARAGRAPHS = extract_paragraphs(RAW_SCRIPT_TEXT)
NARRATION_LINES = narration_lines_from_paragraphs(PARAGRAPHS)
DISPLAY_CHUNKS = display_chunks_from_paragraphs(PARAGRAPHS)
ESTIMATED_AUDIO_SECONDS = estimate_audio_seconds(NARRATION_LINES)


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
        "back-end": "backend",
        "back-off": "backoff",
        "time out": "timeout",
        "time outs": "timeouts",
        "false timeouts": "false timeouts",
        "ephemeral port": "ephemeral port",
        "p fifty": "p50",
        "p ninety nine point nine": "p99.9",
        "DDOS": "DDoS",
        "deduce": "DDoS",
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
    from chatterbox.tts_turbo import ChatterboxTurboTTS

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
            str(SCRIPT_PATH),
            scene_name,
        ]
    )


class TimeoutAnimatedBase(Scene):
    PORTRAIT = False

    def title_size(self) -> int:
        return 30 if self.PORTRAIT else 40

    def summary_dimensions(self) -> tuple[int, int, int, float, float]:
        if self.PORTRAIT:
            return (28, 22, 18, 4.4, 4.7)
        return (42, 32, 24, 11.0, 4.0)

    def make_background(self) -> VGroup:
        bg = VGroup()
        orb_specs = [
            (BLUE_E, LEFT * 5 + UP * 2.8, 1.9),
            (TEAL_E, RIGHT * 4.8 + DOWN * 2.4, 1.7),
            (PURPLE_E, LEFT * 1.4 + DOWN * 2.9, 1.2),
        ]
        for color, pos, scale in orb_specs:
            orb = Circle(radius=scale, color=color, stroke_width=0, fill_color=color, fill_opacity=0.12)
            orb.move_to(pos)
            bg.add(orb)
        return bg

    def client_pos(self):
        return LEFT * (1.7 if self.PORTRAIT else 4.8) + UP * (1.3 if self.PORTRAIT else 1.5)

    def service_pos(self):
        return RIGHT * (1.7 if self.PORTRAIT else 4.2) + UP * (1.3 if self.PORTRAIT else 1.5)

    def construct(self):
        total_hold = max(ESTIMATED_AUDIO_SECONDS - 9.0, 70.0)
        section_weights = [0.17, 0.18, 0.18, 0.18, 0.15, 0.14]
        section_holds = [max(4.0, total_hold * weight) for weight in section_weights]

        background = self.make_background()
        self.add(background)

        title = Text(TITLE, font_size=self.title_size(), weight=BOLD)
        title.to_edge(UP, buff=0.35)
        subtitle = Text("Timeout selection in distributed systems", font_size=18 if self.PORTRAIT else 22, color=GRAY_B)
        subtitle.next_to(title, DOWN, buff=0.14)

        self.play(FadeIn(title, shift=DOWN * 0.15), FadeIn(subtitle, shift=DOWN * 0.1), run_time=0.8)
        # Scene 1: waiting client and slow downstream
        client_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.4 if self.PORTRAIT else 2.9,
            height=1.8 if self.PORTRAIT else 2.2,
            color=BLUE_C,
            fill_color=BLUE_E,
            fill_opacity=0.85,
            stroke_width=4,
        ).move_to(self.client_pos())
        client_text = VGroup(
            Text("Client", font_size=24 if self.PORTRAIT else 30, weight=BOLD),
            Text("waiting", font_size=20 if self.PORTRAIT else 24, color=BLUE_A),
        ).arrange(DOWN, buff=0.16).move_to(client_box.get_center())
        client = VGroup(client_box, client_text)

        service_box = RoundedRectangle(
            corner_radius=0.18,
            width=2.4 if self.PORTRAIT else 2.9,
            height=1.8 if self.PORTRAIT else 2.2,
            color=GREEN_C,
            fill_color=GREEN_E,
            fill_opacity=0.85,
            stroke_width=4,
        ).move_to(self.service_pos())
        service_text = VGroup(
            Text("Service", font_size=24 if self.PORTRAIT else 30, weight=BOLD),
            Text("responding slowly", font_size=15 if self.PORTRAIT else 22, color=GREEN_A),
        ).arrange(DOWN, buff=0.16).move_to(service_box.get_center())
        service = VGroup(service_box, service_text)

        request_arrow = Arrow(
            client_box.get_right(),
            service_box.get_left(),
            buff=0.18,
            stroke_width=4,
            color=BLUE_B,
            max_tip_length_to_length_ratio=0.12,
        )
        request_label = Text("request in flight", font_size=18 if self.PORTRAIT else 24, color=BLUE_D)
        request_label.next_to(request_arrow, UP, buff=0.18)

        wait_track = RoundedRectangle(
            corner_radius=0.1,
            width=3.2 if self.PORTRAIT else 4.8,
            height=0.28,
            color=GRAY_B,
            fill_color=GRAY_E,
            fill_opacity=0.4,
            stroke_width=2,
        ).move_to(DOWN * (0.1 if self.PORTRAIT else 0.15))
        wait_fill = RoundedRectangle(
            corner_radius=0.1,
            width=0.08,
            height=0.24,
            color=YELLOW_B,
            fill_color=YELLOW_D,
            fill_opacity=0.95,
            stroke_width=0,
        ).align_to(wait_track, LEFT).move_to(wait_track.get_left() + RIGHT * 0.04)
        wait_label = Text("wait time", font_size=18 if self.PORTRAIT else 24, color=YELLOW_A)
        wait_label.next_to(wait_track, UP, buff=0.16)

        self.play(FadeIn(client), FadeIn(service), run_time=1.0)
        self.play(Create(request_arrow), FadeIn(request_label), FadeIn(wait_track), FadeIn(wait_fill), FadeIn(wait_label), run_time=1.0)
        self.play(
            wait_fill.animate.stretch_to_fit_width(wait_track.width * 0.7).align_to(wait_track, LEFT),
            service_box.animate.set_fill(GREEN_D, opacity=0.9),
            run_time=2.2,
        )
        self.wait(section_holds[0])

        # Scene 2: resource drain and timeout boundary
        resource_title = Text("Wait is not free", font_size=24 if self.PORTRAIT else 30, color=RED_A, weight=BOLD)
        resource_title.move_to(DOWN * (1.35 if self.PORTRAIT else 1.55))
        resource_specs = [
            ("memory", RED_B),
            ("thread", ORANGE),
            ("connection", YELLOW_B),
            ("ephemeral port", TEAL_B),
        ]
        resource_cards = VGroup()
        for label, color in resource_specs:
            card = RoundedRectangle(
                corner_radius=0.12,
                width=1.9 if self.PORTRAIT else 2.45,
                height=0.7 if self.PORTRAIT else 0.95,
                color=color,
                fill_color="#111827",
                fill_opacity=0.95,
                stroke_width=2.5,
            )
            bar = Rectangle(
                width=1.05 if self.PORTRAIT else 1.35,
                height=0.14,
                color=color,
                fill_color=color,
                fill_opacity=1,
                stroke_width=0,
            )
            bar.align_to(card, LEFT).shift(RIGHT * (0.42 if self.PORTRAIT else 0.5) + DOWN * 0.16)
            text = Text(label, font_size=16 if self.PORTRAIT else 20, color=GRAY_A).move_to(card.get_center() + UP * 0.14)
            resource_cards.add(VGroup(card, text, bar))
        resource_cards.arrange(DOWN if self.PORTRAIT else RIGHT, buff=0.18 if self.PORTRAIT else 0.24)
        resource_cards.move_to(DOWN * (2.45 if self.PORTRAIT else 2.2))

        boundary_line = DashedLine(
            wait_track.get_top() + DOWN * 0.45 + RIGHT * (1.0 if self.PORTRAIT else 1.55),
            wait_track.get_bottom() + UP * 0.45 + RIGHT * (1.0 if self.PORTRAIT else 1.55),
            color=RED_A,
            stroke_width=4,
        )
        boundary_label = Text("timeout boundary", font_size=20 if self.PORTRAIT else 26, color=RED_A, weight=BOLD)
        boundary_label.next_to(boundary_line, UP, buff=0.14)
        timeout_badge = Circle(radius=0.2, color=RED_A, fill_color=RED_E, fill_opacity=1).move_to(boundary_line.get_center() + UP * 0.62)
        timeout_x = Text("x", font_size=20 if self.PORTRAIT else 24, color=WHITE, weight=BOLD).move_to(timeout_badge)

        self.play(FadeIn(resource_title, shift=UP * 0.1), LaggedStart(*[FadeIn(card, shift=UP * 0.08) for card in resource_cards], lag_ratio=0.08), run_time=1.0)
        depletion = []
        for group in resource_cards:
            bar = group[2]
            depletion.append(bar.animate.stretch_to_fit_width(bar.width * 0.35).align_to(group[0], LEFT).shift(RIGHT * (0.42 if self.PORTRAIT else 0.5) + DOWN * 0.16))
        self.play(
            wait_fill.animate.stretch_to_fit_width(wait_track.width * 0.95).align_to(wait_track, LEFT),
            service_box.animate.set_color(RED_C).set_fill(RED_E, opacity=0.9),
            Create(boundary_line),
            FadeIn(boundary_label),
            FadeIn(timeout_badge),
            FadeIn(timeout_x),
            AnimationGroup(*depletion, lag_ratio=0.08),
            run_time=2.2,
        )
        self.wait(section_holds[1])

        opening_group = VGroup(
            client,
            service,
            request_arrow,
            request_label,
            wait_track,
            wait_fill,
            wait_label,
            resource_title,
            resource_cards,
            boundary_line,
            boundary_label,
            timeout_badge,
            timeout_x,
        )
        self.play(FadeOut(opening_group, shift=UP * 0.08), run_time=0.8)

        # Scene 3: too high vs too low
        compare_title = Text("Choosing the timeout value is the hard part", font_size=24 if self.PORTRAIT else 30, weight=BOLD)
        compare_title.to_edge(UP, buff=1.05 if self.PORTRAIT else 0.95)
        left_panel = RoundedRectangle(corner_radius=0.18, width=3.8 if self.PORTRAIT else 5.2, height=3.3, color=ORANGE, fill_color="#1f2937", fill_opacity=0.96)
        right_panel = RoundedRectangle(corner_radius=0.18, width=3.8 if self.PORTRAIT else 5.2, height=3.3, color=RED_B, fill_color="#1f2937", fill_opacity=0.96)
        if self.PORTRAIT:
            VGroup(left_panel, right_panel).arrange(DOWN, buff=0.35).move_to(DOWN * 0.45)
        else:
            VGroup(left_panel, right_panel).arrange(RIGHT, buff=0.5).move_to(DOWN * 0.55)
        left_title = Text("too high", font_size=22 if self.PORTRAIT else 28, color=ORANGE, weight=BOLD).next_to(left_panel, UP, buff=0.14)
        right_title = Text("too low", font_size=22 if self.PORTRAIT else 28, color=RED_B, weight=BOLD).next_to(right_panel, UP, buff=0.14)

        stuck_bars = VGroup()
        for i in range(5):
            bar = RoundedRectangle(corner_radius=0.08, width=2.6 if self.PORTRAIT else 3.5, height=0.26, color=ORANGE, fill_color=ORANGE, fill_opacity=0.85, stroke_width=0)
            bar.move_to(left_panel.get_center() + DOWN * (0.9 - i * 0.38))
            stuck_bars.add(bar)
        left_note = Text("stuck work piles up", font_size=18 if self.PORTRAIT else 22, color=GRAY_A).move_to(left_panel.get_center() + DOWN * 1.22)

        low_client = Dot(color=YELLOW_B, radius=0.08 if self.PORTRAIT else 0.1).move_to(right_panel.get_center() + LEFT * 1.25 + UP * 0.5)
        low_backend = RoundedRectangle(corner_radius=0.08, width=1.3, height=0.7, color=GREEN_C, fill_color=GREEN_E, fill_opacity=0.9).move_to(right_panel.get_center() + RIGHT * 1.05 + UP * 0.52)
        low_timeout = Cross(low_backend, stroke_color=RED_A, stroke_width=5).scale(0.6)
        retry_arrows = VGroup(
            CurvedArrow(low_client.get_center() + DOWN * 0.05, low_backend.get_left() + DOWN * 0.18, angle=-0.25, color=RED_B, stroke_width=4),
            CurvedArrow(low_client.get_center() + DOWN * 0.22, low_backend.get_left() + DOWN * 0.42, angle=-0.4, color=RED_B, stroke_width=4),
            CurvedArrow(low_client.get_center() + UP * 0.1, low_backend.get_left() + UP * 0.22, angle=0.2, color=RED_B, stroke_width=4),
        )
        right_note = Text("false timeouts trigger retries", font_size=17 if self.PORTRAIT else 22, color=GRAY_A).move_to(right_panel.get_center() + DOWN * 1.22)

        self.play(FadeIn(compare_title), FadeIn(left_panel), FadeIn(right_panel), FadeIn(left_title), FadeIn(right_title), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(bar, shift=UP * 0.06) for bar in stuck_bars], lag_ratio=0.12), FadeIn(left_note), run_time=0.9)
        self.play(FadeIn(low_client), FadeIn(low_backend), Create(retry_arrows[0]), run_time=0.45)
        self.play(FadeIn(low_timeout), Create(retry_arrows[1]), Create(retry_arrows[2]), FadeIn(right_note), run_time=0.7)
        self.wait(section_holds[2])

        compare_group = VGroup(compare_title, left_panel, right_panel, left_title, right_title, stuck_bars, left_note, low_client, low_backend, low_timeout, retry_arrows, right_note)
        self.play(FadeOut(compare_group, shift=UP * 0.08), run_time=0.8)

        # Scene 4: percentile-based timeout selection
        metric_title = Text("Choose a false-timeout rate first", font_size=24 if self.PORTRAIT else 30, weight=BOLD)
        metric_title.to_edge(UP, buff=1.05 if self.PORTRAIT else 0.95)
        axes = Axes(
            x_range=[0, 10, 2],
            y_range=[0, 10, 2],
            x_length=3.8 if self.PORTRAIT else 7.0,
            y_length=2.6 if self.PORTRAIT else 3.6,
            axis_config={"include_ticks": False, "include_numbers": False, "color": GRAY_B},
        ).move_to(DOWN * (0.45 if self.PORTRAIT else 0.3))
        curve = axes.plot(lambda x: 0.15 * x**2 - 0.2 * x + 1.6, x_range=[0.5, 8.8], color=BLUE_B)
        p50_dot = Dot(axes.c2p(4.2, 3.4), color=TEAL_B)
        p999_dot = Dot(axes.c2p(8.5, 8.9), color=YELLOW_B)
        p50_label = Text("p50", font_size=18 if self.PORTRAIT else 22, color=TEAL_B).next_to(p50_dot, DOWN, buff=0.1)
        p999_label = Text("p99.9", font_size=18 if self.PORTRAIT else 22, color=YELLOW_B).next_to(p999_dot, RIGHT, buff=0.1)
        false_rate = Text("example: 1 false timeout in 1,000", font_size=18 if self.PORTRAIT else 24, color=GRAY_A).next_to(axes, UP, buff=0.28)
        choose_note = Text("start from downstream latency percentiles", font_size=18 if self.PORTRAIT else 24, color=GREEN_A).next_to(axes, DOWN, buff=0.25)

        self.play(FadeIn(metric_title), Create(axes), Create(curve), run_time=1.1)
        self.play(FadeIn(false_rate), FadeIn(p50_dot), FadeIn(p50_label), run_time=0.5)
        self.play(FadeIn(p999_dot), FadeIn(p999_label), FadeIn(choose_note), run_time=0.6)
        self.wait(section_holds[3])

        metric_group = VGroup(metric_title, axes, curve, p50_dot, p999_dot, p50_label, p999_label, false_rate, choose_note)
        self.play(FadeOut(metric_group, shift=UP * 0.08), run_time=0.8)

        # Scene 5: traps
        trap_title = Text("There are traps", font_size=24 if self.PORTRAIT else 30, weight=BOLD)
        trap_title.to_edge(UP, buff=1.05 if self.PORTRAIT else 0.95)
        trap_left = RoundedRectangle(corner_radius=0.18, width=3.9 if self.PORTRAIT else 5.2, height=3.1, color=BLUE_D, fill_color="#111827", fill_opacity=0.96)
        trap_right = RoundedRectangle(corner_radius=0.18, width=3.9 if self.PORTRAIT else 5.2, height=3.1, color=PURPLE_B, fill_color="#111827", fill_opacity=0.96)
        if self.PORTRAIT:
            VGroup(trap_left, trap_right).arrange(DOWN, buff=0.35).move_to(DOWN * 0.45)
        else:
            VGroup(trap_left, trap_right).arrange(RIGHT, buff=0.5).move_to(DOWN * 0.45)

        internet_label = Text("public internet", font_size=20 if self.PORTRAIT else 26, color=BLUE_B, weight=BOLD).next_to(trap_left, UP, buff=0.12)
        internet_line = VMobject(color=BLUE_B, stroke_width=5)
        internet_points = [
            trap_left.get_left() + RIGHT * 0.6 + UP * 0.1,
            trap_left.get_left() + RIGHT * 1.2 + UP * 0.6,
            trap_left.get_left() + RIGHT * 1.9 + DOWN * 0.1,
            trap_left.get_left() + RIGHT * 2.7 + UP * 0.55,
            trap_left.get_left() + RIGHT * 3.4 + DOWN * 0.2,
        ]
        internet_line.set_points_as_corners(internet_points)
        internet_note = Text("latency is larger and more variable", font_size=16 if self.PORTRAIT else 22, color=GRAY_A).move_to(trap_left.get_center() + DOWN * 1.0)

        tight_label = Text("tight latency distribution", font_size=19 if self.PORTRAIT else 26, color=PURPLE_B, weight=BOLD).next_to(trap_right, UP, buff=0.12)
        band = RoundedRectangle(corner_radius=0.08, width=2.6 if self.PORTRAIT else 3.3, height=0.45, color=PURPLE_B, fill_color=PURPLE_E, fill_opacity=0.75, stroke_width=2).move_to(trap_right.get_center() + UP * 0.25)
        shift_band = RoundedRectangle(corner_radius=0.08, width=2.6 if self.PORTRAIT else 3.3, height=0.45, color=RED_B, fill_color=RED_E, fill_opacity=0.5, stroke_width=2).move_to(band.get_center() + RIGHT * 0.42)
        tight_note = Text("tiny shifts can create lots of false timeouts", font_size=15 if self.PORTRAIT else 22, color=GRAY_A).move_to(trap_right.get_center() + DOWN * 0.95)

        self.play(FadeIn(trap_title), FadeIn(trap_left), FadeIn(trap_right), FadeIn(internet_label), FadeIn(tight_label), run_time=0.8)
        self.play(Create(internet_line), FadeIn(internet_note), run_time=0.7)
        self.play(FadeIn(band), FadeIn(shift_band), FadeIn(tight_note), run_time=0.7)
        self.wait(section_holds[4])

        trap_group = VGroup(trap_title, trap_left, trap_right, internet_label, internet_line, internet_note, tight_label, band, shift_band, tight_note)
        self.play(FadeOut(trap_group, shift=UP * 0.08), run_time=0.8)

        # Scene 6: summary
        headline_size, sub_size, foot_size, card_width, card_height = self.summary_dimensions()
        summary = VGroup(
            Text("Timeout = where patience ends", font_size=headline_size, weight=BOLD),
            Text("Choose it from latency and false-timeout tolerance", font_size=sub_size, color=GREEN_A, weight=BOLD),
            Text("Then let failure handling begin on purpose.", font_size=foot_size, color=GRAY_A),
        ).arrange(DOWN, buff=0.26)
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

        self.play(FadeIn(summary_group, scale=0.96), run_time=0.8)
        self.wait(section_holds[5] + 2.0)
        self.play(FadeOut(summary_group), FadeOut(title), FadeOut(subtitle), run_time=0.8)


class TimeoutAnimatedLandscape(TimeoutAnimatedBase):
    PORTRAIT = False


class TimeoutAnimatedPortrait(TimeoutAnimatedBase):
    PORTRAIT = True


def build_outputs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)

    build_narration()

    render_scene("TimeoutAnimatedLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW)
    landscape_rendered = MEDIA_DIR / "videos" / SCRIPT_PATH.stem / "480p15" / LANDSCAPE_RAW.name
    fit_audio_to_video(landscape_rendered)
    write_srt(transcribe_audio_to_captions(NARRATION_WAV), CAPTIONS_SRT)
    burn_captions(landscape_rendered, LANDSCAPE_FINAL, CAPTIONS_SRT, font_size=17)

    render_scene("TimeoutAnimatedPortrait", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = MEDIA_DIR / "videos" / SCRIPT_PATH.stem / "854p15" / PORTRAIT_RAW.name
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

    render_scene("TimeoutAnimatedLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW)
    landscape_rendered = MEDIA_DIR / "videos" / SCRIPT_PATH.stem / "480p15" / LANDSCAPE_RAW.name
    burn_captions(landscape_rendered, LANDSCAPE_FINAL, CAPTIONS_SRT, font_size=17)

    render_scene("TimeoutAnimatedPortrait", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = MEDIA_DIR / "videos" / SCRIPT_PATH.stem / "854p15" / PORTRAIT_RAW.name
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
        print("  .venv/bin/python script/video_template_longform.py --build")
        print("  .venv/bin/python script/video_template_longform.py --captions-only")
