from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
import re

from manim import *


TITLE = "Human brain changes after first psilocybin use"
VIDEO_SLUG = "video3_psilocybin_brain_changes"
PAPER_AUTHOR = "Taylor Lyons et al."
PAPER_DOI = "10.1038/s41467-026-71962-3"

SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
MEDIA_DIR = OUTPUT_DIR / "manim_media"
TEMP_AUDIO_DIR = AUDIO_DIR / f"{VIDEO_SLUG}_segments"

BACKGROUND = "#F7F4EC"
INK = "#1F2937"
MUTED = "#6B7280"
BLUE = "#3B82F6"
TEAL = "#14B8A6"
GREEN = "#16A34A"
GOLD = "#D97706"
RED = "#DC2626"
PURPLE = "#7C3AED"
ROSE = "#FB7185"

PORTRAIT_RESOLUTION = "480,854"
PORTRAIT_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait_raw.mp4"
PORTRAIT_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_potrait.mp4"
NARRATION_TEXT = AUDIO_DIR / f"{VIDEO_SLUG}_narration.txt"
NARRATION_AIFF = AUDIO_DIR / f"{VIDEO_SLUG}_narration.aiff"
NARRATION_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_narration.wav"
NARRATION_FIT_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_narration_fit.wav"
CAPTIONS_SRT = AUDIO_DIR / f"{VIDEO_SLUG}_narration.srt"
VOICE_NAME = "Samantha"
VOICE_RATE_WPM = "176"
SILENCE_SECONDS = 0.14
SAMPLE_VOICE_REFERENCE = ROOT / "sample_voice.mpeg"
VOICE_PROMPT_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_voice_prompt.wav"
LOCAL_CHATTERBOX_TURBO = ROOT / "models" / "chatterbox-turbo"
CAPTION_LEAD_SECONDS = 0.18
BRAIN_SVG = ROOT / "assets" / "human_brain_vector.svg"

NARRATION_LINES = [
    "Can one dose of a psychedelic change the brain for a month? Psilocybin is the active compound in magic mushrooms, and scientists already knew it changes brain activity during the experience. The bigger question was whether anything lasts after it ends.",
    "In this study, researchers followed twenty eight healthy adults who had never used psychedelics before. They used EEG and MRI to measure the brain before and after psilocybin, then followed participants for one month.",
    "Right after psilocybin, brain activity became more unpredictable, a pattern researchers describe as higher entropy. Alpha brain waves also decreased.",
    "One month later, participants reported higher well being, more psychological insight, and better cognitive flexibility. MRI also suggested subtle changes in white matter structure.",
    "But this was a small exploratory study in healthy volunteers, and it does not show psilocybin is safe or helpful for everyone. One dose may leave traces in the brain weeks later. The hard part is understanding what those traces mean. Read more at Taylor Lyons and colleagues, Human brain changes after first psilocybin use.",
]

