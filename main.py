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

# Замени на свою ссылку GitHub Pages: https://<пользователь>.github.io/<репозиторий>
GITHUB_PAGES_URL = os.environ.get("GITHUB_PAGES_URL", "https://ТВОЙ_НИК.github.io/ТВОЙ_РЕПОЗИТОРИЙ")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
app = Flask(__name__)
CORS(app)


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="📱 Eloria Gram (Соцсеть)",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/social.html")
            )
        ],
        [
            InlineKeyboardButton(
                text="🚓 Фракции (Полиция / Спецназ NI)",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/factions.html")
            ),
            InlineKeyboardButton(
                text="📝 Регистрация",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/register.html")
            )
        ],
        [
            InlineKeyboardButton(
                text="🚩 Жалобы",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/complaints.html")
            ),
            InlineKeyboardButton(
                text="📅 Ивенты",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/events.html")
            )
        ],
        [
            InlineKeyboardButton(
                text="🪪 Паспорт",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/passport.html")
            ),
            InlineKeyboardButton(
                text="📜 Правила",
                web_app=WebAppInfo(url=f"{GITHUB_PAGES_URL}/rules.html")
            )
        ]
    ])

    text = (
        "🇸🇪 <b>Eloria RP — Sundsvall</b>\n\n"
        "Ролевое комьюнити в Brookhaven RP (северный шведский город Сундсвалль: "
        "Stenstaden, Norra/Södra Berget, мост и остров Alnön).\n"
        "Выбери нужное мини-приложение ниже:"
    )
    await message.answer(text, reply_markup=keyboard, parse_mode="HTML")


@app.route("/api/submit", methods=["POST"])
def handle_submit():
    payload = request.get_json(silent=True) or {}
    content = (payload.get("content") or "").strip()
    if not content:
        return jsonify({"ok": False, "error": "Empty content"}), 400

    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(
            bot.send_message(chat_id=ADMIN_GROUP_ID, text=content, parse_mode="HTML")
        )
        return jsonify({"ok": True}), 200
    except Exception as exc:
        logging.error("Failed to send message to group: %s", exc)
        return jsonify({"ok": False, "error": str(exc)}), 500
    finally:
        loop.close()


@app.route("/")
def index():
    return "Eloria RP Sundsvall backend is online."


def run_flask():
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


async def main():
    Thread(target=run_flask, daemon=True).start()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
