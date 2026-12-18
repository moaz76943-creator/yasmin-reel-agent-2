# yasmin-reel-agent-2

Open-source reel production factory led by Yasmin: complete 40-58s reels,
each built with a different excellent open-source tool, harsh independent
critique, and a delivery gate above 80 for every section.

Rules: zero paid tools, layered license checks, Arabic simplified Fusha and
independent English, male voice only, no music or added SFX, no secrets in
this public repository.

## Deep Focus language-reel factory

Short vertical reels (9:16, 1080x1920) that teach languages and market the
Deep Focus app (`com.deepfocus.study`), for any source→target pair across
the 71-language registry in `locales/languages_71.json`.

### Visual identity (non-negotiable)

- Light Futuristic UI only: frosted luminous glass cards, accent `#34B88A`,
  bright soft backgrounds. Dark/black themes are banned in every template.
- Zero written pronunciation: no phonetic text, no IPA, no transliteration
  or romanization anywhere. Pronunciation is spoken only: natural speed
  1.0x, then 0.78x reinforcement, with visual word highlighting.
- Zero background music. Nature/UI sounds only if ever enabled by the owner
  (SFX are disabled by default; see decisions below).
- Backgrounds: clean nature/study imagery, no embedded text, no collage,
  no people, no animals. Family-safe content only.

### Owner decisions that override any conflicting spec

1. Zero spend, absolute: any paid or unknown-cost model/tool/service is
   rejected. `edge-tts` is an external service and is never enabled by
   default.
2. Hebrew, Syriac and Amazigh are permanently excluded from language
   plans. RTL in the registry is Arabic, Persian and Urdu only.
3. The only store claim is **"71 interface languages"** — never "train in
   71 languages", and no FSRS claim until verified in the published build.
   The soft CTA is worded accordingly.
4. Piper and SFX were banned by earlier generalized rules: both are
   **disabled by default** (`ENABLE_PIPER=0`, `ENABLE_SFX=0`) pending an
   explicit owner decision. No voice model is approved before code +
   weights + training-data licenses are verified per voice (MODEL_CARD)
   and recorded in `docs/LICENSES.md`.
5. No auto-publishing, no external messaging, no account linking. The
   Telegram review bot and Postiz export are code only, driven by
   environment variables, and every send is an explicit owner action.
6. Cleanliness filters: zero religious/immoral/alcohol/gambling/music/
   singing/romance/politics/superstition content; zero people/animals/
   embedded text in backgrounds; zero romanization/IPA.
7. Approval gate: no video is "approved" before every section scores
   above 80 with evidence and independent critique. Experimental output
   is labelled experimental and is never publishable.

### Architecture

- `locales/` — 71-language registry (direction, script) + Noto font map.
- `schemas/lesson_pack.schema.json` — data contract for lesson packs.
- `validators/content_guard.py` — fail-closed rejection of written
  pronunciation, banned terms, excluded languages, overlong card text.
- `tts_global_router.py` — per-language engine routing with license gates
  (Habibi-TTS, Audar-TTS, Qwen3-TTS, Kokoro-82M, sherpa-onnx; Piper and
  edge-tts present but disabled). Never fakes audio: blocked voices raise
  `VoiceBlocked` with the exact reason.
- `aligner.py` — WhisperX word timing when available; proportional
  estimate explicitly marked estimated otherwise.
- `audio_master.py` — FFmpeg loudnorm to -14 LUFS, 0.78x slow replay,
  segment concat. No music is ever added.
- `render/templates.py` — five light Frosted-Glass HTML templates:
  quiz (3-second countdown), register comparison, listening shadowing,
  daily 3 sentences, common-mistake fix; soft CTA in the last 3 seconds.
- `render/engine.py` — Playwright (headless Chromium) + FFmpeg primary
  engine; HyperFrames (Apache-2.0, verified) is an approved alternative.
- `render/pillow_fallback.py` — experimental Pillow+raqm renderer used
  only when Chromium is unavailable; output is labelled experimental.
- `tools/qa_gate.py` — luminance/no-dark check, zero-phonetic scan,
  font/tofu + overflow checks, ffprobe 1080x1920 + audio, -14 LUFS,
  approved-voice requirement, contact sheet.
- `bots/telegram_review_bot.py` — `/generate ar de A1 3` review flow with
  approve / Postiz / reject buttons (aiogram, MIT).
- `bots/postiz_export.py` — optional Postiz (AGPL-3.0, self-host) payload.
- `secret_scan.py` — automatic pre-commit secret scanner; this is a
  PUBLIC repository: no keys, tokens, passwords, `.env`, emails or
  private data in code, comments, commits or logs. Environment variables
  only; `.env.example` holds empty placeholders.

### Run

```bash
pip install -r requirements.txt
python -m playwright install chromium   # primary render engine
python3 secret_scan.py                  # must be clean before any push
python3 -m pytest tests/ -q
python3 generate_demo.py                # 3 experimental demos -> output/
```

Demo pairs: Arabic→German, Hindi→English, Indonesian→Japanese. Until an
approved voice engine is installed and license-verified, demos carry
silence, are labelled EXPERIMENTAL, and fail the QA voice check by design.