CAPTION_SEGMENTS = [
    (0.0, 5.0, "Can one dose change the brain?"),
    (5.0, 15.0, "What happens after the experience?"),
    (15.0, 20.0, "28 first-time participants"),
    (20.0, 25.0, "EEG and MRI scans"),
    (25.0, 30.0, "Followed for one month"),
    (30.0, 38.0, "Brain activity became less predictable"),
    (38.0, 45.0, "Alpha waves decreased"),
    (45.0, 48.0, "One month later"),
    (48.0, 52.0, "Well-being and flexibility improved"),
    (52.0, 55.0, "Subtle white matter changes"),
    (55.0, 58.0, "Small study. More research needed."),
    (58.0, 60.0, "What do those changes mean?"),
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


def shift_caption_segments(
    segments: list[tuple[float, float, str]],
    lead_seconds: float = CAPTION_LEAD_SECONDS,
) -> list[tuple[float, float, str]]:
    shifted: list[tuple[float, float, str]] = []
    previous_end = 0.0
    for start, end, text in segments:
        new_start = max(0.0, start - lead_seconds)
        new_end = max(new_start + 0.08, end - lead_seconds)
        if new_start < previous_end:
            new_start = previous_end
        if new_end <= new_start:
            new_end = new_start + 0.08
        shifted.append((new_start, new_end, text))
        previous_end = new_end
    return shifted


def normalize_caption_text(text: str) -> str:
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text.replace("well being", "well-being")


def script_words() -> list[str]:
    return re.findall(r"\S+", " ".join(NARRATION_LINES))


def align_words_to_script(words: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    aligned: list[tuple[float, float, str]] = []
    source_words = script_words()
    count = min(len(words), len(source_words))

    for index in range(count):
        start, end, _ = words[index]
        aligned.append((start, end, f" {source_words[index]}"))

    if len(source_words) > count and aligned:
        start, end, text = aligned[-1]
        tail = " " + " ".join(source_words[count:])
        aligned[-1] = (start, end, text + tail)

    return aligned or words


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

    for word in align_words_to_script(words):
        current.append(word)
        start = current[0][0]
        end = current[-1][1]
        text = normalize_caption_text("".join(token for _, _, token in current))
        word_count = len(current)
        duration = end - start
        punct_break = current[-1][2].strip().endswith((".", "!", "?", ","))
        if punct_break or word_count >= 5 or duration >= 1.6 or len(text) >= 30:
            flush()

    flush()
    return chunks


def transcribe_audio_to_captions(audio_path: Path) -> list[tuple[float, float, str]]:
    import whisper

    model = whisper.load_model("base")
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


def generate_narration() -> None:
    ensure_tool("ffmpeg")
    AUDIO_DIR.mkdir(exist_ok=True)
    NARRATION_TEXT.write_text("\n".join(NARRATION_LINES))

    if "--fast-voice" not in sys.argv:
        try:
            build_narration_with_chatterbox()
            return
        except Exception as exc:
            print(f"Chatterbox narration failed, falling back to macOS say: {exc}")

    narration_text = " ".join(NARRATION_LINES)
    run(["say", "-v", VOICE_NAME, "-r", VOICE_RATE_WPM, narration_text, "-o", str(NARRATION_AIFF)])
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


def build_narration_with_chatterbox() -> None:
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

    TEMP_AUDIO_DIR.mkdir(parents=True, exist_ok=True)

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
        if not wav_path.exists():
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
    ensure_tool("ffmpeg")
    ensure_tool("ffprobe")
    audio_seconds = media_duration(NARRATION_WAV)
    video_seconds = media_duration(video_path)
    speed_ratio = audio_seconds / video_seconds
    if speed_ratio <= 1.01:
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


def current_audio_source() -> Path:
    if NARRATION_FIT_WAV.exists():
        return NARRATION_FIT_WAV
    return NARRATION_WAV


def burn_captions(video_input: Path, output_path: Path, subtitle_path: Path, font_size: int) -> None:
    subtitle_filter = (
        f"subtitles={subtitle_path.as_posix()}:"
        f"force_style='FontName=Arial,FontSize={font_size},PrimaryColour=&H00FFFFFF,"
        f"OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=36'"
    )
    audio_source = current_audio_source()
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_input),
            "-i",
            str(audio_source),
            "-vf",
            subtitle_filter,
            "-af",
            "volume=2.2",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "23",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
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


class PsilocybinBrainChangesShort(Scene):
    def setup(self) -> None:
        self.camera.background_color = BACKGROUND

    def hold(self, seconds: float) -> None:
        self.wait(seconds)

    def label(self, text: str, size: int = 24, color: str = INK, weight=BOLD) -> Text:
        return Text(text, font_size=size, color=color, weight=weight)

    def floating_note(self, lines: list[str], color: str = INK, size: int = 24) -> VGroup:
        return VGroup(*[self.label(line, size=size, color=color) for line in lines]).arrange(DOWN, buff=0.12)

    def make_background(self) -> VGroup:
        bg = VGroup()
        specs = [
            (BLUE, LEFT * 3.8 + UP * 5.8, 2.0, 0.08),
            (TEAL, RIGHT * 3.5 + UP * 1.6, 1.8, 0.07),
            (ROSE, LEFT * 4.2 + DOWN * 3.5, 1.7, 0.06),
            (GOLD, RIGHT * 3.9 + DOWN * 5.2, 1.9, 0.05),
        ]
        for color, pos, radius, opacity in specs:
            bg.add(
                Circle(
                    radius=radius,
                    stroke_width=0,
                    fill_color=color,
                    fill_opacity=opacity,
                ).move_to(pos)
            )
        return bg

    def brain_icon(self, scale_factor: float = 1.0, color: str = BLUE) -> VGroup:
        left = Circle(radius=0.6, color=color, stroke_width=4).shift(LEFT * 0.45)
        right = Circle(radius=0.6, color=color, stroke_width=4).shift(RIGHT * 0.45)
        left_inner = Arc(radius=0.36, start_angle=PI / 2, angle=PI, color=color, stroke_width=3).shift(LEFT * 0.38)
        right_inner = Arc(radius=0.36, start_angle=-PI / 2, angle=PI, color=color, stroke_width=3).shift(RIGHT * 0.38)
        stem = Line(DOWN * 0.3, DOWN * 0.95, color=color, stroke_width=4)
        brain = VGroup(left, right, left_inner, right_inner, stem)
        brain.scale(scale_factor)
        return brain

    def external_brain(self, width: float = 5.8) -> Mobject:
        if BRAIN_SVG.exists():
            brain = SVGMobject(str(BRAIN_SVG))
            brain.set(width=width)
            return brain
        return self.brain_icon(scale_factor=width / 2.0)

    def mushroom_icon(self, scale_factor: float = 1.0) -> VGroup:
        cap = ArcPolygon(
            LEFT * 0.65 + DOWN * 0.05,
            LEFT * 0.35 + UP * 0.4,
            RIGHT * 0.35 + UP * 0.4,
            RIGHT * 0.65 + DOWN * 0.05,
            color=PURPLE,
            stroke_width=3,
            fill_color="#E9D5FF",
            fill_opacity=1,
        )
        stem = RoundedRectangle(
            corner_radius=0.1,
            width=0.28,
            height=0.72,
            color=GOLD,
            fill_color="#FDE68A",
            fill_opacity=1,
            stroke_width=3,
        ).shift(DOWN * 0.45)
        dots = VGroup(
            Dot(LEFT * 0.25 + UP * 0.12, radius=0.04, color=WHITE),
            Dot(ORIGIN + UP * 0.18, radius=0.04, color=WHITE),
            Dot(RIGHT * 0.24 + UP * 0.08, radius=0.04, color=WHITE),
        )
        mushroom = VGroup(cap, stem, dots)
        mushroom.scale(scale_factor)
        return mushroom

    def timeline_group(self) -> VGroup:
        line = Line(LEFT * 2.2, RIGHT * 2.2, color=MUTED, stroke_width=3)
        points = VGroup(
            Dot(line.get_start(), color=BLUE, radius=0.08),
            Dot(ORIGIN, color=PURPLE, radius=0.08),
            Dot(line.get_end(), color=GREEN, radius=0.08),
        )
        points.move_to(line)
        labels = VGroup(
            self.label("Before", size=18, color=MUTED, weight=MEDIUM).next_to(line.get_start(), DOWN, buff=0.2),
            self.label("Dose", size=18, color=MUTED, weight=MEDIUM).next_to(ORIGIN, DOWN, buff=0.2),
            self.label("1 Month", size=18, color=MUTED, weight=MEDIUM).next_to(line.get_end(), DOWN, buff=0.2),
        )
        return VGroup(line, points, labels)

    def network(self, chaotic: bool = False) -> VGroup:
        node_positions = [
            LEFT * 1.75 + UP * 1.05,
            LEFT * 0.35 + UP * 1.4,
            RIGHT * 1.45 + UP * 0.7,
            LEFT * 1.45 + DOWN * 0.35,
            RIGHT * 0.2 + DOWN * 0.35,
            RIGHT * 1.55 + DOWN * 1.15,
        ]
        nodes = VGroup(*[Dot(pos, radius=0.08, color=TEAL if chaotic else BLUE) for pos in node_positions])
        edges = VGroup()
        pairs = [(0, 1), (1, 2), (0, 3), (1, 4), (3, 4), (4, 5), (2, 4)]
        for a, b in pairs:
            path = Line(nodes[a].get_center(), nodes[b].get_center(), color=MUTED if not chaotic else TEAL, stroke_width=3)
            if chaotic:
                path.set_stroke(width=4)
            edges.add(path)
        particles = VGroup()
        for edge in edges[:6]:
            particle = Dot(edge.point_from_proportion(0.35), radius=0.045, color=GOLD)
            particles.add(particle)
        return VGroup(edges, nodes, particles)

    def eeg_icon(self) -> VGroup:
        frame = RoundedRectangle(corner_radius=0.12, width=1.9, height=1.15, color=BLUE, stroke_width=3)
        wave = VMobject(color=BLUE, stroke_width=3)
        points = [
            frame.get_left() + RIGHT * 0.24,
            frame.get_left() + RIGHT * 0.5 + DOWN * 0.05,
            frame.get_left() + RIGHT * 0.8 + UP * 0.18,
            frame.get_left() + RIGHT * 1.1 + DOWN * 0.22,
            frame.get_left() + RIGHT * 1.45 + UP * 0.1,
            frame.get_right() + LEFT * 0.2,
        ]
        wave.set_points_as_corners(points)
        return VGroup(frame, wave)

    def mri_icon(self) -> VGroup:
        outer = Circle(radius=0.55, color=GREEN, stroke_width=4)
        inner = Circle(radius=0.26, color=GREEN, stroke_width=3)
        bed = RoundedRectangle(corner_radius=0.08, width=1.25, height=0.18, color=MUTED, fill_color=MUTED, fill_opacity=1, stroke_width=0)
        bed.shift(DOWN * 0.75)
        return VGroup(outer, inner, bed)

    def calendar_icon(self) -> VGroup:
        body = RoundedRectangle(corner_radius=0.12, width=1.5, height=1.45, color=RED, stroke_width=3, fill_color="#FEF2F2", fill_opacity=1)
        top = Rectangle(width=1.5, height=0.3, color=RED, fill_color=RED, fill_opacity=1, stroke_width=0).align_to(body, UP)
        rings = VGroup(
            Line(LEFT * 0.36 + UP * 0.82, LEFT * 0.36 + UP * 0.56, color=RED, stroke_width=4),
            Line(RIGHT * 0.36 + UP * 0.82, RIGHT * 0.36 + UP * 0.56, color=RED, stroke_width=4),
        )
        return VGroup(body, top, rings)

    def insight_icon(self) -> VGroup:
        bulb = Circle(radius=0.36, color=GOLD, stroke_width=3)
        base = RoundedRectangle(
            corner_radius=0.05,
            width=0.34,
            height=0.2,
            color=GOLD,
            fill_color="#FDE68A",
            fill_opacity=1,
            stroke_width=2,
        ).move_to(DOWN * 0.48)
        filament = VGroup(
            Line(LEFT * 0.1 + DOWN * 0.02, ORIGIN + DOWN * 0.15, color=GOLD, stroke_width=2),
            Line(RIGHT * 0.1 + DOWN * 0.02, ORIGIN + DOWN * 0.15, color=GOLD, stroke_width=2),
        )
        rays = VGroup(
            Line(UP * 0.5, UP * 0.72, color=GOLD, stroke_width=2),
            Line(LEFT * 0.42 + UP * 0.32, LEFT * 0.6 + UP * 0.46, color=GOLD, stroke_width=2),
            Line(RIGHT * 0.42 + UP * 0.32, RIGHT * 0.6 + UP * 0.46, color=GOLD, stroke_width=2),
        )
        return VGroup(bulb, base, filament, rays)

    def wave_chart(self, high_entropy: bool = False) -> VMobject:
        wave = VMobject(color=BLUE if not high_entropy else TEAL, stroke_width=4)
        y_scale = 0.28 if not high_entropy else 0.5
        points = []
        for i in range(15):
            x = -1.7 + i * 0.24
            y = y_scale * (0.45 if not high_entropy else 1.0) * ((-1) ** i)
            if high_entropy:
                y += [0.05, -0.1, 0.18, -0.22, 0.12][i % 5]
            points.append(np.array([x, y, 0.0]))
        wave.set_points_smoothly(points)
        return wave

    def balance_scale(self) -> VGroup:
        base = Line(DOWN * 0.9, UP * 0.2, color=INK, stroke_width=4)
        beam = Line(LEFT * 1.7 + UP * 0.2, RIGHT * 1.7 + UP * 0.2, color=INK, stroke_width=4)
        left_chain = Line(LEFT * 1.2 + UP * 0.2, LEFT * 1.45 + DOWN * 0.55, color=MUTED, stroke_width=2)
        right_chain = Line(RIGHT * 1.2 + UP * 0.2, RIGHT * 1.45 + DOWN * 0.75, color=MUTED, stroke_width=2)
        left_pan = RoundedRectangle(corner_radius=0.08, width=1.55, height=0.45, color=TEAL, fill_color="#CCFBF1", fill_opacity=1, stroke_width=2)
        right_pan = RoundedRectangle(corner_radius=0.08, width=1.55, height=0.45, color=RED, fill_color="#FEE2E2", fill_opacity=1, stroke_width=2)
        left_pan.move_to(LEFT * 1.45 + DOWN * 0.8)
        right_pan.move_to(RIGHT * 1.45 + DOWN * 1.0)
        left_text = self.label("Interesting findings", size=17, color=TEAL).next_to(left_pan, DOWN, buff=0.16)
        right_text = self.label("Small study", size=17, color=RED).next_to(right_pan, DOWN, buff=0.16)
        return VGroup(base, beam, left_chain, right_chain, left_pan, right_pan, left_text, right_text)

    def construct(self) -> None:
        total_duration = 60.0
        self.add(self.make_background())

        hook_brain = self.external_brain(6.2).move_to(UP * 1.18 + LEFT * 0.05)
        hook_mushroom = self.mushroom_icon(1.12).next_to(hook_brain, RIGHT, buff=0.52).shift(DOWN * 0.2)
        timeline = self.timeline_group().scale(1.34).move_to(DOWN * 1.72)
        hook_note = self.floating_note(["Single dose", "1 month later"], color=MUTED, size=24).move_to(DOWN * 2.65)

        self.play(FadeIn(hook_brain, scale=0.92), run_time=0.8)
        self.play(FadeIn(hook_mushroom, shift=LEFT * 0.15), run_time=0.5)
        self.play(Create(timeline[0]), FadeIn(timeline[1]), FadeIn(timeline[2]), run_time=1.0)
        self.play(FadeIn(hook_note, shift=UP * 0.08), run_time=0.4)
        self.hold(1.7)

        context_network = self.network(chaotic=False).scale(1.55).move_to(UP * 0.95)
        context_network_2 = self.network(chaotic=True).scale(1.55).move_to(UP * 0.95)
        self.play(
            FadeOut(hook_mushroom, scale=0.9),
            FadeOut(timeline, shift=DOWN * 0.1),
            Transform(hook_brain, context_network),
            FadeOut(hook_note),
            run_time=1.0,
        )
        movers = [
            context_network_2[2][0].animate.move_to(context_network_2[0][0].point_from_proportion(0.78)),
            context_network_2[2][1].animate.move_to(context_network_2[0][2].point_from_proportion(0.62)),
            context_network_2[2][2].animate.move_to(context_network_2[0][5].point_from_proportion(0.5)),
            context_network_2[2][3].animate.move_to(context_network_2[0][6].point_from_proportion(0.3)),
        ]
        self.play(Transform(hook_brain, context_network_2), AnimationGroup(*movers, lag_ratio=0.1), run_time=2.2)
        self.hold(2.2)
        after_question = self.label("What lasts after?", size=26, color=INK).move_to(DOWN * 2.55)
        self.play(FadeIn(after_question, shift=UP * 0.08), Indicate(hook_brain, color=TEAL, scale_factor=1.03), run_time=0.8)
        self.play(
            AnimationGroup(
                *[
                    context_network_2[2][0].animate.move_to(context_network_2[0][2].point_from_proportion(0.25)),
                    context_network_2[2][1].animate.move_to(context_network_2[0][4].point_from_proportion(0.82)),
                    context_network_2[2][2].animate.move_to(context_network_2[0][6].point_from_proportion(0.42)),
                    context_network_2[2][3].animate.move_to(context_network_2[0][3].point_from_proportion(0.74)),
                ],
                lag_ratio=0.08,
            ),
            run_time=1.3,
        )
        self.hold(2.7)

        people = VGroup()
        for row in range(4):
            for col in range(7):
                person = Dot(radius=0.08, color=BLUE, fill_opacity=1)
                person.move_to(LEFT * 2.25 + col * RIGHT * 0.75 + UP * (1.95 - row * 0.66))
                people.add(person)
        people[9].set_color(PURPLE).scale(1.4)
        study_label = self.label("28 first-time participants", size=24, color=MUTED).move_to(DOWN * 2.7)
        self.play(FadeOut(hook_brain, shift=UP * 0.1), FadeOut(after_question), FadeIn(study_label), FadeIn(people.scale(1.15), lag_ratio=0.03), run_time=1.0)
        self.hold(1.6)

        eeg = self.eeg_icon().scale(1.35).move_to(LEFT * 2.45 + DOWN * 0.05)
        arrow1 = Arrow(eeg.get_right(), ORIGIN + DOWN * 0.05, buff=0.1, color=MUTED, stroke_width=4, max_tip_length_to_length_ratio=0.15)
        mri = self.mri_icon().scale(1.35).move_to(ORIGIN + DOWN * 0.05)
        arrow2 = Arrow(mri.get_right(), RIGHT * 2.45 + DOWN * 0.05, buff=0.1, color=MUTED, stroke_width=4, max_tip_length_to_length_ratio=0.15)
        cal = self.calendar_icon().scale(1.35).move_to(RIGHT * 2.45 + DOWN * 0.05)
        scan_label = self.label("EEG   MRI   1 month", size=24, color=MUTED).move_to(DOWN * 2.7)
        self.play(FadeOut(study_label), FadeIn(scan_label), FadeIn(eeg), Create(arrow1), run_time=0.7)
        self.hold(1.1)
        self.play(FadeIn(mri), Create(arrow2), run_time=0.7)
        self.hold(1.0)
        self.play(FadeIn(cal), run_time=0.6)
        self.hold(1.6)

        month_label = self.label("1 month follow-up", size=24, color=RED).move_to(DOWN * 2.7)
        self.play(Transform(scan_label, month_label), Indicate(cal, color=RED, scale_factor=1.08), run_time=0.7)
        self.hold(1.2)
        self.play(Indicate(eeg, color=BLUE, scale_factor=1.05), Indicate(mri, color=GREEN, scale_factor=1.05), run_time=0.6)
        self.hold(0.5)

        design_group = VGroup(people, eeg, mri, cal, arrow1, arrow2, scan_label)
        before_net = self.network(chaotic=False).scale(1.22).move_to(LEFT * 2.15 + UP * 1.05)
        after_net = self.network(chaotic=True).scale(1.22).move_to(RIGHT * 2.15 + UP * 1.05)
        before_label = self.label("Before", size=24, color=MUTED).next_to(before_net, UP, buff=0.18)
        after_label = self.label("After", size=24, color=MUTED).next_to(after_net, UP, buff=0.18)
        entropy = self.label("Higher entropy", size=26, color=TEAL).move_to(DOWN * 0.72)
        self.play(
            FadeOut(design_group, shift=UP * 0.1),
            FadeIn(before_net),
            FadeIn(after_net),
            FadeIn(before_label),
            FadeIn(after_label),
            FadeIn(entropy),
            run_time=0.85,
        )
        trail_moves = [
            after_net[2][0].animate.move_to(after_net[0][0].point_from_proportion(0.1)),
            after_net[2][1].animate.move_to(after_net[0][1].point_from_proportion(0.7)),
            after_net[2][2].animate.move_to(after_net[0][5].point_from_proportion(0.2)),
            after_net[2][3].animate.move_to(after_net[0][6].point_from_proportion(0.8)),
        ]
        self.play(AnimationGroup(*trail_moves, lag_ratio=0.08), run_time=1.25)
        self.hold(0.5)
        self.play(Indicate(after_net, color=TEAL, scale_factor=1.03), run_time=0.45)
        self.play(
            AnimationGroup(
                *[
                    after_net[2][0].animate.move_to(after_net[0][1].point_from_proportion(0.18)),
                    after_net[2][1].animate.move_to(after_net[0][3].point_from_proportion(0.38)),
                    after_net[2][2].animate.move_to(after_net[0][4].point_from_proportion(0.55)),
                    after_net[2][3].animate.move_to(after_net[0][5].point_from_proportion(0.66)),
                ],
                lag_ratio=0.08,
            ),
            run_time=0.8,
        )
        self.hold(0.25)

        alpha_before = self.wave_chart(high_entropy=False).scale(1.75).move_to(UP * 1.0)
        alpha_after = self.wave_chart(high_entropy=False).stretch(1.0, 0).scale(0.98, about_point=ORIGIN).move_to(DOWN * 0.95)
        alpha_label = self.label("Alpha", size=24, color=BLUE).next_to(alpha_before, UP, buff=0.15)
        alpha_small = self.label("decreased", size=24, color=RED).next_to(alpha_after, DOWN, buff=0.18)
        self.play(
            FadeOut(before_net),
            FadeOut(after_net),
            FadeOut(before_label),
            FadeOut(after_label),
            FadeOut(entropy),
            Create(alpha_before),
            FadeIn(alpha_label),
            run_time=0.75,
        )
        self.play(TransformFromCopy(alpha_before, alpha_after), FadeIn(alpha_small), run_time=0.85)
        self.hold(0.6)
        self.play(Indicate(alpha_after, color=RED, scale_factor=1.04), run_time=0.45)
        self.hold(0.35)

        month_calendar = self.calendar_icon().scale(1.5).move_to(UP * 1.6)
        month_title = self.label("One month later", size=28, color=RED).next_to(month_calendar, DOWN, buff=0.28)
        self.play(FadeOut(alpha_before), FadeOut(alpha_after), FadeOut(alpha_label), FadeOut(alpha_small), FadeIn(month_calendar, scale=0.95), FadeIn(month_title), run_time=0.65)
        self.hold(0.55)

        wellbeing = VGroup(
            Circle(radius=0.42, color=GREEN, stroke_width=3),
            Arc(radius=0.18, start_angle=PI, angle=PI, color=GREEN, stroke_width=3).shift(DOWN * 0.05),
            Dot(LEFT * 0.12 + UP * 0.1, color=GREEN, radius=0.03),
            Dot(RIGHT * 0.12 + UP * 0.1, color=GREEN, radius=0.03),
            Arrow(DOWN * 0.8, UP * 0.8, buff=0, color=GREEN, stroke_width=4, max_tip_length_to_length_ratio=0.18),
        ).move_to(LEFT * 2.2 + DOWN * 0.05)
        flexibility = VGroup(
            CurvedArrow(LEFT * 0.5 + UP * 0.45, RIGHT * 0.5 + UP * 0.45, angle=-1.2, color=BLUE, stroke_width=4),
            CurvedArrow(RIGHT * 0.5 + DOWN * 0.45, LEFT * 0.5 + DOWN * 0.45, angle=-1.2, color=BLUE, stroke_width=4),
        ).scale(1.3).move_to(ORIGIN + DOWN * 0.1)
        insight = self.insight_icon().scale(1.35).move_to(ORIGIN + DOWN * 0.1)
        white_matter = VGroup(
            Line(LEFT * 0.55 + UP * 0.45, RIGHT * 0.55 + DOWN * 0.45, color=PURPLE, stroke_width=5),
            Line(LEFT * 0.55 + DOWN * 0.45, RIGHT * 0.55 + UP * 0.45, color=PURPLE, stroke_width=5),
            Dot(LEFT * 0.12 + UP * 0.08, color=PURPLE, radius=0.04),
            Dot(RIGHT * 0.18 + DOWN * 0.1, color=PURPLE, radius=0.04),
        ).scale(1.25).move_to(RIGHT * 2.2 + DOWN * 0.05)
        icon_labels = VGroup(
            self.label("Well-being", size=18, color=GREEN).next_to(wellbeing, DOWN, buff=0.15),
            self.label("Insight", size=18, color=GOLD).next_to(insight, DOWN, buff=0.15),
            self.label("Flexibility", size=18, color=BLUE).next_to(flexibility, DOWN, buff=0.15),
            self.label("White matter", size=18, color=PURPLE).next_to(white_matter, DOWN, buff=0.15),
        )
        self.play(FadeIn(wellbeing.scale(1.15)), FadeIn(icon_labels[0]), run_time=0.55)
        self.hold(0.5)
        self.play(FadeIn(insight), FadeIn(icon_labels[1]), run_time=0.55)
        self.hold(0.45)
        self.play(Transform(insight, flexibility), FadeOut(icon_labels[1]), FadeIn(icon_labels[2]), run_time=0.65)
        self.hold(0.45)
        self.play(FadeIn(white_matter.scale(1.15)), FadeIn(icon_labels[3]), run_time=0.6)
        self.hold(0.7)

        caveat_scale = self.balance_scale().scale(1.18).move_to(UP * 1.0)
        question_mark = self.label("?", size=48, color=GOLD).move_to(DOWN * 0.7)
        findings_group = VGroup(month_calendar, month_title, wellbeing, insight, white_matter, icon_labels)
        self.play(
            FadeOut(findings_group, shift=UP * 0.1),
            FadeIn(caveat_scale, scale=0.95),
            FadeIn(question_mark, scale=0.85),
            run_time=0.9,
        )
        self.hold(1.4)
        self.play(Indicate(caveat_scale[4], color=TEAL, scale_factor=1.04), Indicate(caveat_scale[5], color=RED, scale_factor=1.04), run_time=0.65)
        self.hold(0.55)

        end_brain = self.external_brain(5.1).move_to(UP * 2.32)
        end_timeline = self.timeline_group().scale(1.4).move_to(UP * 0.72)
        read_more = self.label("Read more at", size=26, color=INK).move_to(DOWN * 0.65)
        citation_title = self.floating_note(
            [
                "Human brain changes",
                "after first psilocybin use",
            ],
            color=INK,
            size=36,
        )
        citation_author = self.label(PAPER_AUTHOR, size=26, color=BLUE, weight=MEDIUM)
        citation_doi = self.label(f"doi:{PAPER_DOI}", size=24, color=MUTED, weight=MEDIUM)
        source_note = VGroup(citation_title, citation_author, citation_doi).arrange(DOWN, buff=0.24).move_to(DOWN * 1.95)
        self.play(
            FadeOut(caveat_scale),
            FadeOut(question_mark),
            FadeIn(end_brain, scale=0.92),
            FadeIn(end_timeline),
            FadeIn(read_more),
            FadeIn(source_note),
            run_time=0.9,
        )
        self.hold(max(0.0, total_duration - 58.0 - 0.9))
        self.play(FadeOut(VGroup(end_brain, end_timeline, read_more, source_note)), run_time=0.8)


def build_outputs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)

    generate_narration()
    rebuild_from_existing_audio()

    clear_media_dir()
    print(f"Portrait: {PORTRAIT_FINAL}")


def rebuild_from_existing_audio() -> None:
    if not NARRATION_WAV.exists():
        raise SystemExit(f"Missing narration audio: {NARRATION_WAV}")

    render_scene("PsilocybinBrainChangesShort", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = MEDIA_DIR / "videos" / SCRIPT_PATH.stem / "854p15" / PORTRAIT_RAW.name
    fit_audio_to_video(portrait_rendered)
    caption_segments = shift_caption_segments(transcribe_audio_to_captions(current_audio_source()))
    write_srt(caption_segments, CAPTIONS_SRT)
    burn_captions(portrait_rendered, PORTRAIT_FINAL, CAPTIONS_SRT, font_size=15)


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--rebuild-from-audio" in sys.argv:
        rebuild_from_existing_audio()
    else:
        print("Usage:")
        print("  .venv/bin/python script/video3_psilocybin_brain_changes.py --build")
        print("  .venv/bin/python script/video3_psilocybin_brain_changes.py --rebuild-from-audio")
