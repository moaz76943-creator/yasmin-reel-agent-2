"""Multi-engine TTS router with fail-closed licensing.

Owner decisions encoded here (they override any other spec):
- Zero spend: paid or unknown-cost engines are rejected outright.
- Piper and edge-tts are DISABLED by default (ENABLE_PIPER / ENABLE_EDGE_TTS)
  pending an explicit owner decision; SFX likewise (ENABLE_SFX).
- No voice is approved until code + weights + training-data licenses are
  verified per voice (MODEL_CARD) and recorded in docs/LICENSES.md.
- Synthesis never fakes audio: if no approved engine is installed and
  enabled for the language, VoiceBlocked is raised with the exact reason.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field


class VoiceBlocked(RuntimeError):
    pass


@dataclass(frozen=True)
class Engine:
    name: str
    languages: frozenset[str]
    code_license: str
    weights_license: str
    data_license: str  # "UNKNOWN" blocks approval
    cost: str = "free-local"
    env_flag: str | None = None  # if set, engine needs env_flag=1
    notes: str = ""

    @property
    def license_verified(self) -> bool:
        return "UNKNOWN" not in (self.code_license, self.weights_license, self.data_license)

    @property
    def enabled(self) -> bool:
        if self.cost != "free-local":
            return False
        if self.env_flag and os.environ.get(self.env_flag) != "1":
            return False
        return True


QWEN_LANGS = frozenset({"zh", "en", "ja", "ko", "de", "fr", "ru", "pt", "es", "it"})
KOKORO_LANGS = frozenset({"en", "es", "fr", "hi", "it", "ja", "pt", "zh"})

ENGINES: tuple[Engine, ...] = (
    Engine("habibi-tts-msa", frozenset({"ar"}), "MIT", "Apache-2.0 (MSA/EGY/IRQ/MAR/ALG only)",
           "UNKNOWN", notes="Unified/SAU/UAE checkpoints are CC-BY-NC-SA: forbidden. "
           "Only Apache-2.0 specialized checkpoints may ever be used."),
    Engine("audar-tts-v1-flash", frozenset({"ar", "en"}), "Apache-2.0",
           "AudarAI Open License v1.0 (custom, not OSI)", "UNKNOWN",
           notes="Custom license text must be reviewed in full before approval."),
    Engine("qwen3-tts", QWEN_LANGS, "Apache-2.0", "Apache-2.0", "UNKNOWN",
           notes="10 languages only; weights 0.6B/1.7B not installed by default."),
    Engine("kokoro-82m", KOKORO_LANGS, "Apache-2.0", "Apache-2.0",
           "permissive+synthetic (CC BY credits for some voices)",
           notes="GPL espeak-ng G2P dependency must be avoided or isolated; "
           "per-voice credits recorded before approval."),
    Engine("sherpa-onnx", frozenset(), "Apache-2.0", "per-model", "per-model",
           notes="Runtime only; every model carries its own license to verify."),
    Engine("piper", frozenset(), "GPL-3.0 (piper1-gpl)", "per-voice MODEL_CARD",
           "per-voice", env_flag="ENABLE_PIPER",
           notes="DISABLED by default by owner decision (A5 ban) pending review."),
    Engine("edge-tts", frozenset(), "GPL-3.0 client", "external service",
           "external service", cost="external-service", env_flag="ENABLE_EDGE_TTS",
           notes="External service: never enabled by default, zero-spend rule."),
)


@dataclass
class VoicePlan:
    lang: str
    engine: Engine | None
    blocked_reasons: list[str] = field(default_factory=list)

    @property
    def approved(self) -> bool:
        return self.engine is not None and not self.blocked_reasons


def plan_voice(lang: str) -> VoicePlan:
    """Pick the best candidate engine for a language, or explain the block."""
    reasons: list[str] = []
    for engine in ENGINES:
        if lang not in engine.languages:
            continue
        if not engine.enabled:
            reasons.append(f"{engine.name}: disabled (flag/cost gate)")
            continue
        if not engine.license_verified:
            reasons.append(f"{engine.name}: license not fully verified "
                           f"(code={engine.code_license}, weights={engine.weights_license}, "
                           f"data={engine.data_license})")
            continue
        return VoicePlan(lang=lang, engine=engine)
    if not reasons:
        reasons.append(f"no registered engine covers '{lang}' yet")
    return VoicePlan(lang=lang, engine=None, blocked_reasons=reasons)


def synthesize(text: str, lang: str, out_wav: str, speed: float = 1.0) -> str:
    """Synthesize speech or raise VoiceBlocked. Never returns fake audio."""
    plan = plan_voice(lang)
    if not plan.approved:
        raise VoiceBlocked(f"voice for '{lang}' blocked: " + "; ".join(plan.blocked_reasons))
    raise VoiceBlocked(
        f"engine '{plan.engine.name}' is license-verified but its adapter/weights "
        "are not installed in this environment; install locally, record the "
        "MODEL_CARD in docs/LICENSES.md, then implement the adapter call here.")
