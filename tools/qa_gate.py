#!/usr/bin/env python3
"""Deep Focus QA gate. A video is APPROVED only if every check passes.

Checks: light-theme luminance (no dark/black), zero written pronunciation
in pack+HTML, font coverage/tofu + overflow (Playwright when available,
otherwise font cmap coverage), ffprobe 1080x1920 + audio, loudness near
-14 LUFS, and a real approved voice track (silence always fails).
Approval additionally requires every section >80 with independent
critique — this gate is necessary, not sufficient.
"""
from __future__ import annotations

import json
from fractions import Fraction
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from validators.content_guard import IPA_CHARS, PHONETIC_NOTATION, validate_pack  # noqa: E402

MIN_LUMINANCE = 0.62  # light theme floor (0..1)
DARK_PIXEL_FRACTION_MAX = 0.02


def frame_luminance(mp4: str | Path) -> tuple[float, float]:
    """(mean luminance, dark-pixel fraction) averaged over sampled frames."""
    from PIL import Image

    proc = subprocess.run(
        ["ffmpeg", "-i", str(mp4), "-vf", "fps=1,scale=135:240",
         "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        capture_output=True)
    raw, size = proc.stdout, 135 * 240 * 3
    frames = [raw[i:i + size] for i in range(0, len(raw) - size + 1, size)]
    if not frames:
        raise RuntimeError("no frames decoded")
    total, dark, count = 0.0, 0, 0
    for frame in frames:
        img = Image.frombytes("RGB", (135, 240), frame).convert("L")
        pixels = list(img.getdata())
        total += sum(pixels) / len(pixels) / 255.0
        dark += sum(1 for p in pixels if p < 40)
        count += len(pixels)
    return total / len(frames), dark / count


def probe(mp4: str | Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams",
                          "-show_format", "-of", "json", str(mp4)],
                         capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def font_coverage(pack: dict) -> list[str]:
    """Tofu check via font cmap when fontTools is available."""
    try:
        from fontTools.ttLib import TTFont
    except ImportError:
        return ["fontTools not installed: tofu coverage UNKNOWN"]
    root = Path(__file__).resolve().parent.parent
    doc = json.loads((root / "locales" / "languages_71.json").read_text(encoding="utf-8"))
    by_code = {lang["code"]: lang for lang in doc["languages"]}
    problems = []
    for item in pack["items"]:
        for field, code in (("text", pack["target_lang"]),
                            ("translation", pack["source_lang"])):
            family = by_code[code]["noto_family"].replace(" ", "")
            candidates = []
            for pattern in (f"{family}-Regular.ttf", f"{family}.ttf",
                            "NotoSansCJK-Regular.ttc", f"{family}-Regular.otf"):
                candidates += list(Path("/usr/share/fonts").rglob(pattern))
            if not candidates:
                problems.append(f"{field}: font {family} not found locally (UNKNOWN)")
                continue
            font_path = candidates[0]
            kwargs = {"fontNumber": 0} if font_path.suffix == ".ttc" else {}
            cmap = TTFont(str(font_path), lazy=True, **kwargs).getBestCmap()
            missing = [ch for ch in item[field] if ord(ch) > 127 and ord(ch) not in cmap]
            if missing:
                problems.append(f"{field}: tofu risk, missing glyphs {missing}")
    return problems


def playwright_layout_check(html_doc: str) -> list[str]:
    """Overflow/tofu via Chromium when the browser binary is available."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return ["playwright not installed: layout check UNKNOWN"]
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.set_content(html_doc)
            page.wait_for_timeout(300)
            overflow = page.evaluate(
                "Array.from(document.querySelectorAll('.glass,.cta,.brand'))"
                ".some(el=>{const r=el.getBoundingClientRect();"
                "return r.left<0||r.right>1080||r.top<0||r.bottom>1920;})")
            browser.close()
        return ["layout overflow outside safe frame"] if overflow else []
    except Exception as exc:
        return [f"Chromium unavailable: layout check UNKNOWN ({type(exc).__name__})"]


def run_qa(mp4: str | Path, pack: dict, html_doc: str | None = None,
           voice_approved: bool = False, *, experimental_render: bool = False) -> dict:
    checks: dict[str, dict] = {}

    def record(name: str, ok: bool, detail: str):
        checks[name] = {"pass": ok, "detail": detail}

    try:
        validate_pack(pack)
        record("content_guard", True, "pack valid, zero written pronunciation")
    except Exception as exc:
        record("content_guard", False, str(exc))
    if html_doc is not None:
        import re as _re
        visible = _re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_doc,
                          flags=_re.S | _re.I)
        visible = _re.sub(r"<[^>]+>", " ", visible)
        bad = bool(IPA_CHARS.search(visible) or PHONETIC_NOTATION.search(visible))
        dark = "#000000" in html_doc or "dark" in html_doc.lower().split("color-scheme")[-1][:20]
        record("html_zero_phonetic", not bad, "IPA/phonetic notation found" if bad else "clean")
        record("html_no_dark_theme", not dark, "dark theme marker" if dark else "light only")
        layout = playwright_layout_check(html_doc)
        record("layout_overflow", not layout, "; ".join(layout) or "within safe frame")
    coverage = font_coverage(pack)
    record("font_tofu", not coverage, "; ".join(coverage) or "glyphs covered")
    info = probe(mp4)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), {})
    audio = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    record("dimensions", (video.get("width"), video.get("height")) == (1080, 1920),
           f"{video.get('width')}x{video.get('height')}")
    try:
        fps = Fraction(video.get("avg_frame_rate", "0"))
    except (ValueError, ZeroDivisionError, TypeError):
        fps = 0
    try:
        duration = float(video.get("duration", 0))
    except (ValueError, TypeError):
        duration = 0
    record("fps_30", fps == 30, str(fps))
    record("minimum_10s", 10 <= duration < float("inf"), str(duration))
    record("production_renderer", not experimental_render, "experimental" if experimental_render else "standard")
    record("audio_present", audio is not None, "audio track" if audio else "no audio stream")
    record("audio_aac", (audio or {}).get("codec_name") == "aac", (audio or {}).get("codec_name", "missing"))
    lum, dark_frac = frame_luminance(mp4)
    record("light_theme", lum >= MIN_LUMINANCE and dark_frac <= DARK_PIXEL_FRACTION_MAX,
           f"mean luminance {lum:.3f}, dark fraction {dark_frac:.4f}")
    if audio is not None:
        from audio_master import measure_loudness
        try:
            measured = float(measure_loudness(mp4)["input_i"])
            record("loudness_-14lufs", abs(measured + 14.0) <= 1.5,
                   f"measured {measured:.2f} LUFS")
        except Exception as exc:
            record("loudness_-14lufs", False, f"measurement failed: {exc}")
    record("approved_voice", voice_approved,
           "approved natural voice" if voice_approved
           else "no approved voice track: experimental only, never publishable")
    approved = all(c["pass"] for c in checks.values())
    return {"approved": approved, "checks": checks}


if __name__ == "__main__":
    pack = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    report = run_qa(sys.argv[1], pack)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["approved"] else 1)
