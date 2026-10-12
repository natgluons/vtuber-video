from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
import re
from functools import lru_cache

import numpy as np
from manim import *


TITLE = "Basic Machine Learning Models and Their Architectures"
VIDEO_SLUG = "video10_basic_learning_models_architecture"

SCRIPT_PATH = Path(__file__).resolve()
SCRIPT_DIR = SCRIPT_PATH.parent
ROOT = SCRIPT_DIR.parent
OUTPUT_DIR = ROOT / "output"
AUDIO_DIR = ROOT / "audio"
MEDIA_DIR = OUTPUT_DIR / "manim_media"

BACKGROUND = BLACK
INK = "#E2E8F0"
MUTED = "#94A3B8"
SLATE = "#334155"
BLUE = "#38BDF8"
TEAL = "#2DD4BF"
GREEN = "#4ADE80"
AMBER = "#F59E0B"
RED = "#F87171"
PINK = "#F472B6"
VIOLET = "#A78BFA"

LANDSCAPE_RESOLUTION = "1920,1080"
LANDSCAPE_RAW = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape_raw.mp4"
LANDSCAPE_CLEAN = OUTPUT_DIR / f"{VIDEO_SLUG}_landscape.mp4"
NARRATION_TEXT = AUDIO_DIR / f"{VIDEO_SLUG}_narration.txt"
NARRATION_AIFF = AUDIO_DIR / f"{VIDEO_SLUG}_narration.aiff"
NARRATION_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_narration.wav"
TEMP_AUDIO_DIR = AUDIO_DIR / f"{VIDEO_SLUG}_segments"
VOICE_NAME = "Samantha"
VOICE_RATE_WPM = "158"
SILENCE_SECONDS = 0.18
LONGFORM_ATEMPO_FILTER = "atempo=0.88"
VOICE_CLONE_MAX_WORDS = 110
SAMPLE_VOICE_REFERENCE = ROOT / "script" / "sample_voice.mpeg"
VOICE_PROMPT_WAV = AUDIO_DIR / f"{VIDEO_SLUG}_voice_prompt.wav"
LOCAL_CHATTERBOX_TURBO = ROOT / "models" / "chatterbox-turbo"

NARRATION_LINES = [
    "Machine learning models can look very different on the inside, but most of them follow one simple pattern. Data goes in, the model transforms that data, and a prediction comes out.",
    "In this video, we will compare several basic learning models by focusing on architecture rather than code. We will look at linear regression, logistic regression, decision trees, random forests, k means clustering, and a basic neural network.",
    "The goal is not to memorize formulas. The goal is to see what kind of structure each model uses to learn from data, and why those structures behave differently.",
    "Start with the full machine learning pipeline. We collect examples, turn them into features, send those features through a model architecture, calculate an output, and compare that output with reality.",
    "When the task is supervised learning, the model receives both inputs and correct answers during training. When the task is unsupervised learning, the model only receives the inputs and must discover structure on its own.",
    "Linear regression is the simplest place to start. Its architecture is almost just a weighted sum.",
    "Each feature gets multiplied by a weight. Then the model adds those weighted features together with a bias term to produce one continuous number.",
    "That is why linear regression feels so transparent. Every input feature pushes the final prediction up or down in a straight line.",
    "If you imagine house price prediction, square footage might add value, age might subtract value, and location quality might add even more. The architecture is shallow, direct, and easy to interpret.",
    "But linear regression only works well when the target is continuous and the relationship is roughly linear. It does not naturally create categories like yes or no.",
    "Logistic regression keeps almost the same front half. It still computes a weighted sum from the input features.",
    "The main architectural difference is the output layer. Instead of leaving the score as any real number, logistic regression passes that score through a sigmoid curve.",
    "That sigmoid squeezes the output into a probability between zero and one. Now the model can answer questions like will a customer churn, will an email be spam, or will a transaction be fraudulent.",
    "So linear regression and logistic regression share a very similar shape. The difference is mostly in what the final node means.",
    "Now switch to decision trees. They use a completely different architecture. Instead of one weighted equation, they build a branching structure of questions.",
    "At each internal node, the model checks one feature threshold. Is age greater than thirty. Is income below fifty thousand. Is the pixel darker than this value.",
    "Every example travels down one path until it reaches a leaf. That leaf stores the prediction, either a class label or an average numeric value.",
    "The strength of the tree architecture is that it naturally handles nonlinear rules. The weakness is that a single tree can become unstable, because small data changes may produce a very different set of branches.",
    "Random forest keeps the tree idea, but changes the overall architecture from one tree to many trees working together.",
    "Each tree sees a slightly different random sample of the training data, and often a random subset of features. This makes the trees less correlated.",
    "During prediction, all trees vote or average their answers. The forest architecture trades interpretability for stability, and often delivers stronger performance than a single tree.",
    "Notice the pattern here. Linear and logistic regression depend on one global equation. Trees depend on conditional routing. Random forests depend on an ensemble of many routed predictors.",
    "Now switch to an unsupervised model. K means clustering has no labels to copy. Its architecture revolves around centroids.",
    "The model starts with a small number of center points. Every data point attaches to the closest center, then each center moves to the mean of its assigned points.",
    "That two step loop repeats again and again. Assign points. Move centroids. Assign points. Move centroids. The architecture is iterative rather than layered.",
    "K means is useful because the visual logic is intuitive. But it assumes clusters are roughly compact, and you must decide the number of clusters in advance.",
    "Finally, consider a basic neural network. Its architecture is layered. Inputs feed into hidden units, hidden units feed into deeper hidden units, and the final layer produces the prediction.",
    "Inside each neuron, the computation still begins as a weighted sum. But after that sum, the network applies a nonlinear activation, which allows the architecture to stack many transformations instead of one.",
    "This is the key leap. A neural network can build intermediate representations. Early layers might detect simple patterns, while later layers combine them into more abstract concepts.",
    "Compared with linear regression, the network is far more flexible. Compared with decision trees, the network usually feels less interpretable. Compared with random forests, it often needs more data and tuning.",
    "So when you compare architectures, ask three questions. How does information flow. Where does nonlinearity enter. And does the model rely on one predictor, many predictors, or iterative refinement.",
    "If information flows through one weighted path, you are usually looking at a regression style model. If information flows through branches, you are looking at a tree style model.",
    "If information flows through repeated centroid updates, you are looking at clustering. If information flows through stacked layers of activations, you are looking at a neural network.",
    "No single architecture is universally best. Simpler models are easier to explain and debug. More complex architectures can capture richer structure, but they introduce more tuning, more variance, or more compute.",
    "That is the real mental model to keep. Machine learning models are different ways of organizing computation around data.",
    "Once you understand the architecture, the training objective and the prediction behavior become much easier to reason about.",
    "Click subscribe to follow Explain This Paper for more AI and machine learning breakdowns.",
]

