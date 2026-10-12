from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
SCRIPT_DIR = ROOT / "script"
JSON_PATH = SCRIPT_DIR / "video11.json"
TEMP_RENDER_JSON = SCRIPT_DIR / "video11_render.json"

VIDEO_SLUG = "video11_getting_into_ai_engineering"
# All four outcomes live together in output/<slug>/
OUTPUT_DIR = ROOT / "output" / VIDEO_SLUG
OUTPUT_CLEAN = OUTPUT_DIR / f"{VIDEO_SLUG}_clean.mp4"
OUTPUT_CAPTIONED = OUTPUT_DIR / f"{VIDEO_SLUG}_captioned.mp4"
OUTPUT_SRT = OUTPUT_DIR / f"{VIDEO_SLUG}.srt"
OUTPUT_AUDIO = OUTPUT_DIR / f"{VIDEO_SLUG}_audio.wav"
# Regenerable audio scratch (gitignored, recreated on each build)
NARRATION_WAV = ROOT / "audio" / f"{VIDEO_SLUG}_narration.wav"
VOICE_PROMPT_WAV = ROOT / "audio" / f"{VIDEO_SLUG}_voice_prompt.wav"
SEGMENT_DIR = ROOT / "audio" / "json_segments" / VIDEO_SLUG
CAPTIONS_SRT = ROOT / "audio" / f"{VIDEO_SLUG}.srt"  # intermediate; copied to OUTPUT_SRT
LOCAL_CHATTERBOX_TURBO = ROOT / "models" / "chatterbox-turbo"
SAMPLE_VOICE_REFERENCE = ROOT / "script" / "sample_voice.mpeg"
SILENCE_SECONDS = 0.14
CAPTION_MARGIN_V = 44
CAPTION_MIN_WORDS = 2
CAPTION_MAX_WORDS = 8
CAPTION_GAP_SECONDS = 0.05
CAPTION_AVOID_ENDINGS = {
    "a", "an", "and", "at", "by", "for", "from", "in", "into", "is", "it", "of", "on", "or", "the", "to", "while", "with",
}
CAPTION_AVOID_STARTS = {
    "and", "at", "because", "but", "if", "in", "it", "of", "or", "that", "the", "to", "while", "with",
}


def run(cmd: list[str]) -> None:
    print("+", " ".join(str(part) for part in cmd))
    subprocess.run(cmd, check=True)


def capture(cmd: list[str]) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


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
    srt_path.write_text("\n".join(lines), encoding="utf-8")


def normalize_caption_text(text: str) -> str:
    text = re.sub(r"\s+([,.;:!?])", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def script_words(lines: list[str]) -> list[str]:
    return re.findall(r"\S+", " ".join(lines))


def clean_word(word: str) -> str:
    return re.sub(r"^[^\w]+|[^\w]+$", "", word).lower()


def should_force_break(chunk: list[tuple[float, float, str]]) -> bool:
    if len(chunk) < CAPTION_MAX_WORDS:
        return False
    return clean_word(chunk[-1][2]) not in CAPTION_AVOID_ENDINGS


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


def align_words_to_script(words: list[tuple[float, float, str]], lines: list[str]) -> list[tuple[float, float, str]]:
    aligned: list[tuple[float, float, str]] = []
    source_words = script_words(lines)
    count = min(len(words), len(source_words))
    for index in range(count):
        start, end, _ = words[index]
        aligned.append((start, end, source_words[index]))
    if len(source_words) > count and aligned:
        start, end, last = aligned[-1]
        aligned[-1] = (start, end, f"{last} " + " ".join(source_words[count:]))
    return aligned or words


def phrase_segments(words: list[tuple[float, float, str]], lines: list[str]) -> list[tuple[float, float, str]]:
    aligned = align_words_to_script(words, lines)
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

            if chunk_size >= max(3, CAPTION_MIN_WORDS) and current.rstrip().endswith(",") and next_word not in CAPTION_AVOID_STARTS:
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
        if word[2].rstrip().endswith((".", "?", "!", ";", ":")):
            flush_sentence(sentence)
            sentence = []

    if sentence:
        flush_sentence(sentence)

    return segments


def transcribe_audio_to_captions(audio_path: Path, lines: list[str]) -> list[tuple[float, float, str]]:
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
        return phrase_segments(words, lines)

    fallback: list[tuple[float, float, str]] = []
    for segment in result.get("segments", []):
        text = normalize_caption_text(str(segment["text"]))
        if text:
            fallback.append((float(segment["start"]), float(segment["end"]), split_caption_lines(text)))
    return fallback


def prepare_reference_audio() -> None:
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


def parse_srt(srt_path: Path) -> list[tuple[float, float, str]]:
    blocks = re.split(r"\n\s*\n", srt_path.read_text(encoding="utf-8").strip())
    cues: list[tuple[float, float, str]] = []
    time_re = re.compile(
        r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})"
    )

    def to_seconds(h: str, m: str, s: str, ms: str) -> float:
        return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0

    for block in blocks:
        lines = [line for line in block.splitlines() if line.strip() != ""]
        if len(lines) < 2:
            continue
        match = time_re.search(lines[1])
        if not match:
            continue
        start = to_seconds(*match.group(1, 2, 3, 4))
        end = to_seconds(*match.group(5, 6, 7, 8))
        text = "\n".join(line.strip() for line in lines[2:]).strip()
        if text:
            cues.append((start, end, text))
    return cues


