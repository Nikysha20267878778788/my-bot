import asyncio
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"

# --- Мини-сервер для Render (занимает порт) ---
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()

# --- Сам бот ---
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

@dp.message()
async def ai_answer(message: Message):
    await message.answer("Думаю...")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://text.pollinations.ai/{message.text}"
            ) as resp:
                answer = await resp.text()
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    threading.Thread(target=run_server, daemon=True).start()
    await dp.start_polling(bot)

asyncio.run(main())
16:15

