from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from manim import *


TITLE = "Attention Is All You Need"
VIDEO_SLUG = "video4_attention_is_all_you_need"
PAPER_AUTHOR = "Ashish Vaswani et al."
PAPER_DOI = "10.48550/arXiv.1706.03762"
PAPER_YEAR = "2017"
PAPER_SOURCE = "arxiv.org"

SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
MEDIA_DIR = OUTPUT_DIR / "manim_media"
TEMP_AUDIO_DIR = AUDIO_DIR / f"{VIDEO_SLUG}_segments"

BACKGROUND = WHITE
INK = "#111827"
MUTED = "#6B7280"
LIGHT = "#E5E7EB"
BLUE = "#2563EB"
TEAL = "#0F766E"
GREEN = "#16A34A"
GOLD = "#D97706"
RED = "#DC2626"
PURPLE = "#7C3AED"
CYAN = "#0891B2"

PORTRAIT_RESOLUTION = "1080,1920"
PORTRAIT_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_portrait_raw.mp4"
PORTRAIT_FINAL = OUTPUT_DIR / f"{VIDEO_SLUG}_portrait.mp4"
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
CAPTION_MIN_WORDS = 2
CAPTION_MAX_WORDS = 8
CAPTION_GAP_SECONDS = 0.05
CAPTION_MARGIN_V = 44
CAPTION_AVOID_ENDINGS = {
    "a",
    "an",
    "and",
    "at",
    "by",
    "for",
    "from",
    "in",
    "into",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "while",
    "with",
}
CAPTION_AVOID_STARTS = {
    "and",
    "at",
    "because",
    "but",
    "if",
    "in",
    "it",
    "of",
    "or",
    "that",
    "the",
    "to",
    "while",
    "with",
}