def render_caption_png(text: str, out_path: Path, width: int, height: int) -> None:
    from PIL import Image, ImageDraw, ImageFont

    font_path = "/System/Library/Fonts/Supplemental/Arial.ttf"
    font_size = 52
    font = ImageFont.truetype(font_path, font_size)
    margin_side = 90
    max_text_width = width - 2 * margin_side

    def wrap(font_obj, line: str) -> list[str]:
        words = line.split()
        rows: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if font_obj.getlength(candidate) <= max_text_width or not current:
                current = candidate
            else:
                rows.append(current)
                current = word
        if current:
            rows.append(current)
        return rows

    # Support explicit line breaks from the SRT (\n) plus auto-wrap.
    rows: list[str] = []
    for raw_line in text.split("\n"):
        rows.extend(wrap(font, raw_line))

    line_height = font_size + 16
    block_height = line_height * len(rows)
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    bottom_margin = CAPTION_MARGIN_V * 3
    y = height - bottom_margin - block_height
    outline = 4
    for row in rows:
        row_width = font.getlength(row)
        x = (width - row_width) / 2
        for dx in range(-outline, outline + 1):
            for dy in range(-outline, outline + 1):
                if dx == 0 and dy == 0:
                    continue
                draw.text((x + dx, y + dy), row, font=font, fill=(0, 0, 0, 255))
        draw.text((x, y), row, font=font, fill=(255, 255, 255, 255))
        y += line_height

    img.save(out_path)


def burn_captions(video_input: Path, output_path: Path, subtitle_path: Path, font_size: int = 16) -> None:
    # This ffmpeg build has no libass subtitles/drawtext filter, so burn captions
    # by exporting each SRT cue as a transparent PNG and overlaying them by time.
    cues = parse_srt(subtitle_path)
    if not cues:
        shutil.copy2(video_input, output_path)
        return

    cap_dir = subtitle_path.parent / f"{subtitle_path.stem}_caption_pngs"
    if cap_dir.exists():
        shutil.rmtree(cap_dir)
    cap_dir.mkdir(parents=True, exist_ok=True)

    inputs: list[str] = ["-i", str(video_input)]
    filter_parts: list[str] = []
    prev = "[0:v]"
    for index, (start, end, text) in enumerate(cues, start=1):
        png = cap_dir / f"cue_{index:03}.png"
        render_caption_png(text, png, 1080, 1920)
        inputs += ["-i", str(png)]
        enable = f"between(t\\,{start:.3f}\\,{end:.3f})"
        out = f"[v{index}]"
        filter_parts.append(f"{prev}[{index}:v]overlay=0:0:enable='{enable}'{out}")
        prev = out
    filter_complex = ";".join(filter_parts)

    subprocess.run(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            filter_complex,
            "-map",
            prev,
            "-map",
            "0:a?",
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            "21",
            "-c:a",
            "copy",
            str(output_path),
        ],
        check=True,
    )


