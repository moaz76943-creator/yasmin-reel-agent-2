"""Optional Postiz export (Postiz is AGPL-3.0; self-host only).

Builds the payload locally. Network send happens only when the owner sets
POSTIZ_API_URL + POSTIZ_API_KEY in the environment AND explicitly calls
send(); nothing here auto-publishes.
"""
from __future__ import annotations

import json
import os
import urllib.request

STORE_URL = "https://play.google.com/store/apps/details?id=com.deepfocus.study"


def build_payload(pack: dict, video_path: str) -> dict:
    item = pack["items"][0]
    caption = (f"{item['text']}\n{item['translation']}\n"
               f"Deep Focus — flashcards, focus timer, 71 interface languages\n"
               f"{STORE_URL}")
    return {"video_path": video_path, "caption": caption,
            "source_lang": pack["source_lang"], "target_lang": pack["target_lang"],
            "template": pack["template"], "status": "draft"}


def send(payload: dict) -> dict:  # pragma: no cover - owner-triggered network
    url, key = os.environ.get("POSTIZ_API_URL"), os.environ.get("POSTIZ_API_KEY")
    if not url or not key:
        raise RuntimeError("POSTIZ_API_URL / POSTIZ_API_KEY not set in environment")
    request = urllib.request.Request(
        url.rstrip("/") + "/api/posts",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        method="POST")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))
