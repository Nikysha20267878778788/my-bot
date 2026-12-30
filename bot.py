import asyncio
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"
POLLINATIONS_KEY = os.environ.get("POLLINATIONS_API_KEY", "")

class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message()
async def ai_answer(message: Message):
    await message.answer("Думаю...")
    try:
        headers = {"Authorization": f"Bearer {POLLINATIONS_KEY}"}
        payload = {
            "model": "openai",
            "messages": [
                {"role": "system", "content": "Ты полезный помощник. Отвечай кратко."},
                {"role": "user", "content": message.text}
            ]
        }
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://gen.pollinations.ai/v1/chat/completions",
                headers=headers,
                json=payload
            ) as resp:
                data = await resp.json()
        answer = data["choices"][0]["message"]["content"]
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    threading.Thread(target=run_server, daemon=True).start()
    await dp.start_polling(bot)

asyncio.run(main())

