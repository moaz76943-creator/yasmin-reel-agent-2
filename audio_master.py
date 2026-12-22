"""Audio mastering with FFmpeg: -14 LUFS loudnorm, slow replay, concat.

No background music ever. SFX are disabled by default (ENABLE_SFX) per
owner decision; this module adds none.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

TARGET_LUFS = -14.0
SLOW_SPEED = 0.78


def _run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=True)


def probe_duration(path: str | Path) -> float:
    out = _run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "json", str(path)]).stdout
    return float(json.loads(out)["format"]["duration"])


def measure_loudness(path: str | Path) -> dict:
    """Return measured integrated loudness stats via loudnorm analysis pass."""
    proc = subprocess.run(
        ["ffmpeg", "-i", str(path), "-af",
         f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11:print_format=json",
         "-f", "null", "-"], capture_output=True, text=True)
    text = proc.stderr
    start, end = text.rfind("{"), text.rfind("}")
    if start < 0 or end < 0:
        raise RuntimeError("loudnorm measurement failed")
    return json.loads(text[start:end + 1])


def normalize_loudness(src: str | Path, dst: str | Path) -> dict:
    """Two-pass loudnorm to -14 LUFS. Returns post-master measurement."""
    m = measure_loudness(src)
    filt = (f"loudnorm=I={TARGET_LUFS}:TP=-1.5:LRA=11"
            f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
            f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
            f":offset={m['target_offset']}:linear=true")
    _run(["ffmpeg", "-y", "-i", str(src), "-af", filt, "-ar", "48000", str(dst)])
    return measure_loudness(dst)


def slow_replay(src: str | Path, dst: str | Path, speed: float = SLOW_SPEED) -> str:
    """Pitch-preserving slow copy for the 0.78x reinforcement replay."""
    if not 0.5 <= speed <= 1.0:
        raise ValueError("speed must be within [0.5, 1.0]")
    _run(["ffmpeg", "-y", "-i", str(src), "-af", f"atempo={speed}", str(dst)])
    return str(dst)


def concat_segments(segments: list[str | Path], dst: str | Path,
                    gap_seconds: float = 0.35) -> str:
    """Concatenate narration segments with clean silence gaps (no music/SFX)."""
    if not segments:
        raise ValueError("no segments to concat")
    if not math.isfinite(gap_seconds) or gap_seconds < 0:
        raise ValueError("gap_seconds must be finite and nonnegative")
    gap_samples = round(48000 * gap_seconds)
    inputs: list[str] = []
    filters: list[str] = []
    for i, seg in enumerate(segments):
        inputs += ["-i", str(seg)]
        pad = f",apad=pad_len={gap_samples}" if gap_samples and i+1 < len(segments) else ""
        filters.append(f"[{i}:a]aresample=48000,asetpts=PTS-STARTPTS{pad}[a{i}]")
    labels = "".join(f"[a{i}]" for i in range(len(segments)))
    filters.append(f"{labels}concat=n={len(segments)}:v=0:a=1[out]")
    _run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters),
          "-map", "[out]", str(dst)])
    return str(dst)


def silent_track(duration: float, dst: str | Path) -> str:
    """Digital silence placeholder. EXPERIMENTAL ONLY: QA must fail voice."""
    _run(["ffmpeg", "-y", "-f", "lavfi", "-i",
          "anullsrc=channel_layout=stereo:sample_rate=48000",
          "-t", f"{duration:.3f}", str(dst)])
    return str(dst)
