"""Primary render engine: Playwright (headless Chromium) + FFmpeg.

Chromium's HarfBuzz shaping is the reference path for 71-language cards.
Frames are captured by stepping virtual time through window.__setTime(t),
then piped to FFmpeg. HyperFrames (Apache-2.0, verified) is an approved
alternative engine; it is not bundled here to keep the repo dependency-light.

If the Chromium binary is not installed this raises RenderBlocked with the
exact remedy instead of silently degrading quality.
"""
from __future__ import annotations

import math
import subprocess
from pathlib import Path

from .templates import render_html

WIDTH, HEIGHT, FPS = 1080, 1920, 30


class RenderBlocked(RuntimeError):
    pass


def render_video(pack: dict, out_mp4: str | Path, duration: float = 10.0,
                 audio_wav: str | Path | None = None) -> str:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RenderBlocked("playwright package not installed: pip install playwright") from exc
    html_doc = render_html(pack)
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-"]
    if audio_wav:
        cmd += ["-i", str(audio_wav), "-map", "0:v", "-map", "1:a",
                "-c:a", "aac", "-b:a", "160k", "-af", "apad", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), str(out_mp4)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        with sync_playwright() as pw:
            try:
                browser = pw.chromium.launch()
            except Exception as exc:  # missing browser binary etc.
                raise RenderBlocked(
                    "Chromium binary unavailable; run: python -m playwright install chromium"
                ) from exc
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT})
            page.set_content(html_doc)
            page.evaluate('document.fonts.ready')
            frames = math.ceil(duration * FPS)
            for frame in range(frames):
                page.evaluate(f"window.__setTime({frame / FPS:.3f})")
                shot = page.screenshot(type="png")
                # Decode PNG to raw RGB via ffmpeg-free path: use PIL if present.
                from io import BytesIO

                from PIL import Image
                img = Image.open(BytesIO(shot)).convert("RGB")
                proc.stdin.write(img.tobytes())
            browser.close()
    finally:
        if proc.stdin:
            proc.stdin.close()
        proc.wait()
    if proc.returncode != 0:
        raise RenderBlocked(f"ffmpeg encode failed with code {proc.returncode}")
    return str(out_mp4)
