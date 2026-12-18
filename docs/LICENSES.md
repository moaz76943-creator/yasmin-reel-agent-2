# License verification record

Checked 2026-12-18 against upstream sources. UNKNOWN blocks approval.
No weights are installed by this repository; no paid service is used.

| Component | Code | Weights | Training data | Status |
|---|---|---|---|---|
| HyperFrames (heygen-com) | Apache-2.0 | n/a | n/a | Verified; approved alternative engine, not bundled. Some npm sub-packages publish no license field: pin CLI package only. |
| Playwright / Chromium | Apache-2.0 / BSD-style | n/a | n/a | Verified; primary engine. |
| GSAP | Standard "no charge" license (not OSI) | n/a | n/a | Optional CDN only, disabled by default; CSS animation is the default path. |
| Noto fonts | SIL OFL 1.1 | n/a | n/a | Verified. |
| Pillow | HPND (permissive) | n/a | n/a | Verified; experimental fallback only. |
| FFmpeg | LGPL/GPL depending on build | n/a | n/a | System binary; check build flags before redistributing binaries. |
| Qwen3-TTS | Apache-2.0 | Apache-2.0 | UNKNOWN | Blocked until data provenance recorded; 10 languages only. |
| Kokoro-82M | Apache-2.0 | Apache-2.0 | Permissive + synthetic; CC BY credits for some voices | Conditional: avoid GPL espeak-ng G2P path, record per-voice credits. |
| Habibi-TTS | MIT | MSA/EGY/IRQ/MAR/ALG Apache-2.0; Unified/SAU/UAE CC-BY-NC-SA | UNKNOWN | NC checkpoints forbidden; Apache checkpoints blocked until data recorded. |
| Audar-TTS-V1-Flash | Apache-2.0 (repo) | AudarAI Open License v1.0 (custom, non-OSI) | UNKNOWN | Blocked until full custom-license review + data recorded. |
| sherpa-onnx | Apache-2.0 | per model | per model | Runtime only; each model verified separately. |
| Piper (piper1-gpl) | GPL-3.0 | per-voice MODEL_CARD | per voice | DISABLED by owner decision pending review. |
| edge-tts | GPL-3.0 client | external service | external service | DISABLED; external service, zero-spend rule. |
| WhisperX | BSD-2-Clause | Whisper MIT; align/diarize models vary (CC BY 4.0 seen) | UNKNOWN | Aligner optional; model licenses recorded before use. |
| aiogram | MIT | n/a | n/a | Verified; bot code only. |
| Postiz | AGPL-3.0 | n/a | n/a | Self-host only; export payload builder, no auto-publish. |
| Remotion / XTTS-v2 / FLUX.2-dev | restrictive / non-commercial | — | — | Forbidden. |

Rule: a voice is approved only when code + weights + data licenses are all
recorded here per voice (MODEL_CARD) and the owner gate (>80 every section,
independent critique, human listen) passes.
