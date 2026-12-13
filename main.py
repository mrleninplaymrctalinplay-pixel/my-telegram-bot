import asyncio
import logging
import os
from threading import Thread

from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from flask import Flask, jsonify, request
from flask_cors import CORS

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9296983130:AAEFi2OATljdCPk_LX0ZCB85wXdKKKvU_H8")
ADMIN_GROUP_ID = os.environ.get("ADMIN_GROUP_ID", "-1003913257980")

GITHUB_PAGES_URL = os.environ.get(
    "GITHUB_PAGES_URL",
    "https://mrleninplaymrctalinplay-pixel.github.io/my-telegram-bot",
).rstrip("/")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = Flask(__name__)
CORS(app)


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="📱 Eloria Gram (Соцсеть)",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/social.html"),
                )
            ],
            [
                InlineKeyboardButton(
                    text="🛡️ Фракции (Полиция / Спецназ NI)",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/factions.html"),
                ),
                InlineKeyboardButton(
                    text="📝 Регистрация",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/register.html"),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🚩 Жалобы",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/complaints.html"),
                ),
                InlineKeyboardButton(
                    text="🎉 Ивенты",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/events.html"),
                ),
            ],
            [
                InlineKeyboardButton(
                    text="🪪 Паспорт",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/passport.html"),
                ),
                InlineKeyboardButton(
                    text="📜 Правила",
                    web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/rules.html"),
                ),
            ],
        ]
    )
    await message.answer("Eloria RP — Sundsvall. Выбери раздел:", reply_markup=keyboard)


@app.get("/")
def healthcheck():
    return jsonify({"status": "ok"})


@app.post("/api/submit")
def submit_form():
    data = request.get_json(silent=True) or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"ok": False, "error": "Empty content"}), 400

    async def send_to_group():
        await bot.send_message(chat_id=int(ADMIN_GROUP_ID), text=content)

    future = asyncio.run_coroutine_threadsafe(send_to_group(), bot_loop)
    future.result(timeout=10)
    return jsonify({"ok": True})


bot_loop: asyncio.AbstractEventLoop


def start_bot():
    global bot_loop
    bot_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(bot_loop)
    bot_loop.run_until_complete(dp.start_polling(bot))


def start_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port, debug=False, use_reloader=False)


if __name__ == "__main__":
    Thread(target=start_bot, daemon=True).start()
    start_flask()