def load_storyboard() -> dict:
    data = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    ending = "Click subscribe to follow Explain This Paper for more simple AI and machine learning breakdowns."
    final_text = (
        "If you'd like to explore this further, read more at explainthispaper.dev. "
        "The full guide is linked in the description. "
        + ending
    )
    data["subscribe_cta"] = {
        "enabled": True,
        "text": ending,
        "button_label": "Subscribe",
        "extra_duration": 0.0,
    }
    data["output_py"] = f"{VIDEO_SLUG}.py"
    data["output_video"] = f"../output/{VIDEO_SLUG}/{VIDEO_SLUG}_clean.mp4"
    data["output_clean"] = f"output/{VIDEO_SLUG}/{VIDEO_SLUG}_clean.mp4"
    data["output_captioned"] = f"output/{VIDEO_SLUG}/{VIDEO_SLUG}_captioned.mp4"
    final_segment = data["voiceover"][-1]
    final_segment["text"] = final_text
    final_segment["visuals"] = [
        {
            "type": "reference_card",
            "show_subscribe": True,
            "subscribe_button_label": "Subscribe",
            "subscribe_text": ending,
            "subscribe_cue_seconds": 7.6,
        }
    ]
    return data


def build_audio_assets(data: dict) -> None:
    import torchaudio as ta
    from chatterbox.tts_turbo import ChatterboxTurboTTS

    prepare_reference_audio()
    if SEGMENT_DIR.exists():
        shutil.rmtree(SEGMENT_DIR)
    SEGMENT_DIR.mkdir(parents=True, exist_ok=True)

    device = "cpu"
    if LOCAL_CHATTERBOX_TURBO.exists():
        model = ChatterboxTurboTTS.from_local(LOCAL_CHATTERBOX_TURBO, device=device)
    else:
        model = ChatterboxTurboTTS.from_pretrained(device=device)

    all_concat_lines: list[str] = []
    for index, segment in enumerate(data["voiceover"], start=1):
        segment_text = segment["text"]
        parts_dir = SEGMENT_DIR / f"segment_{index:02}_parts"
        parts_dir.mkdir(parents=True, exist_ok=True)
        silence_wav = parts_dir / "silence.wav"
        line_wav = parts_dir / "line_00.wav"
        segment_wav = SEGMENT_DIR / f"segment_{index:02}.wav"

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
        wav = model.generate(segment_text, audio_prompt_path=str(VOICE_PROMPT_WAV)).detach().cpu()
        ta.save(str(line_wav), wav, model.sr)

        concat_file = parts_dir / "concat.txt"
        concat_file.write_text(f"file '{line_wav.resolve()}'\n", encoding="utf-8")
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
                str(segment_wav),
            ]
        )

        segment["audio_file"] = str(segment_wav.resolve())
        segment["duration"] = round(media_duration(segment_wav), 2)
        all_concat_lines.append(f"file '{segment_wav.resolve()}'")
        if index < len(data["voiceover"]):
            all_concat_lines.append(f"file '{silence_wav.resolve()}'")

    narration_concat = SEGMENT_DIR / "narration_concat.txt"
    narration_concat.write_text("\n".join(all_concat_lines), encoding="utf-8")
    run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(narration_concat),
            "-ar",
            "24000",
            "-ac",
            "1",
            "-c:a",
            "pcm_s16le",
            str(NARRATION_WAV),
        ]
    )
    data["audio_file"] = str(NARRATION_WAV.resolve())


def render_clean_video(data: dict) -> None:
    render_data = json.loads(json.dumps(data))
    render_data["caption_style"]["enabled"] = False
    TEMP_RENDER_JSON.write_text(json.dumps(render_data, indent=2, ensure_ascii=False), encoding="utf-8")
    run([str(ROOT / ".venv" / "bin" / "python"), str(SCRIPT_DIR / "generate_manim_from_json.py"), str(TEMP_RENDER_JSON)])


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    data = load_storyboard()
    build_audio_assets(data)
    JSON_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    lines = [segment["text"] for segment in data["voiceover"]]
    captions = transcribe_audio_to_captions(NARRATION_WAV, lines)
    write_srt(captions, CAPTIONS_SRT)

    render_clean_video(data)
    burn_captions(OUTPUT_CLEAN, OUTPUT_CAPTIONED, CAPTIONS_SRT)

    # Collect the four standard outcomes into the per-video output folder.
    shutil.copy2(CAPTIONS_SRT, OUTPUT_SRT)
    shutil.copy2(NARRATION_WAV, OUTPUT_AUDIO)

    print(f"Captioned: {OUTPUT_CAPTIONED}")
    print(f"Clean: {OUTPUT_CLEAN}")
    print(f"Subtitles: {OUTPUT_SRT}")
    print(f"Audio: {OUTPUT_AUDIO}")


if __name__ == "__main__":
    main()
