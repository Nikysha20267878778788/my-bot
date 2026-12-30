import asyncio
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message, BufferedInputFile
from urllib.parse import quote

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"
POLLINATIONS_KEY = os.environ.get("POLLINATIONS_API_KEY", "")

history = {}
MAX_HISTORY = 10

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

async def translate_to_english(text: str) -> str:
    """Переводит текст на английский через Pollinations"""
    headers = {"Authorization": f"Bearer {POLLINATIONS_KEY}"}
    payload = {
        "model": "openai",
        "messages": [
            {"role": "system", "content": "Translate the following text to English. Return ONLY the translation, nothing else."},
            {"role": "user", "content": text}
        ]
    }
    async with aiohttp.ClientSession() as session:
        async with session.post(
            "https://gen.pollinations.ai/v1/chat/completions",
            headers=headers,
            json=payload
        ) as resp:
            data = await resp.json()
    return data["choices"][0]["message"]["content"].strip()

@dp.message()
async def ai_answer(message: Message):
    user_id = message.from_user.id
    text = message.text or ""

    if text.startswith("/pic "):
        prompt = text[5:].strip()
        if not prompt:
            await message.answer("Напиши: /pic кот в космосе")
            return

        await message.answer("Рисую... 🎨  ")

        try:
            en_prompt = await translate_to_english(prompt)
            encoded = quote(en_prompt)
            image_url = f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&nologo=true"

            async with aiohttp.ClientSession() as session:
                async with session.get(image_url) as resp:
                    if resp.status != 200:
                        await message.answer(f"Не получилось (код {resp.status})")
                        return
                    image_data = await resp.read()

            photo = BufferedInputFile(image_data, filename="image.jpg")
            await message.answer_photo(photo, caption=f"🎨   {prompt}")
        except Exception as e:
            await message.answer(f"Ошибка: {e}")
        return

    # Обычный ИИ с памятью
    await message.answer("Думаю...")
    if user_id not in history:
        history[user_id] = []
    history[user_id].append({"role": "user", "content": text})
    if len(history[user_id]) > MAX_HISTORY:
        history[user_id] = history[user_id][-MAX_HISTORY:]

    try:
        headers = {"Authorization": f"Bearer {POLLINATIONS_KEY}"}
        payload = {
            "model": "openai",
            "messages": [
                {"role": "system", "content": "Ты полезный помощник. Отвечай кратко."},
                *history[user_id]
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
        history[user_id].append({"role": "assistant", "content": answer})
        await message.answer(answer)
    except Exception as e:
        await message.answer(f"Ошибка: {e}")

async def main():
    threading.Thread(target=run_server, daemon=True).start()
    await dp.start_polling(bot)

asyncio.run(main())





