#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Iterable

from faster_whisper import WhisperModel


VIDEO_EXTENSIONS = {
    ".mp4",
    ".mov",
    ".mkv",
    ".avi",
    ".webm",
    ".m4v",
    ".mp3",
    ".wav",
    ".aac",
    ".flac",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Accurate subtitle transcription for video/audio files."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the input video or audio file.",
    )
    parser.add_argument(
        "--output_dir",
        default="outputs",
        help="Directory to store transcript outputs.",
    )
    parser.add_argument(
        "--model",
        default="large-v3",
        help="Whisper model name. Recommended: large-v3",
    )
    parser.add_argument(
        "--language",
        default=None,
        help="Language code such as id, en, ja. Leave empty for auto-detect.",
    )
    parser.add_argument(
        "--beam_size",
        type=int,
        default=5,
        help="Beam size for decoding. Higher can improve accuracy but is slower.",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=8,
        help="Batch size for batched inference.",
    )
    parser.add_argument(
        "--compute_type",
        default=None,
        help="Override compute type. Default: float16 on GPU, int8 on CPU.",
    )
    parser.add_argument(
        "--device",
        default=None,
        help="Override device. Default: cuda if available, otherwise cpu.",
    )
    parser.add_argument(
        "--no_vad",
        action="store_true",
        help="Disable voice activity detection.",
    )
    parser.add_argument(
        "--task",
        default="transcribe",
        choices=["transcribe", "translate"],
        help="Use transcribe for same-language subtitles or translate to English.",
    )
    return parser.parse_args()


def detect_device() -> str:
    return "cuda" if shutil.which("nvidia-smi") else "cpu"


def default_compute_type(device: str) -> str:
    return "float16" if device == "cuda" else "int8"


def ensure_supported_input(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {path}")
    if path.suffix.lower() not in VIDEO_EXTENSIONS:
        raise ValueError(
            f"Unsupported file extension: {path.suffix}. "
            f"Expected one of: {', '.join(sorted(VIDEO_EXTENSIONS))}"
        )


def format_timestamp(seconds: float, always_include_hours: bool = False, decimal_marker: str = ",") -> str:
    if seconds is None:
        seconds = 0.0
    milliseconds = round(seconds * 1000.0)

    hours = milliseconds // 3_600_000
    milliseconds -= hours * 3_600_000
    minutes = milliseconds // 60_000
    milliseconds -= minutes * 60_000
    secs = milliseconds // 1_000
    milliseconds -= secs * 1_000

    hours_marker = f"{hours:02d}:" if always_include_hours or hours > 0 else ""
    return f"{hours_marker}{minutes:02d}:{secs:02d}{decimal_marker}{milliseconds:03d}"


def write_txt(segments: Iterable, output_path: Path) -> None:
    lines = [segment.text.strip() for segment in segments if segment.text.strip()]
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_srt(segments: Iterable, output_path: Path) -> None:
    blocks = []
    for index, segment in enumerate(segments, start=1):
        text = segment.text.strip()
        if not text:
            continue
        start = format_timestamp(segment.start, always_include_hours=True, decimal_marker=",")
        end = format_timestamp(segment.end, always_include_hours=True, decimal_marker=",")
        blocks.append(f"{index}\n{start} --> {end}\n{text}\n")
    output_path.write_text("\n".join(blocks).strip() + "\n", encoding="utf-8")


def write_vtt(segments: Iterable, output_path: Path) -> None:
    blocks = ["WEBVTT\n"]
    for segment in segments:
        text = segment.text.strip()
        if not text:
            continue
        start = format_timestamp(segment.start, always_include_hours=True, decimal_marker=".")
        end = format_timestamp(segment.end, always_include_hours=True, decimal_marker=".")
        blocks.append(f"{start} --> {end}\n{text}\n")
    output_path.write_text("\n".join(blocks).strip() + "\n", encoding="utf-8")


def write_json(segments: Iterable, info, output_path: Path) -> None:
    data = {
        "language": info.language,
        "language_probability": info.language_probability,
        "duration": info.duration,
        "duration_after_vad": getattr(info, "duration_after_vad", None),
        "segments": [],
    }
    for segment in segments:
        data["segments"].append(
            {
                "id": segment.id,
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
                "words": [
                    {
                        "start": word.start,
                        "end": word.end,
                        "word": word.word,
                        "probability": word.probability,
                    }
                    for word in (segment.words or [])
                ],
            }
        )
    output_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    args = parse_args()

    input_path = Path(args.input).expanduser().resolve()
    ensure_supported_input(input_path)

    output_dir = Path(args.output_dir).expanduser().resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    device = args.device or detect_device()
    compute_type = args.compute_type or default_compute_type(device)

    print(f"Loading model: {args.model}")
    print(f"Device: {device} | Compute type: {compute_type}")

    model = WhisperModel(args.model, device=device, compute_type=compute_type)
    segments_iter, info = model.transcribe(
        str(input_path),
        language=args.language,
        task=args.task,
        beam_size=args.beam_size,
        best_of=max(args.beam_size, 5),
        patience=1.2,
        length_penalty=1.0,
        temperature=0.0,
        condition_on_previous_text=True,
        vad_filter=not args.no_vad,
        vad_parameters={"min_silence_duration_ms": 500},
        word_timestamps=True,
        batch_size=args.batch_size,
    )
    segments = list(segments_iter)

    stem = input_path.stem
    txt_path = output_dir / f"{stem}.txt"
    srt_path = output_dir / f"{stem}.srt"
    vtt_path = output_dir / f"{stem}.vtt"
    json_path = output_dir / f"{stem}.json"

    write_txt(segments, txt_path)
    write_srt(segments, srt_path)
    write_vtt(segments, vtt_path)
    write_json(segments, info, json_path)

    print("\nDone.")
    print(f"Detected language: {info.language} ({info.language_probability:.3f})")
    print(f"Source: {input_path}")
    print(f"Outputs:")
    print(f"  - {txt_path}")
    print(f"  - {srt_path}")
    print(f"  - {vtt_path}")
    print(f"  - {json_path}")


if __name__ == "__main__":
    main()
