import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bots.telegram_review_bot import parse_generate  # noqa: E402
from render import TEMPLATES, render_html  # noqa: E402
from secret_scan import scan_text  # noqa: E402
from tts_global_router import VoiceBlocked, plan_voice, synthesize  # noqa: E402
from validators import ContentRejected, validate_pack  # noqa: E402

GOOD = {"id": "ar-de-001", "source_lang": "ar", "target_lang": "de",
        "template": "quiz",
        "items": [{"text": "Guten Morgen!", "translation": "صباح الخير!",
                   "level": "A1", "register": "informal"}]}


def test_languages_registry():
    doc = json.loads((ROOT / "locales/languages_71.json").read_text(encoding="utf-8"))
    langs = doc["languages"]
    assert len(langs) == 71
    codes = {lang["code"] for lang in langs}
    assert not codes & {"he", "iw", "syr", "ber", "zgh"}
    assert {lang["code"] for lang in langs if lang["direction"] == "rtl"} == {"ar", "fa", "ur"}
    assert all(lang["noto_family"] for lang in langs)


def test_good_pack_passes():
    assert validate_pack(dict(GOOD))["id"] == "ar-de-001"


@pytest.mark.parametrize("mutate", [
    lambda p: p["items"][0].update(phonetic="goo-ten"),
    lambda p: p["items"][0].update(ipa="/x/"),
    lambda p: p["items"][0].update(text="Guten Morgen /ˈɡuːtn̩/"),
    lambda p: p["items"][0].update(text="x" * 120),
    lambda p: p.update(target_lang="he"),
    lambda p: p["items"][0].update(text="I want a beer"),
    lambda p: p["items"][0].update(level="Z9"),
])
def test_bad_packs_rejected(mutate):
    pack = json.loads(json.dumps(GOOD))
    mutate(pack)
    with pytest.raises(ContentRejected):
        validate_pack(pack)


def test_templates_light_and_clean():
    for name, fn in TEMPLATES.items():
        pack = json.loads(json.dumps(GOOD))
        pack["template"] = name
        pack["items"] = pack["items"] * 3
        pack["items"][0]["wrong_text"] = "Guten Morgens!"
        doc = fn(pack)
        assert "#34B88A" in doc and "#000000" not in doc
        assert "71 interface languages" in doc
        assert "FSRS" not in doc
        assert "backdrop-filter" in doc


def test_rtl_direction_in_html():
    pack = json.loads(json.dumps(GOOD))
    pack["source_lang"], pack["target_lang"] = "de", "ar"
    pack["items"][0].update(text="صباح الخير!", translation="Guten Morgen!")
    assert 'dir="rtl"' in render_html(pack)


def test_tts_router_fail_closed(monkeypatch):
    monkeypatch.delenv("ENABLE_PIPER", raising=False)
    monkeypatch.delenv("ENABLE_EDGE_TTS", raising=False)
    # Arabic/German/Indonesian have no license-verified engine yet.
    for lang in ("ar", "de", "id"):
        assert not plan_voice(lang).approved, lang
    # Even license-verified candidates never fake audio without an
    # installed adapter + recorded MODEL_CARD.
    for lang in ("ar", "de", "en", "ja", "hi", "id"):
        with pytest.raises(VoiceBlocked):
            synthesize("test", lang, "/tmp/never.wav")


def test_secret_scan_catches_and_clears():
    fake = "key = 'sk-" + "a" * 30 + "'"
    assert scan_text(fake, "x.py")
    assert scan_text("accent = '#34B88A'\n", "x.py") == []
    assert scan_text("contact someone@example.com\n", "x.md") == []


def test_telegram_parse():
    assert parse_generate("/generate ar de A1 3")["count"] == 3
    assert parse_generate("/generate id en A2 3")["target_lang"] == "en"
    assert parse_generate("hello") is None


def test_examples_valid():
    for path in sorted((ROOT / "examples").glob("*.json")):
        validate_pack(json.loads(path.read_text(encoding="utf-8")))