SECTION_LINE_RANGES = {
    "intro": (1, 3),
    "pipeline": (4, 5),
    "linear": (6, 10),
    "logistic": (11, 14),
    "tree": (15, 18),
    "forest": (19, 22),
    "kmeans": (23, 26),
    "nn": (27, 30),
    "compare": (31, 34),
    "outro": (35, 37),
}
DEFAULT_SECTION_SECONDS_PER_WORD = 0.395
SECTION_TARGET_SECONDS = {
    "intro": 37.68,
    "pipeline": 25.80,
    "linear": 44.52,
    "logistic": 41.00,
    "tree": 39.96,
    "forest": 38.60,
    "kmeans": 39.08,
    "nn": 54.40,
    "compare": 46.60,
    "outro": 15.16,
}


def run(cmd: list[str]) -> None:
    print("+", " ".join(str(part) for part in cmd))
    subprocess.run(cmd, check=True)


def capture(cmd: list[str]) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def ensure_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise SystemExit(f"Missing required tool: {name}")


def split_text_for_voice_clone(blocks: list[str], max_words: int = VOICE_CLONE_MAX_WORDS) -> list[str]:
    chunks: list[str] = []
    current: list[str] = []
    current_words = 0

    for block in blocks:
        sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", block.strip()) if part.strip()]
        for sentence in sentences:
            sentence_words = len(re.findall(r"\b\w+[\w'-]*\b", sentence))
            if current and current_words + sentence_words > max_words:
                chunks.append(" ".join(current))
                current = []
                current_words = 0
            current.append(sentence)
            current_words += sentence_words

    if current:
        chunks.append(" ".join(current))
    return chunks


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


def count_words(text: str) -> int:
    return len(re.findall(r"\b\w+[\w'-]*\b", text))


@lru_cache(maxsize=1)
def narration_seconds_per_word() -> float:
    total_words = sum(count_words(line) for line in NARRATION_LINES)
    if total_words == 0:
        return DEFAULT_SECTION_SECONDS_PER_WORD
    if NARRATION_WAV.exists():
        return media_duration(NARRATION_WAV) / total_words
    return DEFAULT_SECTION_SECONDS_PER_WORD


def section_target_duration(section_key: str) -> float:
    if section_key in SECTION_TARGET_SECONDS:
        return SECTION_TARGET_SECONDS[section_key]
    start, end = SECTION_LINE_RANGES[section_key]
    words = sum(count_words(line) for line in NARRATION_LINES[start - 1:end])
    return words * narration_seconds_per_word()


def generate_narration() -> None:
    ensure_tool("ffmpeg")
    AUDIO_DIR.mkdir(exist_ok=True)
    NARRATION_TEXT.write_text("\n".join(NARRATION_LINES), encoding="utf-8")
    try:
        build_narration_with_chatterbox()
    except Exception as exc:
        print(f"Voice cloning failed, falling back to macOS say: {exc}")
        ensure_tool("say")
        run(["say", "-v", VOICE_NAME, "-r", VOICE_RATE_WPM, " ".join(NARRATION_LINES), "-o", str(NARRATION_AIFF)])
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
    stretch_narration_for_longform()


