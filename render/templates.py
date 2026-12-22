"""Five light Frosted-Glass HTML templates (1080x1920).

Hard rules baked in: light theme only (no black/dark), accent #34B88A,
zero written pronunciation, zero music, soft CTA with the single allowed
store claim "71 interface languages" (never a training claim, never FSRS).
Direction (RTL/LTR) and Noto family come from locales/ registries.
"""
from __future__ import annotations

import html
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ACCENT = "#34B88A"
CTA_TEXT = "Deep Focus — flashcards, focus timer, 71 interface languages"

_CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;
 font-family:'Noto Sans','Noto Sans Arabic','Noto Sans Devanagari',
 'Noto Sans CJK SC','Noto Sans Thai',sans-serif;color:#14342a;
 background:linear-gradient(160deg,#eefaf4 0%,#e3f4ec 45%,#f4fbf7 100%)}
.orb{position:absolute;border-radius:50%;filter:blur(90px);opacity:.55}
.orb.a{width:640px;height:640px;background:#b9ecd6;top:-160px;inset-inline-start:-160px}
.orb.b{width:520px;height:520px;background:#d8f3e6;bottom:-120px;inset-inline-end:-120px}
.stage{position:relative;height:100%;display:flex;flex-direction:column;
 align-items:center;justify-content:center;gap:56px;padding:180px 90px}
.glass{background:rgba(255,255,255,.62);backdrop-filter:blur(28px);
 border:2px solid rgba(52,184,138,.35);border-radius:56px;
 box-shadow:0 30px 80px rgba(20,80,60,.14);padding:72px 64px;width:100%;
 text-align:center}
.badge{display:inline-block;background:#34B88A;color:#ffffff;border-radius:999px;
 padding:14px 36px;font-size:40px;font-weight:700;letter-spacing:1px}
.target{font-size:104px;font-weight:800;line-height:1.25}
.translation{font-size:72px;font-weight:600;color:#1d5c46;line-height:1.35}
.meta{font-size:42px;color:#3d7a64}
.ring{width:280px;height:280px}
.ring circle{fill:none;stroke-width:26}
.ring .track{stroke:rgba(52,184,138,.18)}
.ring .bar{stroke:#34B88A;stroke-linecap:round;transform:rotate(-90deg);
 transform-origin:center}
.count{font-size:120px;font-weight:800;color:#34B88A}
.wave{display:flex;gap:14px;align-items:center;height:180px}
.wave i{display:block;width:22px;border-radius:12px;background:#34B88A;opacity:.75}
.wrong{font-size:76px;color:#b0552f;text-decoration:line-through}
.cta{position:absolute;bottom:150px;left:90px;right:90px;text-align:center;
 font-size:46px;font-weight:700;color:#14532d}
.brand{position:absolute;top:110px;left:0;right:0;text-align:center;
 font-size:52px;font-weight:800;color:#14532d;letter-spacing:2px}
.reveal{opacity:0;transform:translateY(26px)}
.stage.multiple{gap:28px}
.multiple .glass{padding:30px 44px}
.multiple .target{font-size:76px;margin-top:20px!important}
.multiple .translation{font-size:56px;margin-top:18px!important}
.multiple .badge{font-size:34px;padding:8px 26px}
.glass{overflow-wrap:anywhere}
.glass.active{border-color:#34B88A}
.glass .progress{height:8px;border-radius:4px;background:#34B88A;
 margin:22px auto 0;transform-origin:left}
[dir=rtl] .progress{transform-origin:right}
[dir=ltr] .progress{transform-origin:left}
"""

_JS = """
window.__setTime=function(t){document.querySelectorAll('[data-at]').forEach(function(el){
 var u=Math.min(1,Math.max(0,(t-Number(el.dataset.at))/.45));
 var ease=u*u*(3-2*u);
 el.style.opacity=String(ease);
 el.style.transform='translateY('+(26*(1-ease))+'px)';
 });
 var cards=document.querySelectorAll('.glass .translation');
 cards.forEach(function(el,i){
  var start=i ? Number(cards[i-1].dataset.at) : 0;
  var end=Number(el.dataset.at);
  var progress=Math.max(0,Math.min(1,(t-start)/(end-start)));
  var card=el.closest('.glass');
  card.classList.toggle('active',t>=start && t<end+.45);
  card.querySelector('.progress').style.transform='scaleX('+progress+')';
 });
 document.querySelectorAll('.orb').forEach(function(el,i){
  el.style.transform='translate('+(65*Math.sin(t*.8+i*3))+'px,'+(54*Math.cos(t*.65+i*3))+'px)';
 });
 var bar=document.querySelector('.ring .bar');var count=document.querySelector('.count');
 var remaining=cards.length ? Number(cards[0].dataset.at)-t : 0;
 if(bar){var p=Math.min(Math.max(1-remaining/3,0),1);var c=2*Math.PI*120;
 bar.style.strokeDasharray=c;bar.style.strokeDashoffset=c*(1-p);}
 if(count){count.textContent=remaining>0 ? String(Math.min(3,Math.ceil(remaining))) : '✓';}
 document.querySelectorAll('.wave i').forEach(function(el,i){
  el.style.height=(40+110*Math.abs(Math.sin(t*2.4+i*.7)))+'px';});};
"""


def _lang_meta(code: str) -> dict:
    doc = json.loads((ROOT / "locales" / "languages_71.json").read_text(encoding="utf-8"))
    for lang in doc["languages"]:
        if lang["code"] == code:
            return lang
    raise ValueError(f"unknown language {code}")


def _page(pack: dict, body: str) -> str:
    src, tgt = _lang_meta(pack["source_lang"]), _lang_meta(pack["target_lang"])
    gsap = ""
    if os.environ.get("ENABLE_GSAP_CDN") == "1":
        gsap = '<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>'
    return f"""<!DOCTYPE html>
<html lang="{tgt['code']}" dir="{tgt['direction']}">
<head><meta charset="utf-8"><style>{_CSS}
body{{font-family:'{tgt['noto_family']}','{src['noto_family']}','Noto Sans',sans-serif}}
</style>{gsap}</head>
<body><div class="orb a"></div><div class="orb b"></div>
<div class="brand">Deep Focus</div>
<div class="stage{' multiple' if body.count('class="glass"') > 1 else ''}">{body}</div>
<div class="cta reveal" data-at="999">{html.escape(CTA_TEXT)}</div>
<script>{_JS}</script></body></html>"""


def _card(item: dict, pack: dict, reveal_at: float = 4.2) -> str:
    src = _lang_meta(pack["source_lang"])
    return f"""<div class="glass">
<div class="badge">{html.escape(item['level'])} · {html.escape(item['register'])}</div>
<div class="target" style="margin-top:44px">{html.escape(item['text'])}</div>
<div class="translation reveal" data-at="{reveal_at}" dir="{src['direction']}"
 style="margin-top:40px">{html.escape(item['translation'])}</div><div class="progress" aria-hidden="true"></div></div>"""


def template_quiz(pack: dict) -> str:
    item = pack["items"][0]
    ring = ('<svg class="ring" viewBox="0 0 280 280"><circle class="track" cx="140" cy="140" r="120"/>'
            '<circle class="bar" cx="140" cy="140" r="120"/></svg><div class="count">3</div>')
    return _page(pack, ring + _card(item, pack))


def template_register(pack: dict) -> str:
    cards = "".join(_card(item, pack, reveal_at=1.2 + i * 1.6)
                    for i, item in enumerate(pack["items"][:2]))
    return _page(pack, cards)


def template_shadowing(pack: dict) -> str:
    item = pack["items"][0]
    wave = '<div class="wave">' + "<i></i>" * 18 + "</div>"
    return _page(pack, wave + _card(item, pack, reveal_at=2.0))


def template_daily3(pack: dict) -> str:
    cards = "".join(_card(item, pack, reveal_at=1.0 + i * 2.2)
                    for i, item in enumerate(pack["items"][:3]))
    return _page(pack, cards)


def template_mistake(pack: dict) -> str:
    item = pack["items"][0]
    wrong = html.escape(item.get("wrong_text", ""))
    body = (f'<div class="glass"><div class="wrong">{wrong}</div></div>'
            + _card(item, pack, reveal_at=2.4))
    return _page(pack, body)


TEMPLATES = {"quiz": template_quiz, "register": template_register,
             "shadowing": template_shadowing, "daily3": template_daily3,
             "mistake": template_mistake}


def render_html(pack: dict) -> str:
    return TEMPLATES[pack["template"]](pack)
