#!/usr/bin/env python3
"""Generate experimental demo reels for three language pairs.

Tries the Playwright/Chromium engine first; falls back to the Pillow
experimental renderer with the blocker recorded. Voice: the TTS router is
consulted honestly — with no approved engine installed the video carries
digital silence, is labelled EXPERIMENTAL, and QA fails the voice check.
Nothing here is approved or publishable.
"""
from __future__ import annotations

import json
from pathlib import Path

from audio_master import silent_track, probe_duration
from render import render_html
from render.engine import RenderBlocked, render_video as render_playwright
from render.pillow_fallback import contact_sheet, render_video as render_pillow
from tools.qa_gate import run_qa
from tts_global_router import VoiceBlocked, synthesize
from validators import validate_pack

ROOT = Path(__file__).resolve().parent
EXAMPLES = ["ar_de_quiz.json", "hi_en_quiz.json", "id_ja_quiz.json"]
DURATION = 10.0


def generate(pack_path: Path, out_dir: Path) -> dict:
    pack = validate_pack(json.loads(pack_path.read_text(encoding="utf-8")))
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = pack["id"]
    voice_note, voice_approved = "", False
    wav = out_dir / f"{stem}.wav"
    try:
        synthesize(pack["items"][0]["text"], pack["target_lang"], str(wav))
        voice_approved = True
    except VoiceBlocked as exc:
        voice_note = str(exc)
        silent_track(DURATION, wav)
    duration = max(DURATION, probe_duration(wav))
    mp4 = out_dir / f"{stem}.mp4"
    engine = "playwright-chromium"
    try:
        render_playwright(pack, mp4, duration=duration, audio_wav=wav)
    except RenderBlocked as exc:
        engine = f"pillow-fallback (experimental; chromium blocked: {exc})"
        render_pillow(pack, mp4, duration=duration, audio_wav=wav)
    sheet = contact_sheet(mp4, out_dir / f"{stem}-contact.png")
    qa = run_qa(mp4, pack, html_doc=render_html(pack), voice_approved=voice_approved,
                experimental_render=engine != "playwright-chromium")
    report = {"pack": stem, "pair": f"{pack['source_lang']}->{pack['target_lang']}",
              "engine": engine, "voice_approved": voice_approved,
              "voice_note": voice_note, "mp4": str(mp4), "contact_sheet": sheet,
              "qa": qa}
    (out_dir / f"{stem}-qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


if __name__ == "__main__":
    for name in EXAMPLES:
        result = generate(ROOT / "examples" / name, ROOT / "output")
        print(json.dumps({k: result[k] for k in
                          ("pack", "pair", "engine", "voice_approved")},
                         ensure_ascii=False))
        print(" QA approved:", result["qa"]["approved"],
              "| failed:", [k for k, v in result["qa"]["checks"].items() if not v["pass"]])