def stretch_narration_for_longform() -> None:
    stretched_wav = NARRATION_WAV.with_name(f"{NARRATION_WAV.stem}_longform.wav")
    run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(NARRATION_WAV),
            "-filter:a",
            LONGFORM_ATEMPO_FILTER,
            "-ar",
            "48000",
            "-ac",
            "2",
            str(stretched_wav),
        ]
    )
    stretched_wav.replace(NARRATION_WAV)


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

    import librosa
    import numpy as np
    import torch
    import torchaudio as ta
    from chatterbox.models.s3gen import S3GEN_SR
    from chatterbox.models.s3tokenizer import S3_SR
    from chatterbox.models.t3.modules.cond_enc import T3Cond
    from chatterbox.tts_turbo import ChatterboxTurboTTS, Conditionals

    device = "cpu"
    if LOCAL_CHATTERBOX_TURBO.exists():
        model = ChatterboxTurboTTS.from_local(LOCAL_CHATTERBOX_TURBO, device=device)
    else:
        model = ChatterboxTurboTTS.from_pretrained(device=device)

    original_prepare_audio = model.s3gen.tokenizer._prepare_audio

    def prepare_audio_float32(wavs):
        processed = []
        for wav in wavs:
            if isinstance(wav, np.ndarray):
                wav = torch.from_numpy(wav.astype(np.float32, copy=False))
            elif torch.is_tensor(wav):
                wav = wav.to(dtype=torch.float32)
            if wav.dim() == 1:
                wav = wav.unsqueeze(0)
            processed.append(wav)
        return processed

    model.s3gen.tokenizer._prepare_audio = prepare_audio_float32
    model.s3gen.tokenizer._original_prepare_audio = original_prepare_audio

    def prepare_conditionals_float32(self, wav_fpath, exaggeration=0.5, norm_loudness=True):
        s3gen_ref_wav, sample_rate = librosa.load(wav_fpath, sr=S3GEN_SR)
        s3gen_ref_wav = np.asarray(s3gen_ref_wav, dtype=np.float32)

        assert len(s3gen_ref_wav) / sample_rate > 5.0, "Audio prompt must be longer than 5 seconds!"

        if norm_loudness:
            s3gen_ref_wav = np.asarray(self.norm_loudness(s3gen_ref_wav, sample_rate), dtype=np.float32)

        ref_16k_wav = librosa.resample(s3gen_ref_wav, orig_sr=S3GEN_SR, target_sr=S3_SR)
        ref_16k_wav = np.asarray(ref_16k_wav, dtype=np.float32)

        s3gen_ref_wav = s3gen_ref_wav[: self.DEC_COND_LEN]
        s3gen_ref_dict = self.s3gen.embed_ref(s3gen_ref_wav, S3GEN_SR, device=self.device)

        if plen := self.t3.hp.speech_cond_prompt_len:
            s3_tokzr = self.s3gen.tokenizer
            t3_cond_prompt_tokens, _ = s3_tokzr.forward([ref_16k_wav[: self.ENC_COND_LEN]], max_len=plen)
            t3_cond_prompt_tokens = torch.atleast_2d(t3_cond_prompt_tokens).to(self.device)

        ve_embed = torch.from_numpy(self.ve.embeds_from_wavs([ref_16k_wav], sample_rate=S3_SR)).float()
        ve_embed = ve_embed.mean(axis=0, keepdim=True).to(self.device)

        t3_cond = T3Cond(
            speaker_emb=ve_embed,
            cond_prompt_speech_tokens=t3_cond_prompt_tokens,
            emotion_adv=exaggeration * torch.ones(1, 1, 1, dtype=torch.float32),
        ).to(device=self.device)
        self.conds = Conditionals(t3_cond, s3gen_ref_dict)

    model.prepare_conditionals = prepare_conditionals_float32.__get__(model, type(model))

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

    synthesis_chunks = split_text_for_voice_clone(NARRATION_LINES)
    concat_lines: list[str] = []
    for index, line in enumerate(synthesis_chunks):
        wav_path = TEMP_AUDIO_DIR / f"line_{index:02}.wav"
        wav = model.generate(line, audio_prompt_path=str(VOICE_PROMPT_WAV)).detach().cpu()
        ta.save(str(wav_path), wav, model.sr)
        concat_lines.append(f"file '{wav_path.resolve()}'")
        if index < len(synthesis_chunks) - 1:
            concat_lines.append(f"file '{silence_wav.resolve()}'")

    concat_file = TEMP_AUDIO_DIR / "concat.txt"
    concat_file.write_text("\n".join(concat_lines), encoding="utf-8")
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
            "48000",
            "-ac",
            "2",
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
            "volume=2.0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "160k",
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


