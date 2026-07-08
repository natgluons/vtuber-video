from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from manim import *


TITLE = "How a Random Forest Predicts House Prices"
VIDEO_SLUG = "video5_random_forest_classifier_vs_regressor"
PAPER_AUTHOR = "Trevor Hastie, Robert Tibshirani, Jerome Friedman"
PAPER_DOI = "10.1007/978-0-387-84858-7"
PAPER_YEAR = "2009"
PAPER_SOURCE = "hastie.su.domains"
BOOK_TITLE = "The Elements of Statistical Learning"
CHAPTER_TITLE = "Chapter 15: Random Forests"

SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
MEDIA_DIR = OUTPUT_DIR / "manim_media"
TEMP_AUDIO_DIR = AUDIO_DIR / f"{VIDEO_SLUG}_segments"

BACKGROUND = BLACK
INK = "#F8FAFC"
MUTED = "#CBD5E1"
LIGHT = "#475569"
BLUE = "#2563EB"
TEAL = "#0F766E"
GREEN = "#16A34A"
GOLD = "#D97706"
RED = "#DC2626"
PURPLE = "#7C3AED"

PORTRAIT_RESOLUTION = "1080,1920"
PORTRAIT_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_portrait_raw.mp4"
PORTRAIT_CLEAN = OUTPUT_DIR / f"{VIDEO_SLUG}_portrait_clean.mp4"
PORTRAIT_CAPTIONED = OUTPUT_DIR / f"{VIDEO_SLUG}_portrait_captioned.mp4"
NARRATION_TEXT = AUDIO_DIR / f"{VIDEO_SLUG}_narration.txt"
NARRATION_AIFF = AUDIO_DIR / f"{VIDEO_SLUG}_narration.aiff"
NARRATION_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_narration.wav"
CAPTIONS_SRT = AUDIO_DIR / f"{VIDEO_SLUG}_narration.srt"
VOICE_NAME = "Samantha"
VOICE_RATE_WPM = "165"
SILENCE_SECONDS = 0.12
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
    "Imagine you want to predict the price of a house without asking a real estate expert. How can a computer make a surprisingly accurate guess?",
    "A Random Forest learns from thousands of houses that already sold. Each house comes with features like square footage, bedrooms, age, and the final sale price.",
    "Inside the forest, each decision tree asks simple questions about that house. Is it larger than two thousand square feet? Does it have more than three bedrooms?",
    "By following those questions, the house lands in a leaf with similar homes. That leaf gives one price estimate.",
    "But one tree is not enough. A Random Forest builds many different trees, each trained on a different random sample of houses.",
    "Every tree gives its own estimate for the same house. Then the forest averages those estimates into one final predicted price.",
    "That is why Random Forests are so useful for house price prediction. If you want to explore the original research, the paper is linked in the description.",
    "Click subscribe to follow Explain This Paper for more simple machine learning breakdowns.",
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

    for word in words:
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

    if TEMP_AUDIO_DIR.exists():
        shutil.rmtree(TEMP_AUDIO_DIR)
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


def fit_video_to_audio(video_input: Path, audio_input: Path, output_path: Path) -> None:
    ensure_tool("ffmpeg")
    audio_seconds = media_duration(audio_input)
    video_seconds = media_duration(video_input)
    speed_ratio = audio_seconds / video_seconds
    if abs(speed_ratio - 1.0) <= 0.01:
        shutil.copy2(video_input, output_path)
        return
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_input),
            "-an",
            "-vf",
            f"setpts={speed_ratio:.6f}*PTS",
            "-r",
            "60",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "18",
            str(output_path),
        ]
    )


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
            "-vf",
            subtitle_filter,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "21",
            "-c:a",
            "copy",
            str(output_path),
        ]
    )


def mux_audio(video_input: Path, audio_input: Path, output_path: Path) -> None:
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_input),
            "-i",
            str(audio_input),
            "-af",
            "volume=2.2",
            "-c:v",
            "copy",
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


