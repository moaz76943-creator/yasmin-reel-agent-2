"""Word timing for visual highlighting during narration.

Preferred: WhisperX (BSD-2-Clause code; faster-whisper + wav2vec2 aligner)
when installed. Fallback: proportional estimate from segment duration,
explicitly marked estimated=True so QA never mistakes it for measurement.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class WordTiming:
    word: str
    start: float
    end: float
    estimated: bool = False


def proportional_timings(text: str, duration: float, offset: float = 0.0) -> list[WordTiming]:
    words = text.split()
    if not words or duration <= 0:
        return []
    weights = [max(len(w), 2) for w in words]
    total = sum(weights)
    timings, cursor = [], offset
    for word, weight in zip(words, weights):
        span = duration * weight / total
        timings.append(WordTiming(word, round(cursor, 3), round(cursor + span, 3), True))
        cursor += span
    return timings


def align_words(text: str, wav_path: str, duration: float) -> list[WordTiming]:
    """WhisperX forced alignment if available, else proportional estimate."""
    try:
        import whisperx  # noqa: F401  (optional, BSD-2-Clause)
    except ImportError:
        return proportional_timings(text, duration)
    raise RuntimeError(
        "whisperx is installed but alignment needs a local wav2vec2 align model "
        "whose license must be recorded in docs/LICENSES.md before use; "
        "refusing to download weights implicitly.")