def render_scene(scene_name: str, resolution: str, output_path: Path, quality: str = "qh") -> None:
    manim_bin = ROOT / ".venv" / "bin" / "manim"
    if not manim_bin.exists():
        raise SystemExit(f"Missing Manim binary: {manim_bin}")

    OUTPUT_DIR.mkdir(exist_ok=True)
    clear_media_dir()
    run(
        [
            str(manim_bin),
            f"-{quality}",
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


class BasicLearningModelsLandscape(MovingCameraScene):
    def setup(self) -> None:
        self.camera.background_color = BACKGROUND

    def label(self, text: str, size: int = 34, color: str = INK, weight=BOLD, slant: str = NORMAL) -> Text:
        return Text(text, font_size=size, color=color, weight=weight, slant=slant)

    def section_title(self, title: str, subtitle: str) -> VGroup:
        head = self.label(title, size=42, color=INK)
        sub = self.label(subtitle, size=22, color=MUTED, weight=MEDIUM)
        stack = VGroup(head, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        stack.to_edge(UP, buff=0.45).to_edge(LEFT, buff=0.6)
        backplate = RoundedRectangle(
            corner_radius=0.16,
            width=stack.width + 0.5,
            height=stack.height + 0.28,
            stroke_width=0,
            fill_color=BACKGROUND,
            fill_opacity=1,
        ).move_to(stack.get_center())
        backplate.align_to(stack, LEFT).shift(LEFT * 0.08)
        backplate.set_z_index(20)
        stack.set_z_index(21)
        return VGroup(backplate, stack)

    def card(self, width: float, height: float, color: str = SLATE, fill: str = "#0F172A") -> RoundedRectangle:
        box = RoundedRectangle(corner_radius=0.18, width=width, height=height, color=color, stroke_width=3)
        box.set_fill(fill, opacity=1)
        return box

    def pipeline_chip(self, text: str, color: str) -> VGroup:
        box = RoundedRectangle(corner_radius=0.18, width=2.2, height=0.9, color=color, stroke_width=3)
        box.set_fill(color, opacity=0.15)
        label = self.label(text, size=24, color=INK, weight=MEDIUM).move_to(box.get_center())
        return VGroup(box, label)

    def feature_token(self, text: str, color: str = BLUE, width: float = 1.85) -> VGroup:
        chip = RoundedRectangle(corner_radius=0.18, width=width, height=0.58, color=color, stroke_width=2.5)
        chip.set_fill(color, opacity=0.12)
        label = self.label(text, size=20, color=INK, weight=MEDIUM).move_to(chip.get_center())
        return VGroup(chip, label)

    def regression_equation(self) -> VGroup:
        eq = MathTex(
            r"\hat{y}=w_1x_1+w_2x_2+w_3x_3+b",
            color=INK,
            font_size=44,
        )
        weights = self.label("weighted sum", size=22, color=BLUE, weight=MEDIUM).next_to(eq, DOWN, buff=0.18)
        return VGroup(eq, weights)

    def sigmoid_curve(self) -> VGroup:
        axes = Axes(
            x_range=[-5, 5, 1],
            y_range=[0, 1.1, 0.2],
            x_length=4.6,
            y_length=2.8,
            axis_config={"color": MUTED, "stroke_width": 2},
            tips=False,
        )
        curve = axes.plot(lambda x: 1 / (1 + np.exp(-x)), color=GREEN, stroke_width=6)
        label = self.label("sigmoid -> probability", size=20, color=GREEN, weight=MEDIUM).next_to(axes, DOWN, buff=0.18)
        return VGroup(axes, curve, label)

    def decision_tree(self, scale_factor: float = 1.0, color: str = BLUE) -> VGroup:
        root = Dot(UP * 1.8, radius=0.08, color=color)
        left = Dot(LEFT * 1.6 + UP * 0.7, radius=0.07, color=color)
        right = Dot(RIGHT * 1.6 + UP * 0.7, radius=0.07, color=color)
        ll = Dot(LEFT * 2.4 + DOWN * 0.45, radius=0.07, color=color)
        lm = Dot(LEFT * 0.7 + DOWN * 0.45, radius=0.07, color=color)
        rm = Dot(RIGHT * 0.7 + DOWN * 0.45, radius=0.07, color=color)
        rr = Dot(RIGHT * 2.4 + DOWN * 0.45, radius=0.07, color=color)
        branches = VGroup(
            Line(root.get_center(), left.get_center(), color=color, stroke_width=5),
            Line(root.get_center(), right.get_center(), color=color, stroke_width=5),
            Line(left.get_center(), ll.get_center(), color=color, stroke_width=5),
            Line(left.get_center(), lm.get_center(), color=color, stroke_width=5),
            Line(right.get_center(), rm.get_center(), color=color, stroke_width=5),
            Line(right.get_center(), rr.get_center(), color=color, stroke_width=5),
        )
        leaves = VGroup(
            Circle(radius=0.28, color=TEAL, stroke_width=4, fill_color="#0F766E", fill_opacity=0.35).move_to(ll.get_center() + DOWN * 0.55),
            Circle(radius=0.28, color=TEAL, stroke_width=4, fill_color="#0F766E", fill_opacity=0.35).move_to(lm.get_center() + DOWN * 0.55),
            Circle(radius=0.28, color=TEAL, stroke_width=4, fill_color="#0F766E", fill_opacity=0.35).move_to(rm.get_center() + DOWN * 0.55),
            Circle(radius=0.28, color=TEAL, stroke_width=4, fill_color="#0F766E", fill_opacity=0.35).move_to(rr.get_center() + DOWN * 0.55),
        )
        return VGroup(branches, VGroup(root, left, right, ll, lm, rm, rr), leaves).scale(scale_factor)

    def forest_group(self) -> VGroup:
        trees = VGroup(*[self.decision_tree(scale_factor=0.34, color=BLUE) for _ in range(6)])
        trees.arrange_in_grid(rows=2, cols=3, buff=(0.45, 0.55))
        return trees

    def cluster_points(self) -> tuple[VGroup, VGroup]:
        centers = [LEFT * 2.8 + UP * 1.0, RIGHT * 0.2 + DOWN * 0.4, RIGHT * 3.1 + UP * 1.2]
        colors = [BLUE, GREEN, PINK]
        points = VGroup()
        centroids = VGroup()
        offsets = [
            [LEFT * 0.5 + UP * 0.2, RIGHT * 0.25 + UP * 0.5, LEFT * 0.1 + DOWN * 0.45, RIGHT * 0.5 + DOWN * 0.2],
            [LEFT * 0.45 + UP * 0.45, RIGHT * 0.4 + UP * 0.05, LEFT * 0.15 + DOWN * 0.35, RIGHT * 0.6 + DOWN * 0.4],
            [LEFT * 0.55 + UP * 0.35, RIGHT * 0.3 + UP * 0.55, LEFT * 0.2 + DOWN * 0.5, RIGHT * 0.55 + DOWN * 0.15],
        ]
        for center, color, bundle in zip(centers, colors, offsets):
            centroids.add(Cross(scale_factor=0.18, stroke_color=AMBER, stroke_width=6).move_to(center))
            for offset in bundle:
                points.add(Dot(center + offset, radius=0.08, color=color))
        return points, centroids

    def neural_network(self) -> tuple[VGroup, VGroup]:
        layer_x = [-3.4, -1.2, 1.2, 3.6]
        layer_sizes = [4, 5, 4, 2]
        layers = []
        connectors = VGroup()
        for x, size in zip(layer_x, layer_sizes):
            nodes = VGroup()
            y_positions = np.linspace(1.8, -1.8, size)
            for y in y_positions:
                node = Circle(radius=0.19, color=VIOLET, stroke_width=3, fill_color="#312E81", fill_opacity=0.55)
                node.move_to(np.array([x, y, 0]))
                nodes.add(node)
            layers.append(nodes)
        for left_layer, right_layer in zip(layers, layers[1:]):
            for left_node in left_layer:
                for right_node in right_layer:
                    connectors.add(Line(left_node.get_center(), right_node.get_center(), color=SLATE, stroke_width=1.3))
        return VGroup(*layers), connectors

    def comparison_table(self) -> VGroup:
        headers = ["Model", "Core structure", "Strength", "Tradeoff"]
        rows = [
            ["Linear", "weighted sum", "simple", "limited shape"],
            ["Logistic", "sum + sigmoid", "probabilities", "linear boundary"],
            ["Tree", "if / else branches", "interpretable", "unstable"],
            ["Forest", "many trees", "robust", "heavier"],
            ["K-means", "centroids", "discover groups", "pick k"],
            ["Neural net", "stacked layers", "flexible", "opaque"],
        ]
        table = VGroup()
        col_x = [-5.7, -2.3, 1.1, 4.1]
        for index, header in enumerate(headers):
            label = self.label(header, size=22, color=BLUE, weight=BOLD).move_to([col_x[index], 2.2, 0])
            table.add(label)
        for row_index, row in enumerate(rows):
            y = 1.45 - row_index * 0.65
            for col_index, value in enumerate(row):
                color = INK if col_index == 0 else MUTED
                weight = BOLD if col_index == 0 else MEDIUM
                cell = self.label(value, size=20, color=color, weight=weight).move_to([col_x[col_index], y, 0])
                table.add(cell)
            line = Line(LEFT * 6.3 + UP * (y - 0.28), RIGHT * 6.3 + UP * (y - 0.28), color=SLATE, stroke_width=1.5)
            table.add(line)
        outer = self.card(13.0, 5.4, color=SLATE, fill="#07111F")
        return VGroup(outer, table)

    def section_hold(self, section_key: str, animation_seconds: float) -> float:
        return max(section_target_duration(section_key) - animation_seconds, 0.0)

    def construct(self) -> None:
        self.camera.frame.scale(0.96).move_to(ORIGIN)

        intro_title = self.label("Basic Learning Models", size=54, color=INK)
        intro_sub = self.label("Architecture first, formulas second", size=28, color=MUTED, weight=MEDIUM)
        intro = VGroup(intro_title, intro_sub).arrange(DOWN, buff=0.22)
        chips = VGroup(
            self.feature_token("Linear", BLUE, 1.6),
            self.feature_token("Logistic", GREEN, 1.8),
            self.feature_token("Trees", AMBER, 1.5),
            self.feature_token("Forest", TEAL, 1.6),
            self.feature_token("K-means", PINK, 1.8),
            self.feature_token("Neural net", VIOLET, 2.0),
        ).arrange(RIGHT, buff=0.18).scale(0.9).next_to(intro, DOWN, buff=0.45)
        intro_animation = 1.4 + 1.8
        self.play(FadeIn(intro, shift=UP * 0.18), run_time=1.4)
        self.play(LaggedStart(*[FadeIn(chip, scale=0.85) for chip in chips], lag_ratio=0.08), run_time=1.8)
        self.wait(self.section_hold("intro", intro_animation))

        pipeline_title = self.section_title("One Common Pipeline", "inputs -> transform -> output -> feedback")
        pipeline = VGroup(
            self.pipeline_chip("Data", BLUE),
            self.pipeline_chip("Features", TEAL),
            self.pipeline_chip("Model", AMBER),
            self.pipeline_chip("Prediction", GREEN),
            self.pipeline_chip("Compare", PINK),
        ).arrange(RIGHT, buff=0.34).move_to(UP * 0.3)
        arrows = VGroup(*[
            Arrow(pipeline[i].get_right(), pipeline[i + 1].get_left(), color=MUTED, stroke_width=4, buff=0.12)
            for i in range(len(pipeline) - 1)
        ])
        supervised = self.card(5.0, 1.55, color=BLUE).move_to(LEFT * 3.3 + DOWN * 2.2)
        unsupervised = self.card(5.0, 1.55, color=TEAL).move_to(RIGHT * 3.3 + DOWN * 2.2)
        sup_text = VGroup(
            self.label("Supervised", size=26, color=BLUE),
            self.label("inputs + answers", size=20, color=MUTED, weight=MEDIUM),
        ).arrange(DOWN, buff=0.08).move_to(supervised.get_center())
        unsup_text = VGroup(
            self.label("Unsupervised", size=26, color=TEAL),
            self.label("inputs only", size=20, color=MUTED, weight=MEDIUM),
        ).arrange(DOWN, buff=0.08).move_to(unsupervised.get_center())
        pipeline_animation = 1.1 + 2.2 + 1.4 + 1.3
        self.play(FadeOut(intro), FadeOut(chips), FadeIn(pipeline_title), run_time=1.1)
        self.play(LaggedStart(*[DrawBorderThenFill(chip) for chip in pipeline], lag_ratio=0.1), run_time=2.2)
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in arrows], lag_ratio=0.05), run_time=1.4)
        self.play(FadeIn(supervised, shift=UP * 0.1), FadeIn(unsupervised, shift=UP * 0.1), FadeIn(sup_text), FadeIn(unsup_text), run_time=1.3)
        self.wait(self.section_hold("pipeline", pipeline_animation))

        linear_title = self.section_title("Linear Regression", "one weighted path to one number")
        feature_stack = VGroup(
            self.feature_token("size", BLUE),
            self.feature_token("age", BLUE),
            self.feature_token("location", BLUE, 2.0),
        ).arrange(DOWN, buff=0.22).move_to(LEFT * 5.0 + UP * 0.2)
        regression_box = self.card(4.4, 2.1, color=AMBER).move_to(ORIGIN + UP * 0.2)
        regression_text = self.label("weighted sum", size=30, color=AMBER).move_to(regression_box.get_center())
        output_chip = self.feature_token("price = $420k", GREEN, 2.4).move_to(RIGHT * 4.8 + UP * 0.2)
        linear_note = self.feature_token("continuous output", TEAL, 2.9).move_to(RIGHT * 4.8 + DOWN * 1.25)
        linear_limit_note = self.feature_token("not yes / no", RED, 2.35).move_to(linear_note.get_center())
        left_arrows = VGroup(*[
            Arrow(token.get_right(), regression_box.get_left(), color=MUTED, stroke_width=4, buff=0.15)
            for token in feature_stack
        ])
        right_arrow = Arrow(regression_box.get_right(), output_chip.get_left(), color=MUTED, stroke_width=5, buff=0.15)
        equation = self.regression_equation().scale(0.92).move_to(DOWN * 2.2)
        linear_animation = 1.0 + 1.5 + 1.0 + 1.0 + 1.5
        linear_detail_animation = 1.0 + 0.9
        linear_hold_total = self.section_hold("linear", linear_animation + linear_detail_animation)
        linear_hold_a = min(17.0, linear_hold_total)
        linear_hold_b = min(10.0, max(linear_hold_total - linear_hold_a, 0.0))
        linear_hold_c = max(linear_hold_total - linear_hold_a - linear_hold_b, 0.0)
        self.play(
            FadeOut(pipeline_title),
            FadeOut(pipeline),
            FadeOut(arrows),
            FadeOut(supervised),
            FadeOut(unsupervised),
            FadeOut(sup_text),
            FadeOut(unsup_text),
            FadeIn(linear_title),
            run_time=1.0,
        )
        self.play(FadeIn(feature_stack, shift=RIGHT * 0.15), DrawBorderThenFill(regression_box), FadeIn(regression_text), run_time=1.5)
        self.play(LaggedStart(*[GrowArrow(arrow) for arrow in left_arrows], lag_ratio=0.08), run_time=1.0)
        self.play(GrowArrow(right_arrow), FadeIn(output_chip, shift=LEFT * 0.1), run_time=1.0)
        self.play(Write(equation[0]), FadeIn(equation[1], shift=UP * 0.08), run_time=1.5)
        self.wait(linear_hold_a)
        self.play(Indicate(feature_stack[0], color=BLUE), Indicate(output_chip, color=GREEN), FadeIn(linear_note, shift=UP * 0.08), run_time=1.0)
        self.wait(linear_hold_b)
        self.play(Transform(linear_note, linear_limit_note), run_time=0.9)
        self.wait(linear_hold_c)

        logistic_title = self.section_title("Logistic Regression", "same front half, different output node")
        sigmoid = self.sigmoid_curve().move_to(RIGHT * 4.45 + DOWN * 0.2)
        probability_chip = self.feature_token("0.87 spam", GREEN, 2.1).move_to(RIGHT * 4.4 + UP * 1.92)
        sigmoid_arrow = Arrow(regression_box.get_right(), sigmoid[0].get_left(), color=MUTED, stroke_width=4, buff=0.15)
        prob_arrow = Arrow(sigmoid[0].get_top(), probability_chip.get_bottom(), color=MUTED, stroke_width=4, buff=0.12)
        threshold_line = DashedLine(
            sigmoid[0].c2p(-5, 0.5),
            sigmoid[0].c2p(5, 0.5),
            color=RED,
            dash_length=0.12,
            stroke_width=2.5,
        )
        threshold_label = self.label("0.5 threshold", size=20, color=RED, weight=MEDIUM).next_to(sigmoid[0], RIGHT, buff=0.28).shift(DOWN * 0.25)
        shared_note = self.feature_token("same weighted sum", BLUE, 2.9).move_to(DOWN * 2.2 + RIGHT * 3.95)
        logistic_animation = 1.0 + 1.6 + 0.9
        logistic_detail_animation = 1.0 + 0.9
        logistic_hold_total = self.section_hold("logistic", logistic_animation + logistic_detail_animation)
        logistic_hold_a = min(14.5, logistic_hold_total)
        logistic_hold_b = min(10.5, max(logistic_hold_total - logistic_hold_a, 0.0))
        logistic_hold_c = max(logistic_hold_total - logistic_hold_a - logistic_hold_b, 0.0)
        self.play(
            FadeOut(linear_title),
            FadeOut(output_chip),
            FadeOut(linear_note),
            FadeOut(right_arrow),
            FadeIn(logistic_title),
            regression_text.animate.become(self.label("linear score", size=30, color=AMBER).move_to(regression_box.get_center())),
            run_time=1.0,
        )
        self.play(GrowArrow(sigmoid_arrow), Create(sigmoid[0]), Create(sigmoid[1]), FadeIn(sigmoid[2]), run_time=1.6)
        self.play(GrowArrow(prob_arrow), FadeIn(probability_chip, shift=DOWN * 0.08), run_time=0.9)
        self.wait(logistic_hold_a)
        self.play(Create(threshold_line), FadeIn(threshold_label, shift=LEFT * 0.08), run_time=1.0)
        self.wait(logistic_hold_b)
        self.play(FadeIn(shared_note, shift=UP * 0.08), run_time=0.9)
        self.wait(logistic_hold_c)

        tree_title = self.section_title("Decision Tree", "route examples through feature questions")
        tree = self.decision_tree(scale_factor=1.05).move_to(ORIGIN + DOWN * 0.1)
        q1 = self.feature_token("income > 50k?", AMBER, 2.3).move_to(UP * 2.18)
        q2 = self.feature_token("age > 30?", RED, 2.0).move_to(LEFT * 3.2 + UP * 0.82)
        q3 = self.feature_token("score < 620?", TEAL, 2.3).move_to(RIGHT * 3.2 + UP * 0.82)
        sample = Dot(UP * 3.2 + LEFT * 0.2, radius=0.12, color=INK)
        path = VMobject().set_points_as_corners([
            sample.get_center(),
            UP * 2.0 + LEFT * 0.05,
            LEFT * 1.4 + UP * 0.9,
            LEFT * 0.55 + DOWN * 0.4,
            LEFT * 0.6 + DOWN * 1.05,
        ])
        leaf = self.feature_token("approve", GREEN, 1.8).move_to(LEFT * 0.55 + DOWN * 2.2)
        tree_animation = 0.55 + 1.55 + 0.35 + 2.25 + 0.8
        self.play(
            FadeOut(logistic_title),
            FadeOut(sigmoid),
            FadeOut(probability_chip),
            FadeOut(prob_arrow),
            FadeOut(sigmoid_arrow),
            FadeOut(threshold_line),
            FadeOut(threshold_label),
            FadeOut(shared_note),
            FadeOut(equation),
            FadeOut(feature_stack),
            FadeOut(left_arrows),
            FadeOut(regression_box),
            FadeOut(regression_text),
            FadeIn(tree_title),
            run_time=0.55,
        )
        self.play(Create(tree), FadeIn(q1), FadeIn(q2), FadeIn(q3), run_time=1.55)
        self.play(FadeIn(sample), run_time=0.35)
        self.play(MoveAlongPath(sample, path), run_time=2.25, rate_func=smooth)
        self.play(FadeIn(leaf, shift=UP * 0.08), run_time=0.8)
        self.wait(self.section_hold("tree", tree_animation))

        forest_title = self.section_title("Random Forest", "many trees vote together")
        forest = self.forest_group().move_to(LEFT * 1.3 + UP * 0.35)
        vote_box = self.card(3.2, 3.9, color=TEAL).move_to(RIGHT * 4.7 + UP * 0.2)
        vote_title = self.label("Votes", size=28, color=TEAL).move_to(vote_box.get_top() + DOWN * 0.45)
        votes = VGroup(
            self.feature_token("approve", GREEN, 1.8),
            self.feature_token("approve", GREEN, 1.8),
            self.feature_token("reject", RED, 1.8),
            self.feature_token("approve", GREEN, 1.8),
        ).arrange(DOWN, buff=0.18).move_to(vote_box.get_center() + DOWN * 0.2)
        forest_arrow = Arrow(forest.get_right(), vote_box.get_left(), color=MUTED, stroke_width=5, buff=0.25)
        majority = self.feature_token("majority: approve", TEAL, 2.8).move_to(DOWN * 2.8 + RIGHT * 3.9)
        forest_animation = 1.0 + 2.0 + 1.5 + 0.8
        self.play(
            FadeOut(tree_title),
            FadeOut(tree),
            FadeOut(q1),
            FadeOut(q2),
            FadeOut(q3),
            FadeOut(sample),
            FadeOut(leaf),
            FadeIn(forest_title),
            run_time=1.0,
        )
        self.play(LaggedStart(*[Create(tree_part) for tree_part in forest], lag_ratio=0.12), run_time=2.0)
        self.play(GrowArrow(forest_arrow), DrawBorderThenFill(vote_box), FadeIn(vote_title), FadeIn(votes), run_time=1.5)
        self.play(FadeIn(majority, shift=UP * 0.08), run_time=0.8)
        self.wait(self.section_hold("forest", forest_animation))

        kmeans_title = self.section_title("K-Means Clustering", "assign points, move centroids, repeat")
        points, centroids = self.cluster_points()
        points.move_to(ORIGIN + DOWN * 0.2)
        centroids.move_to(ORIGIN + DOWN * 0.2)
        step_1 = self.feature_token("1. assign nearest centroid", BLUE, 3.3).move_to(LEFT * 3.6 + DOWN * 2.8)
        step_2 = self.feature_token("2. move to mean", PINK, 2.6).move_to(RIGHT * 3.4 + DOWN * 2.8)
        moved_centroids = centroids.copy()
        for centroid, delta in zip(moved_centroids, [RIGHT * 0.18 + DOWN * 0.1, LEFT * 0.12 + UP * 0.12, DOWN * 0.18 + LEFT * 0.05]):
            centroid.shift(delta)
        kmeans_animation = 1.0 + 1.2 + 0.7 + 1.4 + 0.8
        self.play(
            FadeOut(forest_title),
            FadeOut(forest),
            FadeOut(vote_box),
            FadeOut(vote_title),
            FadeOut(votes),
            FadeOut(forest_arrow),
            FadeOut(majority),
            FadeIn(kmeans_title),
            run_time=1.0,
        )
        self.play(FadeIn(points, lag_ratio=0.02), FadeIn(centroids), run_time=1.2)
        self.play(FadeIn(step_1, shift=UP * 0.08), run_time=0.7)
        self.play(ReplacementTransform(centroids, moved_centroids), FadeIn(step_2, shift=UP * 0.08), run_time=1.4)
        self.play(moved_centroids.animate.shift(LEFT * 0.02), points.animate.shift(RIGHT * 0.02), run_time=0.8)
        self.wait(self.section_hold("kmeans", kmeans_animation))

        nn_title = self.section_title("Basic Neural Network", "stacked layers with nonlinear activations")
        layers, connectors = self.neural_network()
        layers.move_to(ORIGIN + DOWN * 0.15)
        connectors.move_to(ORIGIN + DOWN * 0.15)
        input_label = self.label("inputs", size=24, color=BLUE).move_to(LEFT * 5.0 + UP * 2.18)
        hidden_label = self.label("hidden layers", size=24, color=VIOLET).move_to(ORIGIN + UP * 2.18)
        output_label = self.label("output", size=24, color=GREEN).move_to(RIGHT * 5.0 + UP * 2.18)
        activations = VGroup(
            self.feature_token("weighted sum", AMBER, 2.4),
            self.feature_token("activation", GREEN, 2.0),
            self.feature_token("new representation", VIOLET, 2.9),
        ).arrange(RIGHT, buff=0.25).scale(0.86).move_to(DOWN * 2.85)
        pulse = VGroup(*[node.copy().set_fill(BLUE, opacity=0.8).set_stroke(BLUE, width=4) for node in layers[0][:2]])
        nn_animation = 1.0 + 2.1 + 1.0 + 1.4 + 0.9
        self.play(
            FadeOut(kmeans_title),
            FadeOut(points),
            FadeOut(moved_centroids),
            FadeOut(step_1),
            FadeOut(step_2),
            FadeIn(nn_title),
            run_time=1.0,
        )
        self.play(Create(connectors), FadeIn(layers), FadeIn(input_label), FadeIn(hidden_label), FadeIn(output_label), run_time=2.1)
        self.play(FadeIn(activations, shift=UP * 0.08), run_time=1.0)
        self.play(Indicate(layers[0], color=BLUE), Indicate(layers[1], color=VIOLET), Indicate(layers[-1], color=GREEN), run_time=1.4)
        self.play(FadeIn(pulse), FadeOut(pulse), run_time=0.9)
        self.wait(self.section_hold("nn", nn_animation))

        compare_title = self.section_title("How The Architectures Differ", "flow pattern matters more than jargon")
        table = self.comparison_table().move_to(ORIGIN + DOWN * 0.2)
        prompt = self.label("Ask: path, branch, centroid loop, or layered transformation?", size=24, color=AMBER, weight=MEDIUM).move_to(DOWN * 3.15)
        compare_animation = 1.0 + 1.8 + 0.7
        self.play(
            FadeOut(nn_title),
            FadeOut(connectors),
            FadeOut(layers),
            FadeOut(input_label),
            FadeOut(hidden_label),
            FadeOut(output_label),
            FadeOut(activations),
            FadeIn(compare_title),
            run_time=1.0,
        )
        self.play(DrawBorderThenFill(table[0]), FadeIn(table[1]), run_time=1.8)
        self.play(FadeIn(prompt, shift=UP * 0.08), run_time=0.7)
        self.wait(self.section_hold("compare", compare_animation))

        outro_title = self.section_title("Takeaway", "architectures are different ways to organize computation")
        takeaway = VGroup(
            self.feature_token("single equation", BLUE, 2.4),
            self.feature_token("branching rules", AMBER, 2.4),
            self.feature_token("ensemble votes", TEAL, 2.4),
            self.feature_token("centroid loops", PINK, 2.4),
            self.feature_token("stacked layers", VIOLET, 2.4),
        ).arrange(RIGHT, buff=0.22).scale(0.94).move_to(UP * 0.55)
        final_line = self.label("Understand the structure first. The rest becomes easier.", size=32, color=INK).move_to(DOWN * 1.1)
        cta = self.label("Click subscribe to follow Explain This Paper for more AI and machine learning breakdowns", size=24, color=MUTED, weight=MEDIUM).move_to(DOWN * 2.35)
        subscribe_button = RoundedRectangle(corner_radius=0.22, width=3.4, height=0.82, color=RED, stroke_width=0)
        subscribe_button.set_fill(RED, opacity=1)
        subscribe_text = self.label("Subscribe", size=28, color=WHITE, weight=BOLD).move_to(subscribe_button.get_center())
        subscribe_group = VGroup(subscribe_button, subscribe_text).move_to(DOWN * 3.05)
        outro_animation = 1.0 + 1.6 + 1.1 + 0.9 + 0.35 + 0.25
        self.play(
            FadeOut(compare_title),
            FadeOut(table),
            FadeOut(prompt),
            FadeIn(outro_title),
            run_time=1.0,
        )
        self.play(LaggedStart(*[FadeIn(token, shift=UP * 0.08) for token in takeaway], lag_ratio=0.08), run_time=1.6)
        self.play(FadeIn(final_line, shift=UP * 0.08), FadeIn(cta, shift=UP * 0.08), run_time=1.1)
        self.play(FadeIn(subscribe_group, shift=UP * 0.12), run_time=0.9)
        self.play(subscribe_group.animate.scale(1.04), run_time=0.35)
        self.play(subscribe_group.animate.scale(1 / 1.04), run_time=0.25)
        self.wait(self.section_hold("outro", outro_animation))