class RandomForestHousePriceShort(MovingCameraScene):
    def setup(self) -> None:
        self.camera.background_color = BACKGROUND

    def label(self, text: str, size: int = 34, color: str = INK, weight=BOLD) -> Text:
        return Text(text, font_size=size, color=color, weight=weight)

    def soft_dots(self) -> VGroup:
        dots = VGroup()
        for color, pos, radius, opacity in [
            (BLUE, LEFT * 4.5 + UP * 7.0, 1.15, 0.07),
            (TEAL, RIGHT * 4.0 + UP * 2.5, 1.05, 0.07),
            (GOLD, RIGHT * 3.6 + DOWN * 6.0, 1.15, 0.05),
            (PURPLE, LEFT * 4.2 + DOWN * 4.8, 1.0, 0.05),
        ]:
            dots.add(Circle(radius=radius, fill_color=color, fill_opacity=opacity, stroke_width=0).move_to(pos))
        return dots

    def house_icon(self, scale_factor: float = 1.0, body_fill: str = "#DBEAFE", roof_fill: str = "#FECACA") -> VGroup:
        body = RoundedRectangle(corner_radius=0.06, width=0.8, height=0.58, color=BLUE, stroke_width=5)
        body.set_fill(body_fill, opacity=1)
        roof = Polygon(
            LEFT * 0.54 + UP * 0.08,
            ORIGIN + UP * 0.56,
            RIGHT * 0.54 + UP * 0.08,
            color=RED,
            stroke_width=5,
        )
        roof.set_fill(roof_fill, opacity=1)
        door = RoundedRectangle(corner_radius=0.04, width=0.18, height=0.26, color=GOLD, stroke_width=3)
        door.set_fill("#FEF3C7", opacity=1)
        door.move_to(DOWN * 0.17)
        return VGroup(body, roof, door).scale(scale_factor)

    def feature_card(self, lines: list[str], width: float = 1.28, color: str = LIGHT) -> VGroup:
        card = RoundedRectangle(corner_radius=0.12, width=width, height=1.0, color=color, stroke_width=3)
        card.set_fill("#0F172A", opacity=1)
        labels = VGroup(*[self.label(line, size=18, color=MUTED, weight=MEDIUM) for line in lines]).arrange(DOWN, buff=0.08)
        labels.move_to(card.get_center())
        return VGroup(card, labels)

    def dataset_panel(self) -> VGroup:
        box = RoundedRectangle(corner_radius=0.18, width=3.55, height=4.2, color=LIGHT, stroke_width=3)
        box.set_fill("#0F172A", opacity=1)
        label = self.label("Sold houses", size=24, color=INK, weight=MEDIUM).next_to(box, UP, buff=0.18)
        rows = VGroup()
        y_positions = [1.15, 0.45, -0.25, -0.95]
        texts = [
            ("3 bd", "1800 sf", "12 yr", "$410k"),
            ("4 bd", "2200 sf", "8 yr", "$428k"),
            ("4 bd", "2400 sf", "5 yr", "$435k"),
            ("3 bd", "2100 sf", "15 yr", "$417k"),
        ]
        for y, row_data in zip(y_positions, texts):
            house = self.house_icon(scale_factor=0.34).move_to(box.get_center() + LEFT * 1.22 + UP * y)
            row = VGroup(house)
            x_positions = [-0.42, 0.52, 1.35, 2.2]
            for x, text in zip(x_positions, row_data):
                chip = self.label(text, size=16, color=MUTED, weight=MEDIUM).move_to(
                    box.get_center() + LEFT * 1.12 + RIGHT * x + UP * y + DOWN * 0.03
                )
                row.add(chip)
            rows.add(row)
        headers = VGroup(
            self.label("Bedrooms", size=15, color=BLUE, weight=MEDIUM),
            self.label("Size", size=15, color=BLUE, weight=MEDIUM),
            self.label("Age", size=15, color=BLUE, weight=MEDIUM),
            self.label("Price", size=15, color=BLUE, weight=MEDIUM),
        )
        header_x_positions = [-0.42, 0.52, 1.35, 2.2]
        for header, x in zip(headers, header_x_positions):
            header.move_to(box.get_center() + LEFT * 1.12 + RIGHT * x + UP * 1.7)
        return VGroup(box, label, headers, rows)

    def tree_diagram(self, scale_factor: float = 1.0, color: str = BLUE) -> VGroup:
        root = Dot(UP * 1.75, radius=0.08, color=color)
        left_mid = Dot(LEFT * 1.15 + UP * 0.7, radius=0.07, color=color)
        right_mid = Dot(RIGHT * 1.15 + UP * 0.7, radius=0.07, color=color)
        left_low = Dot(LEFT * 1.8 + DOWN * 0.45, radius=0.07, color=color)
        center_low = Dot(DOWN * 0.15, radius=0.07, color=color)
        right_low = Dot(RIGHT * 1.8 + DOWN * 0.45, radius=0.07, color=color)
        branches = VGroup(
            Line(root.get_center(), left_mid.get_center(), color=color, stroke_width=5),
            Line(root.get_center(), right_mid.get_center(), color=color, stroke_width=5),
            Line(left_mid.get_center(), left_low.get_center(), color=color, stroke_width=5),
            Line(left_mid.get_center(), center_low.get_center(), color=color, stroke_width=5),
            Line(right_mid.get_center(), center_low.get_center(), color=color, stroke_width=5),
            Line(right_mid.get_center(), right_low.get_center(), color=color, stroke_width=5),
        )
        leaves = VGroup(
            Circle(radius=0.26, color=TEAL, stroke_width=4, fill_color="#CCFBF1", fill_opacity=1).move_to(left_low.get_center() + DOWN * 0.48),
            Circle(radius=0.26, color=TEAL, stroke_width=4, fill_color="#CCFBF1", fill_opacity=1).move_to(center_low.get_center() + DOWN * 0.48),
            Circle(radius=0.26, color=TEAL, stroke_width=4, fill_color="#CCFBF1", fill_opacity=1).move_to(right_low.get_center() + DOWN * 0.48),
        )
        nodes = VGroup(root, left_mid, right_mid, left_low, center_low, right_low)
        return VGroup(branches, nodes, leaves).scale(scale_factor)

    def question_tag(self, text: str, pos: np.ndarray, color: str = GOLD) -> VGroup:
        dot = Dot(radius=0.03, color=color)
        label = self.label(text, size=18, color=color, weight=MEDIUM)
        return VGroup(dot, label).arrange(RIGHT, buff=0.08).move_to(pos)

    def price_chip(self, text: str, width: float = 1.15) -> VGroup:
        chip = RoundedRectangle(corner_radius=0.2, width=width, height=0.55, color=BLUE, stroke_width=3)
        chip.set_fill("#1D4ED8", opacity=0.3)
        label = self.label(text, size=22, color=INK, weight=MEDIUM).move_to(chip.get_center())
        return VGroup(chip, label)

    def vote_chip(self, text: str, color: str, width: float = 2.0) -> VGroup:
        chip = RoundedRectangle(corner_radius=0.22, width=width, height=0.55, color=color, stroke_width=3)
        chip.set_fill(color, opacity=0.12)
        label = self.label(text, size=20, color=color, weight=MEDIUM).move_to(chip.get_center())
        return VGroup(chip, label)

    def forest_group(self, rows: int = 3, cols: int = 4, scale_factor: float = 0.29, color: str = BLUE) -> VGroup:
        trees = VGroup(*[self.tree_diagram(scale_factor=scale_factor, color=color) for _ in range(rows * cols)])
        trees.arrange_in_grid(rows=rows, cols=cols, buff=(0.4, 0.44))
        return trees

    def reference_card(self, width: float = 6.2) -> VGroup:
        card = RoundedRectangle(corner_radius=0.2, width=width, height=7.0, color=INK, stroke_width=3)
        card.set_fill("#0F172A", opacity=1)
        top_line = Line(
            card.get_top() + DOWN * 0.58 + LEFT * 1.62,
            card.get_top() + DOWN * 0.58 + RIGHT * 1.62,
            color=LIGHT,
            stroke_width=4,
        )
        title = self.label(BOOK_TITLE, size=29, color=INK).set(width=width * 0.84)
        chapter = self.label(CHAPTER_TITLE, size=22, color=BLUE, weight=MEDIUM).set(width=width * 0.8)
        author_1 = self.label("Trevor Hastie", size=19, color=INK, weight=MEDIUM)
        author_2 = self.label("Robert Tibshirani", size=19, color=INK, weight=MEDIUM)
        author_3 = self.label("Jerome Friedman", size=19, color=INK, weight=MEDIUM)
        doi = self.label(PAPER_DOI, size=16, color=MUTED, weight=MEDIUM).set(width=width * 0.76)
        source = self.label(PAPER_SOURCE, size=20, color=TEAL, weight=MEDIUM)
        stack = VGroup(title, chapter, author_1, author_2, author_3, doi, source).arrange(DOWN, buff=0.14)
        stack.move_to(card.get_center() + DOWN * 0.04)
        return VGroup(card, top_line, stack)

    def logo_mark(self) -> VGroup:
        ring = Circle(radius=0.72, color=BLUE, stroke_width=5)
        node_a = Dot(LEFT * 0.32 + UP * 0.16, radius=0.08, color=TEAL)
        node_b = Dot(RIGHT * 0.32 + UP * 0.16, radius=0.08, color=PURPLE)
        node_c = Dot(DOWN * 0.34, radius=0.08, color=GOLD)
        links = VGroup(
            Line(node_a.get_center(), node_b.get_center(), color=BLUE, stroke_width=3),
            Line(node_a.get_center(), node_c.get_center(), color=BLUE, stroke_width=3),
            Line(node_b.get_center(), node_c.get_center(), color=BLUE, stroke_width=3),
        )
        return VGroup(ring, links, node_a, node_b, node_c)

    def construct(self) -> None:
        self.add(self.soft_dots())
        self.camera.frame.scale(0.92).move_to(UP * 0.1)

        # Scene 1
        houses = VGroup(*[self.house_icon(scale_factor=0.72) for _ in range(4)])
        positions = [LEFT * 2.8 + UP * 2.5, RIGHT * 0.2 + UP * 2.7, LEFT * 2.0 + DOWN * 0.5, RIGHT * 1.4 + DOWN * 0.2]
        feature_cards = VGroup(
            self.feature_card(["3 bd", "1800 sf", "12 yr"]),
            self.feature_card(["4 bd", "2400 sf", "5 yr"]),
            self.feature_card(["2 bd", "1400 sf", "25 yr"]),
            self.feature_card(["5 bd", "3100 sf", "3 yr"]),
        )
        for house, card, pos in zip(houses, feature_cards, positions):
            house.move_to(pos)
            card.scale(0.78).next_to(house, DOWN, buff=0.2)
        unknown_house = self.house_icon(scale_factor=1.0).move_to(RIGHT * 0.8 + DOWN * 3.0)
        unknown_q = self.label("?", size=42, color=PURPLE).move_to(unknown_house.get_top() + UP * 0.55)
        self.play(LaggedStart(*[FadeIn(obj, scale=0.85) for obj in houses], lag_ratio=0.1), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(card, shift=UP * 0.08) for card in feature_cards], lag_ratio=0.08), run_time=1.4)
        self.play(FadeIn(unknown_house, scale=0.85), FadeIn(unknown_q, scale=0.9), run_time=0.8)
        self.play(self.camera.frame.animate.scale(0.86).move_to(unknown_house.get_center() + UP * 0.2), run_time=1.6, rate_func=smooth)
        self.wait(0.6)

        # Scene 2
        dataset = self.dataset_panel().move_to(LEFT * 2.9 + UP * 0.55)
        arrow = Arrow(dataset[0].get_right() + RIGHT * 0.2, RIGHT * 0.75 + UP * 0.45, color=LIGHT, stroke_width=6, buff=0.08)
        tree_small = self.tree_diagram(scale_factor=0.68, color=BLUE).move_to(RIGHT * 2.5 + UP * 0.3)
        self.play(
            ReplacementTransform(VGroup(houses, feature_cards, unknown_house, unknown_q), dataset),
            self.camera.frame.animate.scale(1.02).move_to(UP * 0.2),
            run_time=1.4,
        )
        self.play(GrowArrow(arrow), Create(tree_small), run_time=1.2)
        self.play(dataset[3].animate.shift(UP * 0.06), tree_small.animate.shift(DOWN * 0.03), run_time=1.0)
        self.wait(0.7)

        # Scene 3
        big_tree = self.tree_diagram(scale_factor=1.08, color=BLUE).move_to(ORIGIN + UP * 0.25)
        q1 = self.question_tag("> 3 bedrooms?", LEFT * 0.4 + UP * 2.45)
        q2 = self.question_tag("> 2000 sq ft?", LEFT * 2.45 + UP * 0.95, RED)
        q3 = self.question_tag("newer home?", RIGHT * 2.15 + UP * 0.95, TEAL)
        test_house = self.house_icon(scale_factor=0.78).move_to(UP * 2.95)
        leaf_card = RoundedRectangle(corner_radius=0.18, width=2.5, height=1.35, color=TEAL, stroke_width=4)
        leaf_card.set_fill("#083344", opacity=1)
        leaf_title = self.label("Average Price", size=24, color=INK, weight=MEDIUM)
        leaf_price = self.label("$420,000", size=30, color="#67E8F9", weight=BOLD)
        leaf_group = VGroup(leaf_card, VGroup(leaf_title, leaf_price).arrange(DOWN, buff=0.12))
        leaf_group[1].move_to(leaf_card.get_center())
        leaf_group.move_to(RIGHT * 2.4 + DOWN * 2.35)
        path = VMobject().set_points_as_corners([
            test_house.get_center(),
            UP * 1.9,
            LEFT * 1.1 + UP * 0.75,
            LEFT * 0.08 + DOWN * 0.2,
            RIGHT * 1.0 + DOWN * 1.1,
        ])
        self.play(
            ReplacementTransform(VGroup(dataset, arrow, tree_small), big_tree),
            self.camera.frame.animate.scale(0.9).move_to(UP * 0.15),
            run_time=1.4,
        )
        self.play(FadeIn(q1, shift=UP * 0.08), FadeIn(q2, shift=LEFT * 0.08), FadeIn(q3, shift=RIGHT * 0.08), run_time=0.9)
        self.play(FadeIn(test_house, scale=0.85), run_time=0.4)
        self.play(MoveAlongPath(test_house, path), run_time=2.8, rate_func=smooth)
        self.play(FadeIn(leaf_group, shift=UP * 0.08), run_time=0.9)
        self.wait(0.8)

        # Scene 4
        forest = self.forest_group(rows=3, cols=4, scale_factor=0.27, color=BLUE).move_to(UP * 0.55)
        sample_house = self.house_icon(scale_factor=0.66).move_to(LEFT * 4.2 + UP * 2.55)
        price_outputs = VGroup(
            self.price_chip("$410k"),
            self.price_chip("$428k"),
            self.price_chip("$435k"),
            self.price_chip("$417k"),
            self.price_chip("$422k"),
        ).arrange_in_grid(rows=1, cols=5, buff=0.16).scale(0.78).move_to(DOWN * 2.25)
        flow_arrows = VGroup(*[
            Arrow(sample_house.get_right() + RIGHT * 0.08, tree.get_left() + LEFT * 0.05, color=LIGHT, stroke_width=3.5, buff=0.08)
            for tree in forest[:5]
        ])
        self.play(
            ReplacementTransform(VGroup(big_tree, q1, q2, q3, test_house, leaf_group), forest),
            FadeIn(sample_house, scale=0.85),
            self.camera.frame.animate.scale(0.95).move_to(UP * 0.15),
            run_time=1.3,
        )
        self.play(LaggedStart(*[GrowArrow(line) for line in flow_arrows], lag_ratio=0.07), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(price, shift=DOWN * 0.1) for price in price_outputs], lag_ratio=0.08), run_time=1.3)
        self.play(forest.animate.shift(UP * 0.04), sample_house.animate.shift(DOWN * 0.06), run_time=0.9)
        self.wait(0.7)

        # Scene 5
        average_arrow = Arrow(DOWN * 1.5, DOWN * 2.25, color=LIGHT, stroke_width=5, buff=0.05)
        average_card = RoundedRectangle(corner_radius=0.2, width=3.25, height=1.65, color=TEAL, stroke_width=4)
        average_card.set_fill("#083344", opacity=1)
        average_title = self.label("Predicted Price", size=26, color=INK, weight=MEDIUM)
        average_price = self.label("$422,400", size=34, color="#67E8F9", weight=BOLD)
        average_group = VGroup(average_card, VGroup(average_title, average_price).arrange(DOWN, buff=0.14))
        average_group[1].move_to(average_card.get_center())
        average_group.move_to(DOWN * 2.35)
        self.play(*[price.animate.move_to(ORIGIN + DOWN * 0.4 + RIGHT * ((index - 2) * 0.32)) for index, price in enumerate(price_outputs)], run_time=1.2)
        self.play(GrowArrow(average_arrow), run_time=0.6)
        self.play(ReplacementTransform(VGroup(price_outputs, average_arrow), average_group), run_time=1.0)
        self.play(Indicate(average_group, color=TEAL, scale_factor=1.05), run_time=0.7)
        self.wait(0.7)

        # Scene 6
        divider = Line(UP * 4.85, DOWN * 3.45, color=LIGHT, stroke_width=4)
        regression_group = VGroup(
            self.label("Regression", size=24, color=INK, weight=MEDIUM),
            VGroup(self.price_chip("$410k"), self.price_chip("$435k"), self.price_chip("$422k")).arrange(DOWN, buff=0.14),
            self.label("Average", size=20, color=BLUE, weight=MEDIUM),
            self.price_chip("$422k", width=1.35),
        ).arrange(DOWN, buff=0.22).move_to(LEFT * 2.45 + UP * 0.55)
        classification_group = VGroup(
            self.label("Classification", size=24, color=INK, weight=MEDIUM),
            VGroup(
                self.vote_chip("Above $500k", GREEN, 2.2),
                self.vote_chip("Below $500k", RED, 2.2),
                self.vote_chip("Above $500k", GREEN, 2.2),
            ).arrange(DOWN, buff=0.14),
            self.label("Majority Vote", size=20, color=BLUE, weight=MEDIUM),
            self.vote_chip("Above $500k", GREEN, 2.3),
        ).arrange(DOWN, buff=0.22).move_to(RIGHT * 2.45 + UP * 0.55)
        self.play(
            ReplacementTransform(VGroup(forest, sample_house, flow_arrows, average_group), regression_group),
            self.camera.frame.animate.scale(0.94).move_to(LEFT * 0.4 + DOWN * 0.05),
            run_time=1.5,
        )
        self.play(FadeIn(divider), FadeIn(classification_group, shift=RIGHT * 0.15), run_time=1.2)
        self.play(regression_group.animate.shift(UP * 0.03), classification_group.animate.shift(DOWN * 0.03), run_time=1.0)
        self.wait(0.7)

        # Scene 7
        final_card = self.reference_card(width=6.2).move_to(UP * 0.55)
        logo = VGroup(self.logo_mark().scale(0.84), self.label("Explain This Paper", size=28, color=INK)).arrange(DOWN, buff=0.2).move_to(DOWN * 3.45)
        subscribe_button = RoundedRectangle(corner_radius=0.22, width=3.2, height=0.78, color=RED, stroke_width=0)
        subscribe_button.set_fill(RED, opacity=1)
        subscribe_text = self.label("Subscribe", size=26, color=WHITE, weight=BOLD).move_to(subscribe_button.get_center())
        subscribe_group = VGroup(subscribe_button, subscribe_text).move_to(DOWN * 2.15)
        self.play(
            ReplacementTransform(VGroup(divider, regression_group, classification_group), final_card),
            self.camera.frame.animate.scale(0.9).move_to(UP * 0.55),
            run_time=1.4,
        )
        self.play(final_card.animate.scale(1.03), run_time=0.9)
        self.play(final_card.animate.scale(0.7).move_to(UP * 1.15), FadeIn(logo, shift=UP * 0.12), run_time=1.2)
        self.play(FadeIn(subscribe_group, shift=UP * 0.12), run_time=0.9)
        self.play(subscribe_group.animate.scale(1.04), run_time=0.45)
        self.play(subscribe_group.animate.scale(1 / 1.04), run_time=0.35)
        self.wait(5.2)


