import asyncio, os, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message, BufferedInputFile
from urllib.parse import quote

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"
POLLINATIONS_KEY = os.environ.get("POLLINATIONS_API_KEY", "")
history = {}
MAX_HISTORY = 30

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running")

def run_server():
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

async def tr(text):
    h = {"Authorization": f"Bearer {POLLINATIONS_KEY}"}
    p = {"model": "openai", "messages": [
        {"role": "system", "content": "Translate to English. Return ONLY translation."},
        {"role": "user", "content": text}]}
    async with aiohttp.ClientSession() as s:
        async with s.post("https://gen.pollinations.ai/v1/chat/completions", headers=h, json=p) as r:
            return (await r.json())["choices"][0]["message"]["content"].strip()

@dp.message(lambda m: m.text == "/clear")
async def clear(m: Message):
    history[m.from_user.id] = []
    await m.answer("🧹   Память очищена!")

@dp.message()
async def ai_answer(m: Message):
    uid = m.from_user.id
    text = m.text or ""
    if text.startswith("/pic "):
        prompt = text[5:].strip()
        if not prompt:
            await m.answer("Напиши: /pic кот в космосе"); return
        await m.answer("Рисую... 🎨  ")
        try:
            en = await tr(prompt)
            url = f"https://image.pollinations.ai/prompt/{quote(en)}?width=1024&height=1024&nologo=true"
            async with aiohttp.ClientSession() as s:
                async with s.get(url) as r:
                    if r.status != 200:
                        await m.answer(f"Не получилось (код {r.status})"); return
                    img = await r.read()
            await m.answer_photo(BufferedInputFile(img, filename="image.jpg"), caption=f"🎨   {prompt}")
        except Exception as e:
            await m.answer(f"Ошибка: {e}")
        return

    await m.answer("Думаю...")
    history.setdefault(uid, []).append({"role": "user", "content": text})
    history[uid] = history[uid][-MAX_HISTORY:]
    try:
        h = {"Authorization": f"Bearer {POLLINATIONS_KEY}"}
        p = {"model": "openai", "messages": [
            {"role": "system", "content": "Ты полезный помощник. Отвечай кратко."},
            *history[uid]]}
        async with aiohttp.ClientSession() as s:
            async with s.post("https://gen.pollinations.ai/v1/chat/completions", headers=h, json=p) as r:
                data = await r.json()
        ans = data["choices"][0]["message"]["content"]
        history[uid].append({"role": "assistant", "content": ans})
        await m.answer(ans)
    except Exception as e:
        await m.answer(f"Ошибка: {e}")

async def main():
    threading.Thread(target=run_server, daemon=True).start()
    await dp.start_polling(bot)

asyncio.run(main())

