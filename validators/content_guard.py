"""Strict content validation for lesson packs.

Rejects written pronunciation (phonetic/IPA/transliteration), forbidden
languages, non-family-safe terms, and overlong card text. Fail-closed:
anything unrecognised is rejected, never silently passed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FORBIDDEN_LANGS = {"he", "iw", "syr", "ber", "zgh", "amz"}  # owner decision, permanent
FORBIDDEN_FIELDS = {"phonetic", "phonetics", "ipa", "transliteration", "romanization",
                    "romanisation", "pronunciation_text", "pinyin", "romaji"}
# IPA / phonetic symbol ranges and slash-or-bracket phonetic notation.
IPA_CHARS = re.compile(r"[\u0250-\u02AF\u02B0-\u02FF\u1D00-\u1D7F]")
PHONETIC_NOTATION = re.compile(r"(?:/[^/\s]{2,}/|\[[^\]\s]{2,}\])")
MAX_TEXT = 90
LEVEL_RE = re.compile(r"^(A1|A2|B1|B2|C1|C2|JLPT-N[1-5]|HSK[1-6]|TOPIK[1-6])$")
TEMPLATES = {"quiz", "register", "shadowing", "daily3", "mistake"}
REGISTERS = {"formal", "informal", "neutral"}

# Family-safe filter: religion, alcohol, gambling, romance, politics,
# superstition, smoking, drugs, profanity. Whole-word, case-insensitive.
BANNED_TERMS = {
    "beer", "wine", "whisky", "whiskey", "vodka", "alcohol", "casino", "gambling",
    "lottery", "betting", "cigarette", "tobacco", "smoking", "cannabis", "cocaine",
    "horoscope", "astrology", "tarot", "witchcraft", "dating", "girlfriend",
    "boyfriend", "kiss", "sexy", "church", "mosque", "temple", "priest", "imam",
    "rabbi", "prayer", "election", "president", "parliament",
    "خمر", "كحول", "قمار", "تدخين", "سيجارة", "مخدرات", "تنجيم", "سحر",
    "مواعدة", "حبيبتي", "حبيبي", "صلاة", "مسجد", "كنيسة",
}


class ContentRejected(ValueError):
    """Raised with every violation found, not just the first."""


def load_languages() -> dict[str, dict]:
    doc = json.loads((ROOT / "locales" / "languages_71.json").read_text(encoding="utf-8"))
    return {lang["code"]: lang for lang in doc["languages"]}


def _scan_forbidden_fields(node, path: str, errors: list[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).lower() in FORBIDDEN_FIELDS:
                errors.append(f"{path}.{key}: written-pronunciation field is forbidden")
            _scan_forbidden_fields(value, f"{path}.{key}", errors)
    elif isinstance(node, list):
        for i, value in enumerate(node):
            _scan_forbidden_fields(value, f"{path}[{i}]", errors)


def _check_text(value, path: str, errors: list[str]) -> None:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{path}: must be non-empty text")
        return
    if len(value) > MAX_TEXT:
        errors.append(f"{path}: {len(value)} chars exceeds card limit {MAX_TEXT}")
    if IPA_CHARS.search(value):
        errors.append(f"{path}: IPA/phonetic symbols are forbidden")
    if PHONETIC_NOTATION.search(value):
        errors.append(f"{path}: slash/bracket phonetic notation is forbidden")
    words = {w.strip(".,!?;:\"'()").lower() for w in value.split()}
    hit = words & BANNED_TERMS
    if hit:
        errors.append(f"{path}: banned term(s): {', '.join(sorted(hit))}")


def validate_pack(pack: dict) -> dict:
    """Return the pack unchanged if valid; raise ContentRejected otherwise."""
    errors: list[str] = []
    if not isinstance(pack, dict):
        raise ContentRejected("pack must be an object")
    _scan_forbidden_fields(pack, "pack", errors)
    languages = load_languages()
    for field in ("source_lang", "target_lang"):
        code = pack.get(field)
        if code in FORBIDDEN_LANGS:
            errors.append(f"{field}: language '{code}' is permanently excluded")
        elif code not in languages:
            errors.append(f"{field}: '{code}' is not in the 71-language registry")
    if pack.get("source_lang") == pack.get("target_lang"):
        errors.append("source_lang and target_lang must differ")
    if pack.get("template") not in TEMPLATES:
        errors.append(f"template: must be one of {sorted(TEMPLATES)}")
    items = pack.get("items")
    if not isinstance(items, list) or not 1 <= len(items) <= 3:
        errors.append("items: must contain 1-3 items")
        items = items if isinstance(items, list) else []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            errors.append(f"items[{i}]: must be an object")
            continue
        _check_text(item.get("text"), f"items[{i}].text", errors)
        _check_text(item.get("translation"), f"items[{i}].translation", errors)
        if item.get("wrong_text") is not None:
            _check_text(item["wrong_text"], f"items[{i}].wrong_text", errors)
        if not LEVEL_RE.match(str(item.get("level", ""))):
            errors.append(f"items[{i}].level: invalid level '{item.get('level')}'")
        if item.get("register") not in REGISTERS:
            errors.append(f"items[{i}].register: must be formal/informal/neutral")
    if errors:
        raise ContentRejected("; ".join(errors))
    return pack