NARRATION_LINES = [
    "ChatGPT did not invent modern AI. One paper published in 2017 changed everything. It was called Attention Is All You Need.",
    "Before this paper, AI often read text one word at a time, trying to squeeze the whole sentence into a fading memory.",
    "The longer the sentence became, the harder it was to keep track of which earlier words mattered most.",
    "The researchers proposed something surprisingly simple. Let every word directly look at every other word, and score which connections deserve attention.",
    "This idea is called self-attention. Instead of remembering everything equally, the model learns which words carry the structure and meaning.",
    "Because every word can be processed at the same time, training became much faster, while understanding also improved.",
    "That design became the transformer, the foundation for models like ChatGPT. If you want to explore the research yourself, read more at arxiv dot org. The full paper is linked in the description.",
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
    return re.sub(r"\s+", " ", text).strip()


def script_words() -> list[str]:
    return re.findall(r"\S+", " ".join(NARRATION_LINES))


def align_words_to_script(words: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    aligned: list[tuple[float, float, str]] = []
    source_words = script_words()
    count = min(len(words), len(source_words))

    for index in range(count):
        start, end, _ = words[index]
        aligned.append((start, end, source_words[index]))

    if len(source_words) > count and aligned:
        start, end, last = aligned[-1]
        aligned[-1] = (start, end, f"{last} " + " ".join(source_words[count:]))

    return aligned or words


def clean_word(word: str) -> str:
    return re.sub(r"^[^\w]+|[^\w]+$", "", word).lower()


def strong_caption_break(word: str) -> bool:
    return word.rstrip().endswith((".", "?", "!", ";", ":"))


def soft_caption_break(word: str) -> bool:
    return word.rstrip().endswith(",")


def should_force_break(chunk: list[tuple[float, float, str]]) -> bool:
    if len(chunk) < CAPTION_MAX_WORDS:
        return False
    last_word = clean_word(chunk[-1][2])
    return last_word not in CAPTION_AVOID_ENDINGS


def split_caption_lines(text: str) -> str:
    words = text.split()
    if len(words) <= 4:
        return text
    best_index = None
    best_score = None
    for index in range(2, len(words) - 1):
        left = words[:index]
        right = words[index:]
        if clean_word(left[-1]) in CAPTION_AVOID_ENDINGS:
            continue
        if clean_word(right[0]) in CAPTION_AVOID_STARTS:
            continue
        score = abs(len(left) - len(right))
        if best_score is None or score < best_score:
            best_score = score
            best_index = index
    if best_index is None:
        best_index = len(words) // 2
    return " ".join(words[:best_index]) + "\n" + " ".join(words[best_index:])


def phrase_segments(words: list[tuple[float, float, str]]) -> list[tuple[float, float, str]]:
    aligned = align_words_to_script(words)
    segments: list[tuple[float, float, str]] = []
    sentence: list[tuple[float, float, str]] = []

    def flush_chunk(chunk: list[tuple[float, float, str]]) -> None:
        if not chunk:
            return
        start = chunk[0][0]
        end = max(chunk[-1][1] - CAPTION_GAP_SECONDS, start + 0.12)
        text = normalize_caption_text(" ".join(part[2] for part in chunk))
        if text:
            segments.append((start, end, split_caption_lines(text)))

    def flush_sentence(sentence_words: list[tuple[float, float, str]]) -> None:
        chunk: list[tuple[float, float, str]] = []
        for index, word in enumerate(sentence_words):
            chunk.append(word)
            current = word[2]
            next_word = clean_word(sentence_words[index + 1][2]) if index + 1 < len(sentence_words) else ""
            chunk_size = len(chunk)

            if chunk_size >= max(3, CAPTION_MIN_WORDS) and soft_caption_break(current) and next_word not in CAPTION_AVOID_STARTS:
                flush_chunk(chunk)
                chunk = []
                continue
            if should_force_break(chunk):
                flush_chunk(chunk)
                chunk = []
                continue
            if chunk_size >= CAPTION_MAX_WORDS + 2:
                flush_chunk(chunk)
                chunk = []
        flush_chunk(chunk)

    for word in aligned:
        sentence.append(word)
        if strong_caption_break(word[2]):
            flush_sentence(sentence)
            sentence = []

    if sentence:
        flush_sentence(sentence)

    return segments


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
        return phrase_segments(words)

    fallback: list[tuple[float, float, str]] = []
    for segment in result.get("segments", []):
        text = normalize_caption_text(str(segment["text"]))
        if text:
            fallback.append((float(segment["start"]), float(segment["end"]), text))
    return fallback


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
            wav = model.generate(line, audio_prompt_path=str(VOICE_PROMPT_WAV)).detach().cpu()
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
    return NARRATION_FIT_WAV if NARRATION_FIT_WAV.exists() else NARRATION_WAV


def burn_captions(video_input: Path, output_path: Path, subtitle_path: Path, font_size: int) -> None:
    subtitle_filter = (
        f"subtitles={subtitle_path.as_posix()}:original_size=1080x1920:"
        f"force_style='FontName=Arial,FontSize={font_size},PrimaryColour=&H00FFFFFF,"
        f"OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV={CAPTION_MARGIN_V}'"
    )
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_input),
            "-i",
            str(current_audio_source()),
            "-vf",
            subtitle_filter,
            "-af",
            "volume=2.2",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "21",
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


def find_rendered_output(file_name: str) -> Path:
    matches = list(MEDIA_DIR.rglob(file_name))
    if not matches:
        raise SystemExit(f"Could not find rendered output: {file_name}")
    return matches[0]


def render_scene(scene_name: str, resolution: str, output_path: Path) -> None:
    manim_bin = ROOT / ".venv" / "bin" / "manim"
    if not manim_bin.exists():
        raise SystemExit(f"Missing Manim binary: {manim_bin}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    clear_media_dir()
    run(
        [
            str(manim_bin),
            "-qh",
            "--fps",
            "60",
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


class AttentionPaperShort(MovingCameraScene):
    def setup(self) -> None:
        self.camera.background_color = BACKGROUND

    def label(self, text: str, size: int = 42, color: str = INK, weight=BOLD) -> Text:
        return Text(text, font_size=size, color=color, weight=weight)

    def soft_dots(self) -> VGroup:
        dots = VGroup()
        for color, pos, radius, opacity in [
            (BLUE, LEFT * 4.3 + UP * 7.0, 1.1, 0.08),
            (TEAL, RIGHT * 3.8 + UP * 2.1, 1.0, 0.08),
            (GOLD, RIGHT * 3.2 + DOWN * 6.2, 1.1, 0.06),
            (RED, LEFT * 4.4 + DOWN * 5.1, 1.0, 0.05),
        ]:
            dots.add(Circle(radius=radius, fill_color=color, fill_opacity=opacity, stroke_width=0).move_to(pos))
        return dots

    def product_icon(self, primary: str, accent: str, shape: str) -> VGroup:
        if shape == "ring":
            outer = Circle(radius=0.72, color=primary, stroke_width=8)
            inner = Circle(radius=0.28, color=accent, stroke_width=6)
            mark = Dot(UP * 0.45 + RIGHT * 0.18, radius=0.06, color=accent)
            return VGroup(outer, inner, mark)
        if shape == "star":
            spikes = Star(6, outer_radius=0.8, inner_radius=0.42, color=primary, stroke_width=6)
            core = Circle(radius=0.22, color=accent, fill_color=accent, fill_opacity=1, stroke_width=0)
            return VGroup(spikes, core)
        if shape == "hex":
            poly = RegularPolygon(6, radius=0.82, color=primary, stroke_width=6)
            slash = Line(LEFT * 0.45 + UP * 0.38, RIGHT * 0.45 + DOWN * 0.38, color=accent, stroke_width=8)
            return VGroup(poly, slash)
        bubble = RoundedRectangle(corner_radius=0.24, width=1.45, height=1.15, color=primary, stroke_width=6)
        fold = Arc(radius=0.28, start_angle=-PI / 2, angle=PI / 2, color=accent, stroke_width=6).shift(RIGHT * 0.2)
        return VGroup(bubble, fold)

    def paper_card(self, width: float = 5.1, title_only: bool = False) -> VGroup:
        card = RoundedRectangle(corner_radius=0.18, width=width, height=width * 1.23, color=INK, stroke_width=3)
        card.set_fill(WHITE, opacity=1)
        top_line = Line(card.get_top() + DOWN * 0.55 + LEFT * 1.45, card.get_top() + DOWN * 0.55 + RIGHT * 1.45, color=LIGHT, stroke_width=4)
        title = self.label("Attention Is All You Need", size=30 if title_only else 28, color=INK).set(width=width * 0.78)
        title.move_to(card.get_center() + UP * 0.15)
        title_group = VGroup(title)
        if not title_only:
            authors = self.label(PAPER_AUTHOR, size=20, color=BLUE, weight=MEDIUM).next_to(title, DOWN, buff=0.22)
            year = self.label(PAPER_YEAR, size=20, color=MUTED, weight=MEDIUM).next_to(authors, DOWN, buff=0.12)
            doi = self.label(PAPER_DOI, size=17, color=MUTED, weight=MEDIUM).next_to(year, DOWN, buff=0.14)
            source = self.label(PAPER_SOURCE, size=20, color=TEAL, weight=MEDIUM).next_to(doi, DOWN, buff=0.18)
            title_group.add(authors, year, doi, source)
        return VGroup(card, top_line, title_group)

    def sentence_words(self, words: list[str], y: float = 0.0, scale: float = 1.0) -> VGroup:
        group = VGroup(*[self.label(word, size=int(42 * scale), color=INK, weight=MEDIUM) for word in words])
        group.arrange(RIGHT, buff=0.22)
        group.move_to(UP * y)
        return group

    def memory_box(self, width: float = 2.0, height: float = 1.55) -> RoundedRectangle:
        box = RoundedRectangle(corner_radius=0.2, width=width, height=height, color=PURPLE, stroke_width=4)
        box.set_fill("#F5F3FF", opacity=1)
        return box

    def word_nodes(self, words: list[str], radius: float = 2.7) -> tuple[VGroup, list[np.ndarray]]:
        positions: list[np.ndarray] = []
        for index in range(len(words)):
            theta = TAU * index / len(words) + PI / 7
            positions.append(np.array([radius * np.cos(theta), radius * np.sin(theta), 0.0]))
        nodes = VGroup()
        for word, pos in zip(words, positions):
            circle = Circle(radius=0.38, color=BLUE, stroke_width=4, fill_color="#DBEAFE", fill_opacity=1).move_to(pos)
            text = self.label(word, size=21, color=INK, weight=MEDIUM).move_to(pos)
            nodes.add(VGroup(circle, text))
        return nodes, positions

    def connection_line(self, start: np.ndarray, end: np.ndarray, strength: float) -> Line:
        line = Line(start, end, color=TEAL if strength > 0.72 else LIGHT, stroke_width=2 + 7 * strength)
        line.set_opacity(0.16 + 0.84 * strength)
        return line

    def processor_row(self, count: int, color: str, stacked: bool) -> VGroup:
        blocks = VGroup()
        for index in range(count):
            rect = RoundedRectangle(corner_radius=0.12, width=1.0, height=0.55, color=color, stroke_width=3)
            rect.set_fill(color, opacity=0.16)
            if stacked:
                rect.move_to(DOWN * index * 0.85)
            else:
                rect.move_to(RIGHT * index * 1.25)
            blocks.add(rect)
        return blocks

    def logo_mark(self) -> VGroup:
        ring = Circle(radius=0.78, color=BLUE, stroke_width=5)
        node_a = Dot(LEFT * 0.35 + UP * 0.18, radius=0.08, color=TEAL)
        node_b = Dot(RIGHT * 0.35 + UP * 0.18, radius=0.08, color=PURPLE)
        node_c = Dot(DOWN * 0.36, radius=0.08, color=GOLD)
        links = VGroup(
            Line(node_a.get_center(), node_b.get_center(), color=BLUE, stroke_width=3),
            Line(node_a.get_center(), node_c.get_center(), color=BLUE, stroke_width=3),
            Line(node_b.get_center(), node_c.get_center(), color=BLUE, stroke_width=3),
        )
        return VGroup(ring, links, node_a, node_b, node_c)

    def construct(self) -> None:
        self.add(self.soft_dots())
        self.camera.frame.scale(0.9)

        icons = VGroup(
            self.product_icon(GREEN, TEAL, "ring").move_to(LEFT * 3.2 + UP * 3.4),
            self.product_icon("#D97706", "#F59E0B", "star").move_to(RIGHT * 3.1 + UP * 3.4),
            self.product_icon(PURPLE, "#A78BFA", "hex").move_to(LEFT * 3.2 + DOWN * 1.2),
            self.product_icon(CYAN, BLUE, "bubble").move_to(RIGHT * 3.1 + DOWN * 1.2),
        )
        paper = self.paper_card(title_only=True).scale(0.92).move_to(ORIGIN + UP * 0.7)

        self.play(LaggedStart(*[FadeIn(icon, scale=0.8) for icon in icons], lag_ratio=0.12), run_time=1.0)
        self.play(self.camera.frame.animate.scale(1.15).move_to(UP * 1.1), run_time=0.9, rate_func=smooth)
        self.play(*[icon.animate.move_to(ORIGIN + UP * 0.7).scale(0.7) for icon in icons], run_time=1.2, rate_func=smooth)
        self.play(ReplacementTransform(icons, paper), run_time=1.0)
        self.play(self.camera.frame.animate.scale(0.88).move_to(UP * 0.8), run_time=0.7, rate_func=smooth)
        self.wait(0.2)

        base_words = ["The", "cat", "sat", "on", "the", "mat."]
        word_group = self.sentence_words(base_words, y=1.2, scale=1.0)
        memory = self.memory_box(1.8, 1.4).move_to(DOWN * 2.1)
        packets = VGroup()
        faded_memory = paper.copy()
        self.play(Transform(paper, word_group), FadeIn(memory), self.camera.frame.animate.scale(1.05).move_to(ORIGIN), run_time=1.4)

        for index, word in enumerate(word_group):
            pulse = SurroundingRectangle(word, color=GOLD, corner_radius=0.1, buff=0.1, stroke_width=4)
            packet = Dot(memory.get_center() + UP * (0.38 - index * 0.1), radius=0.06, color=PURPLE)
            packets.add(packet)
            new_memory = self.memory_box(1.8 + index * 0.18, 1.4 + index * 0.1).move_to(memory.get_center())
            fades = [word_group[j].animate.set_opacity(max(0.25, 1 - 0.14 * (index - j + 1))) for j in range(index)]
            self.play(Create(pulse), FadeIn(packet, scale=0.8), Transform(memory, new_memory), *fades, run_time=0.58)
            self.play(FadeOut(pulse), run_time=0.18)

        self.play(self.camera.frame.animate.shift(DOWN * 0.2), run_time=1.0, rate_func=smooth)
        self.wait(0.35)

        extra_words = ["while", "a", "small", "black", "kitten", "watched", "from", "the", "doorway."]
        longer_words = self.sentence_words(base_words + extra_words, y=1.15, scale=0.82)
        overflow_memory = self.memory_box(3.5, 2.5).move_to(DOWN * 1.9)
        questions = VGroup(
            self.label("?", size=48, color=RED).move_to(memory.get_top() + UP * 0.55 + LEFT * 0.55),
            self.label("?", size=54, color=RED).move_to(memory.get_top() + UP * 0.76),
            self.label("?", size=44, color=RED).move_to(memory.get_top() + UP * 0.5 + RIGHT * 0.58),
        )
        self.play(Transform(word_group, longer_words), Transform(memory, overflow_memory), self.camera.frame.animate.scale(0.9).move_to(DOWN * 0.3), run_time=1.5)
        for index, word in enumerate(word_group):
            if index < 8:
                word.set_opacity(0.24)
            elif index < 11:
                word.set_opacity(0.48)
        self.play(FadeIn(questions, shift=UP * 0.16), run_time=0.9)
        self.play(memory.animate.stretch(1.04, 0).stretch(1.08, 1), self.camera.frame.animate.scale(0.9).move_to(DOWN * 1.5), run_time=1.4)
        self.play(
            word_group.animate.shift(UP * 0.06),
            questions.animate.shift(UP * 0.1),
            self.camera.frame.animate.scale(0.96).move_to(DOWN * 1.25),
            run_time=1.7,
            rate_func=smooth,
        )
        self.wait(1.6)

        network_words = ["The", "cat", "sat", "on", "the", "mat"]
        nodes, positions = self.word_nodes(network_words)
        lines = VGroup()
        strong_lines = VGroup()
        for i, start in enumerate(positions):
            for j, end in enumerate(positions):
                if i >= j:
                    continue
                strength = 0.9 if {i, j} in ({1, 2}, {2, 5}, {0, 1}, {3, 5}) else 0.28 + 0.12 * ((i + j) % 3)
                line = self.connection_line(start, end, strength)
                lines.add(line)
                if strength > 0.72:
                    strong_lines.add(line.copy())
        node_dots = VGroup(*[node[0] for node in nodes])
        self.play(
            ReplacementTransform(VGroup(word_group, memory, questions), node_dots),
            self.camera.frame.animate.scale(0.82).move_to(ORIGIN + UP * 0.1),
            run_time=1.2,
        )
        self.play(Transform(node_dots, nodes), run_time=0.9)
        self.play(LaggedStart(*[Create(line) for line in lines], lag_ratio=0.025), run_time=4.8)
        self.play(self.camera.frame.animate.shift(RIGHT * 0.35 + UP * 0.12), run_time=2.0, rate_func=smooth)
        self.play(*[line.animate.set_stroke(opacity=min(1.0, line.get_stroke_opacity() + 0.18)) for line in lines[:10]], run_time=1.1)
        self.play(
            self.camera.frame.animate.shift(LEFT * 0.5 + DOWN * 0.08),
            *[line.animate.set_stroke(width=line.get_stroke_width() + 0.4) for line in strong_lines],
            run_time=2.0,
            rate_func=smooth,
        )
        self.wait(1.1)

        weak_lines = VGroup(*[line for line in lines if line.get_stroke_width() < 5.0])
        pulses = VGroup()
        for line in strong_lines:
            pulse = Dot(line.point_from_proportion(0.15), radius=0.07, color=GOLD)
            pulses.add(pulse)
        self.play(FadeOut(weak_lines, scale=0.96), run_time=1.3)
        self.play(
            *[
                pulse.animate.move_to(strong_lines[index].point_from_proportion(0.86))
                for index, pulse in enumerate(pulses)
            ],
            self.camera.frame.animate.scale(0.88).move_to(RIGHT * 0.4 + UP * 0.35),
            run_time=2.4,
            rate_func=smooth,
        )
        self.play(*[line.animate.set_color(GOLD).set_stroke(width=line.get_stroke_width() + 1.4) for line in strong_lines], run_time=1.0)
        follow_pulses = VGroup(*[Dot(line.point_from_proportion(0.1), radius=0.06, color=BLUE) for line in strong_lines])
        self.add(follow_pulses)
        self.play(
            *[
                follow_pulses[index].animate.move_to(strong_lines[index].point_from_proportion(0.95))
                for index in range(len(follow_pulses))
            ],
            self.camera.frame.animate.shift(LEFT * 0.28),
            run_time=2.3,
            rate_func=smooth,
        )
        self.play(FadeOut(follow_pulses, scale=0.9), run_time=0.5)
        self.wait(1.4)

        left_side = VGroup()
        right_side = VGroup()
        divider = Line(UP * 5.8, DOWN * 5.8, color=LIGHT, stroke_width=4)
        seq_track = self.processor_row(4, RED, stacked=True).move_to(LEFT * 2.75 + UP * 0.25)
        par_track = self.processor_row(4, GREEN, stacked=False).move_to(RIGHT * 2.7 + UP * 0.25)
        seq_token = Dot(seq_track[0].get_left() + RIGHT * 0.22, radius=0.11, color=RED)
        par_tokens = VGroup(*[Dot(block.get_left() + RIGHT * 0.22, radius=0.11, color=GREEN) for block in par_track])
        check = VGroup(
            Circle(radius=0.36, color=GREEN, stroke_width=4),
            Line(LEFT * 0.14, ORIGIN + DOWN * 0.12, color=GREEN, stroke_width=5),
            Line(ORIGIN + DOWN * 0.12, RIGHT * 0.2 + UP * 0.18, color=GREEN, stroke_width=5),
        ).move_to(RIGHT * 4.0 + UP * 3.7)

        processing_group = VGroup(divider, seq_track, par_track, seq_token, par_tokens)
        self.play(ReplacementTransform(VGroup(lines, nodes, pulses), processing_group), self.camera.frame.animate.scale(0.95).move_to(ORIGIN), run_time=1.3)
        for index, block in enumerate(seq_track):
            self.play(seq_token.animate.move_to(block.get_right() + LEFT * 0.22), Indicate(block, color=RED, scale_factor=1.04), run_time=0.72)
            if index < len(seq_track) - 1:
                self.play(seq_token.animate.move_to(seq_track[index + 1].get_left() + RIGHT * 0.22), run_time=0.2)
        self.play(*[token.animate.move_to(par_track[index].get_right() + LEFT * 0.22) for index, token in enumerate(par_tokens)], run_time=1.0)
        self.play(FadeIn(check, scale=0.8), run_time=0.5)
        self.play(
            self.camera.frame.animate.shift(RIGHT * 0.22),
            seq_track.animate.set_opacity(0.85),
            par_track.animate.set_opacity(1.0),
            run_time=1.1,
        )
        self.play(
            *[token.animate.shift(RIGHT * 0.18) for token in par_tokens],
            check.animate.scale(1.04),
            run_time=1.2,
            rate_func=smooth,
        )
        self.wait(1.6)

        final_card = self.paper_card(width=6.2, title_only=False).move_to(UP * 0.35)
        logo = VGroup(self.logo_mark().scale(0.9), self.label("Explain This Paper", size=30, color=INK)).arrange(DOWN, buff=0.24).move_to(DOWN * 2.85)
        self.play(
            ReplacementTransform(processing_group, final_card),
            FadeOut(check),
            self.camera.frame.animate.scale(0.92).move_to(UP * 0.38),
            run_time=1.2,
        )
        self.play(final_card.animate.scale(1.1), run_time=1.2)
        self.play(FadeIn(logo, shift=UP * 0.16), run_time=0.8)
        self.play(self.camera.frame.animate.scale(0.86).move_to(UP * 0.62), run_time=1.0)
        self.wait(1.0)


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

    render_scene("AttentionPaperShort", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = find_rendered_output(PORTRAIT_RAW.name)
    fit_audio_to_video(portrait_rendered)
    captions = transcribe_audio_to_captions(current_audio_source())
    write_srt(captions, CAPTIONS_SRT)
    burn_captions(portrait_rendered, PORTRAIT_FINAL, CAPTIONS_SRT, font_size=16)


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--rebuild-from-audio" in sys.argv:
        rebuild_from_existing_audio()
    else:
        print("Usage:")
        print("  .venv/bin/python script/video4_attention_is_all_you_need.py --build")
        print("  .venv/bin/python script/video4_attention_is_all_you_need.py --rebuild-from-audio")
