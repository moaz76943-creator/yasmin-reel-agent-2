"""Telegram review bot (aiogram, MIT). Code only: no token, no network
until the owner supplies TELEGRAM_BOT_TOKEN via environment and runs it.

Owner commands:
  /generate ar de A1 3   -> queue 3 quiz reels (Arabic speaker, German, A1)
Review messages carry [Approve] [Send to Postiz] [Reject] buttons.
Approval here never auto-publishes; Postiz export is a separate explicit tap.
"""
from __future__ import annotations

import os
import re

GENERATE_RE = re.compile(r"^/generate\s+([a-z]{2,3})\s+([a-z]{2,3})\s+"
                         r"(A1|A2|B1|B2|C1|C2)\s+(\d{1,2})$")


def parse_generate(text: str) -> dict | None:
    match = GENERATE_RE.match(text.strip())
    if not match:
        return None
    source, target, level, count = match.groups()
    return {"source_lang": source, "target_lang": target,
            "level": level, "count": min(int(count), 20)}


def review_caption(pack: dict, qa: dict) -> str:
    status = "QA PASS" if qa.get("approved") else "EXPERIMENTAL / QA FAIL"
    item = pack["items"][0]
    return (f"{status}\n{pack['source_lang']} -> {pack['target_lang']} "
            f"[{pack['template']}] {item['level']} {item['register']}\n"
            f"{item['text']}\n{item['translation']}")


def build_bot():  # pragma: no cover - requires owner token + network
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN not set (environment only, never commit it)")
    from aiogram import Bot, Dispatcher, F
    from aiogram.types import (InlineKeyboardButton, InlineKeyboardMarkup,
                               Message)

    bot, dp = Bot(token), Dispatcher()
    owner = os.environ.get("TELEGRAM_OWNER_CHAT_ID")

    def review_keyboard(video_id: str) -> InlineKeyboardMarkup:
        return InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ اعتماد", callback_data=f"approve:{video_id}"),
            InlineKeyboardButton(text="📤 إرسال إلى Postiz",
                                 callback_data=f"postiz:{video_id}"),
            InlineKeyboardButton(text="❌ رفض", callback_data=f"reject:{video_id}"),
        ]])

    @dp.message(F.text.startswith("/generate"))
    async def on_generate(message: Message):
        if owner and str(message.chat.id) != owner:
            return
        request = parse_generate(message.text or "")
        if not request:
            await message.answer("Usage: /generate ar de A1 3")
            return
        await message.answer(f"Queued: {request} (render pipeline runs locally; "
                             "results return here with contact sheet + QA report)")

    return bot, dp


if __name__ == "__main__":  # pragma: no cover
    import asyncio

    bot, dp = build_bot()
    asyncio.run(dp.start_polling(bot))
