
import os
import asyncio
from flask import Flask, request, jsonify
from telethon import TelegramClient

app = Flask(__name__)

API_ID = int(os.environ["TG_API_ID"])
API_HASH = os.environ["TG_API_HASH"]
API_KEY = os.environ["API_KEY"]

BOT_USERNAME = "@FFPlayerInfoBot"

client = TelegramClient(
    "telegram_session",
    API_ID,
    API_HASH
)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)


async def get_bot_data(uid, lookup_token):
    await client.connect()

    if not await client.is_user_authorized():
        raise RuntimeError("Telegram session is not authorized")

    command = f"/token {uid} {lookup_token}"

    async with client.conversation(
        BOT_USERNAME,
        timeout=60
    ) as conv:

        await conv.send_message(command)
        response = await conv.get_response()

        return response.text


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "status": "online",
        "service": "Telegram API"
    })


@app.route("/uid", methods=["GET"])
def uid_lookup():

    if request.headers.get("X-API-Key") != API_KEY:
        return jsonify({
            "success": False,
            "error": "Unauthorized"
        }), 401

    uid = request.args.get("uid", "").strip()
    lookup_token = request.args.get("token", "").strip()

    if not uid or not lookup_token:
        return jsonify({
            "success": False,
            "error": "UID and token required"
        }), 400

    try:
        result = loop.run_until_complete(
            get_bot_data(uid, lookup_token)
        )

        return jsonify({
            "success": True,
            "uid": uid,
            "data": result
        })

    except Exception:
        app.logger.exception("Lookup failed")

        return jsonify({
            "success": False,
            "error": "Lookup failed"
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
