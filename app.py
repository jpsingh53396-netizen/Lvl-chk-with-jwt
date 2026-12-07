
import os
import asyncio
from flask import Flask, request, jsonify
from telethon import TelegramClient

app = Flask(__name__)

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
PHONE = os.environ["TG_PHONE"]
API_KEY = os.environ["API_KEY"]

BOT_USERNAME = "@FFPlayerInfoBot"
SESSION_NAME = "telegram_session"

client = TelegramClient(
    SESSION_NAME,
    API_ID,
    API_HASH
)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)


async def telegram_connect():
    await client.connect()

    if not await client.is_user_authorized():
        raise RuntimeError(
            "Telegram login required. Complete OTP login first."
        )


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "service": "Telegram API"
    })


@app.route("/get-data", methods=["POST"])
def get_data():

    if request.headers.get("X-API-Key") != API_KEY:
        return jsonify({
            "success": False,
            "error": "Unauthorized"
        }), 401

    data = request.get_json(silent=True) or {}

    uid = str(data.get("uid", "")).strip()

    if not uid:
        return jsonify({
            "success": False,
            "error": "UID required"
        }), 400

    return jsonify({
        "success": True,
        "uid": uid,
        "message": "API is ready. Authorized bot integration can be configured."
    })


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