def rebuild_from_existing_audio() -> None:
    if not NARRATION_WAV.exists():
        raise SystemExit(f"Missing narration audio: {NARRATION_WAV}")

    for path in [LANDSCAPE_RAW, LANDSCAPE_CLEAN]:
        if path.exists():
            path.unlink()

    render_scene("BasicLearningModelsLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW)
    rendered = find_rendered_output(LANDSCAPE_RAW.name)
    fit_video_to_audio(rendered, NARRATION_WAV, LANDSCAPE_RAW)
    mux_audio(LANDSCAPE_RAW, NARRATION_WAV, LANDSCAPE_CLEAN)
    if LANDSCAPE_RAW.exists():
        LANDSCAPE_RAW.unlink()


def build_outputs() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    AUDIO_DIR.mkdir(exist_ok=True)
    generate_narration()
    rebuild_from_existing_audio()
    clear_media_dir()
    print(f"Landscape clean: {LANDSCAPE_CLEAN}")


if __name__ == "__main__":
    if "--build" in sys.argv:
        build_outputs()
    elif "--rebuild-from-audio" in sys.argv:
        rebuild_from_existing_audio()
    elif "--render-preview" in sys.argv:
        render_scene("BasicLearningModelsLandscape", LANDSCAPE_RESOLUTION, LANDSCAPE_RAW, quality="ql")
    else:
        print("Usage:")
        print("  .venv/bin/python script/video10_basic_learning_models_architecture.py --build")
        print("  .venv/bin/python script/video10_basic_learning_models_architecture.py --rebuild-from-audio")
        print("  .venv/bin/python script/video10_basic_learning_models_architecture.py --render-preview")