def build_outputs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)
    generate_narration()
    rebuild_from_existing_audio()
    clear_media_dir()
    print(f"Clean: {PORTRAIT_CLEAN}")
    print(f"Captioned: {PORTRAIT_CAPTIONED}")


def rebuild_from_existing_audio() -> None:
    if not NARRATION_WAV.exists():
        raise SystemExit(f"Missing narration audio: {NARRATION_WAV}")

    for path in [PORTRAIT_RAW, PORTRAIT_CLEAN, PORTRAIT_CAPTIONED]:
        if path.exists():
            path.unlink()
    for path in [OUTPUT_DIR / f"{VIDEO_SLUG}_portrait_fit.mp4", AUDIO_DIR / f"{VIDEO_SLUG}_narration_fit.wav"]:
        if path.exists():
            path.unlink()

    render_scene("RandomForestHousePriceShort", PORTRAIT_RESOLUTION, PORTRAIT_RAW)
    portrait_rendered = find_rendered_output(PORTRAIT_RAW.name)
    fit_video_to_audio(portrait_rendered, NARRATION_WAV, PORTRAIT_RAW)
    mux_audio(PORTRAIT_RAW, NARRATION_WAV, PORTRAIT_CLEAN)
    captions = transcribe_audio_to_captions(NARRATION_WAV)
    write_srt(captions, CAPTIONS_SRT)
    burn_captions(PORTRAIT_CLEAN, PORTRAIT_CAPTIONED, CAPTIONS_SRT, font_size=14)
    if PORTRAIT_RAW.exists():
        PORTRAIT_RAW.unlink()


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--rebuild-from-audio" in sys.argv:
        rebuild_from_existing_audio()
    else:
        print("Usage:")
        print("  .venv/bin/python script/video5_random_forest_classifier_vs_regressor.py --build")
        print("  .venv/bin/python script/video5_random_forest_classifier_vs_regressor.py --rebuild-from-audio")
