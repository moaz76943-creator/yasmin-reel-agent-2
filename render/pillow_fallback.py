"""Experimental fallback renderer (Pillow + raqm/HarfBuzz shaping).

Used ONLY when Chromium is unavailable, to prove the pipeline end to end.
Output is always labelled experimental and can never pass the approval
gate on its own. Same visual identity: light Frosted Glass, #34B88A.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS = 1080, 1920, 30
ACCENT = (52, 184, 138)
INK = (20, 52, 42)
FONT_DIRS = [Path("/usr/share/fonts/truetype/noto")]


def _font(family: str, size: int) -> ImageFont.FreeTypeFont:
    stem = family.replace(" ", "")
    for directory in FONT_DIRS:
        for suffix in ("-Bold.ttf", "-Regular.ttf", ".ttf"):
            candidate = directory / f"{stem}{suffix}"
            if candidate.exists():
                return ImageFont.truetype(str(candidate), size)
    for fallback in ("NotoSans-Bold.ttf", "NotoSans-Regular.ttf"):
        for directory in FONT_DIRS:
            candidate = directory / fallback
            if candidate.exists():
                return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def _background() -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (238, 250, 244))
    draw = ImageDraw.Draw(img, "RGBA")
    for y in range(HEIGHT):
        t = y / HEIGHT
        draw.line([(0, y), (WIDTH, y)],
                  fill=(int(238 - 10 * t), int(250 - 6 * t), int(244 - 2 * t)))
    draw.ellipse([-320, -320, 480, 480], fill=(185, 236, 214, 130))
    draw.ellipse([700, 1500, 1420, 2220], fill=(216, 243, 230, 130))
    return img


def _wrap(draw, text, font, max_width):
    words, lines, current = text.split(), [], ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _frame(pack: dict, t: float, duration: float, meta: dict) -> Image.Image:
    img = _background()
    draw = ImageDraw.Draw(img, "RGBA")
    item = pack["items"][0]
    brand_font = _font("Noto Sans", 54)
    draw.text((WIDTH / 2, 130), "Deep Focus", font=brand_font, fill=(20, 83, 45),
              anchor="mm")
    # countdown ring (quiz timing: 1s..4s)
    cx, cy, r = WIDTH // 2, 470, 150
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(52, 184, 138, 60), width=26)
    progress = min(max((t - 1.0) / 3.0, 0.0), 1.0)
    draw.arc([cx - r, cy - r, cx + r, cy + r], start=-90,
             end=-90 + 360 * progress, fill=ACCENT, width=26)
    count = str(max(0, 3 - int(max(t - 1.0, 0))))
    draw.text((cx, cy), count, font=_font("Noto Sans", 130), fill=ACCENT, anchor="mm")
    # glass card
    card = [90, 760, WIDTH - 90, 1420]
    draw.rounded_rectangle(card, radius=56, fill=(255, 255, 255, 175),
                           outline=(52, 184, 138, 140), width=3)
    badge = f"{item['level']} · {item['register']}"
    badge_font = _font("Noto Sans", 42)
    bw = draw.textlength(badge, font=badge_font) + 72
    draw.rounded_rectangle([(WIDTH - bw) / 2, 830, (WIDTH + bw) / 2, 910],
                           radius=40, fill=ACCENT)
    draw.text((WIDTH / 2, 870), badge, font=badge_font, fill=(255, 255, 255), anchor="mm")
    target_font = _font(meta["target"]["noto_family"], 96)
    y = 1010
    for line in _wrap(draw, item["text"], target_font, WIDTH - 300):
        draw.text((WIDTH / 2, y), line, font=target_font, fill=INK, anchor="mm",
                  direction="rtl" if meta["target"]["direction"] == "rtl" else "ltr")
        y += 130
    if t >= 4.2:  # reveal translation
        trans_font = _font(meta["source"]["noto_family"], 68)
        for line in _wrap(draw, item["translation"], trans_font, WIDTH - 300):
            draw.text((WIDTH / 2, y + 30), line, font=trans_font, fill=(29, 92, 70),
                      anchor="mm",
                      direction="rtl" if meta["source"]["direction"] == "rtl" else "ltr")
            y += 96
    if t >= duration - 3.0:  # soft CTA, last 3 seconds
        cta_font = _font("Noto Sans", 46)
        cta = "Deep Focus — flashcards, focus timer, 71 interface languages"
        lines = _wrap(draw, cta, cta_font, WIDTH - 240)
        y = HEIGHT - 300
        for line in lines:
            draw.text((WIDTH / 2, y), line, font=cta_font, fill=(20, 83, 45), anchor="mm")
            y += 64
    draw.text((WIDTH / 2, HEIGHT - 110), "EXPERIMENTAL", font=_font("Noto Sans", 36),
              fill=(120, 150, 138), anchor="mm")
    return img


def render_video(pack: dict, out_mp4: str | Path, duration: float = 10.0,
                 audio_wav: str | Path | None = None) -> str:
    import json

    root = Path(__file__).resolve().parent.parent
    doc = json.loads((root / "locales" / "languages_71.json").read_text(encoding="utf-8"))
    by_code = {lang["code"]: lang for lang in doc["languages"]}
    meta = {"source": by_code[pack["source_lang"]], "target": by_code[pack["target_lang"]]}
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
    if audio_wav:
        cmd += ["-i", str(audio_wav), "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-b:a", "160k", "-af", "apad", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for frame in range(int(duration * FPS)):
            img = _frame(pack, frame / FPS, duration, meta)
            proc.stdin.write(img.tobytes())
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg encode failed with code {proc.returncode}")
    return str(out_mp4)


def contact_sheet(mp4: str | Path, out_png: str | Path, tiles: int = 6) -> str:
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(mp4), "-vf",
         f"fps=1,scale=270:480,tile={tiles}x1", "-frames:v", "1", str(out_png)],
        capture_output=True, check=True)
    return str(out_png)
