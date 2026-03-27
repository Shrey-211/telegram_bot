#!/usr/bin/env python3
"""
Telegram Bot v0 - Minimal bridge between Telegram and OpenCode.
Messages go in from Telegram, get forwarded to OpenCode, response comes back.
"""

import sys
import asyncio
import logging
from typing import Optional

import aiohttp
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler()],
)
logger = logging.getLogger("telegram_bot_v0")

BOT_TOKEN = "8783206801:AAFNPEoOdOcFVFbzjam4t8ZyLutiW1MaEdc" # Enter your bot token here
WORKSPACE_PATH = "D:/workspace/open_code" # Enter your workspace path here
OPENCODE_BASE_URL = "http://localhost:4096"
TELEGRAM_MSG_LIMIT = 4096

_http_session: Optional[aiohttp.ClientSession] = None
_sessions: dict[str, str] = {}


async def _get_http() -> aiohttp.ClientSession:
    global _http_session
    if _http_session is None or _http_session.closed:
        _http_session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=120, connect=10),
        )
    return _http_session


async def _opencode_get_or_create_session(chat_id: str) -> str:
    """Return an existing OpenCode session ID for this chat, or create one."""
    if chat_id in _sessions:
        return _sessions[chat_id]

    http = await _get_http()
    async with http.post(
        f"{OPENCODE_BASE_URL}/session",
        json={"title": f"Telegram {chat_id}", "directory": WORKSPACE_PATH},
    ) as resp:
        data = await resp.json()

    session_id = data.get("id")
    if not session_id:
        raise RuntimeError(f"Failed to create OpenCode session: {data}")

    _sessions[chat_id] = session_id
    return session_id


async def _opencode_send(session_id: str, text: str) -> str:
    """Send a message to OpenCode and return the text response."""
    http = await _get_http()
    payload = {
        "parts": [{"type": "text", "text": text}],
        "directory": WORKSPACE_PATH,
    }
    async with http.post(
        f"{OPENCODE_BASE_URL}/session/{session_id}/message",
        json=payload,
    ) as resp:
        data = await resp.json()

    parts = data.get("parts") or data.get("data", {}).get("parts", [])
    text_parts = [p.get("text", "") for p in parts if p.get("type") == "text"]
    result = "\n".join(text_parts) or "No response from OpenCode."

    if len(result) > TELEGRAM_MSG_LIMIT - 20:
        result = result[: TELEGRAM_MSG_LIMIT - 20] + "\n[truncated]"
    return result


async def start_command(update: Update, _: ContextTypes.DEFAULT_TYPE):
    if update.message is None:
        return
    await update.message.reply_text(
        "OpenCode Bot v0\n\nSend any message and it will be forwarded to OpenCode."
    )


async def newchat_command(update: Update, _: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat is None or update.message is None:
        return
    _sessions.pop(str(update.effective_chat.id), None)
    await update.message.reply_text("Session cleared. Next message starts a new chat.")


async def handle_message(update: Update, _: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat is None or update.message is None or not update.message.text:
        return

    chat_id = str(update.effective_chat.id)
    user_text = update.message.text

    thinking_msg = await update.message.reply_text("Thinking...")

    try:
        session_id = await _opencode_get_or_create_session(chat_id)
        response = await _opencode_send(session_id, user_text)
        await thinking_msg.edit_text(response)
    except Exception as e:
        logger.exception("Error handling message")
        await thinking_msg.edit_text(f"Error: {e}")


async def on_shutdown(_: Application):
    if _http_session and not _http_session.closed:
        await _http_session.close()


def main():
    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .post_shutdown(on_shutdown)
        .build()
    )

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("newchat", newchat_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot v0 starting — polling...")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
