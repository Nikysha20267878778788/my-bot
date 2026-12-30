import asyncio, os, threading
from http.server import HTTPServer, BaseHTTPRequestHandler
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message, BufferedInputFile, InlineKeyboardMarkup as KB, InlineKeyboardButton as BT, CallbackQuery
from aiogram.filters import Command
from urllib.parse import quote

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"
KEY = os.environ.get("POLLINATIONS_API_KEY", "")
hist = {}
MAX = 30

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200); self.end_headers(); self.wfile.write(b"ok")

def run_server():
    HTTPServer(("0.0.0.0", int(os.environ.get("PORT", 10000))), H).serve_forever()

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def kb():
    return KB(inline_keyboard=[
        [BT(text="💬   Вопрос", callback_data="ask")],
        [BT(text="🎨   Картинка", callback_data="pic")],
        [BT(text="🧹   Очистить", callback_data="clear")],
        [BT(text="ℹ️   О боте", callback_data="about")]
    ])

async def tr(t):
    h = {"Authorization": f"Bearer {KEY}"}
    p = {"model": "openai", "messages": [{"role": "system", "content": "Translate to English. Return ONLY translation."}, {"role": "user", "content": t}]}
    async with aiohttp.ClientSession() as s:
        async with s.post("https://gen.pollinations.ai/v1/chat/completions", headers=h, json=p) as r:
            return (await r.json())["choices"][0]["message"]["content"].strip()

@dp.message(Command("start", "help"))
async def help_cmd(m: Message):
    await m.answer("👋   Что умею:\n\n💬   Вопрос\n🎨   /pic описание\n🧹   /clear\n🧠   Память: 30 сообщений", reply_markup=kb())

@dp.callback_query()
async def cb(c: CallbackQuery):
    if c.data == "ask": await c.message.answer("Напиши вопрос 💬  ")
    elif c.data == "pic": await c.message.answer("Напиши: /pic кот в космосе")
    elif c.data == "clear": hist[c.from_user.id] = []; await c.message.answer("🧹   Очищено!")
    elif c.data == "about": await c.message.answer("🤖   ИИ-бот на Python + aiogram\nИИ: Pollinations\nХостинг: Render")
    await c.answer()

@dp.message()
async def ai_answer(m: Message):
    uid = m.from_user.id
    text = m.text or ""
    if text.startswith("/pic "):
        prompt = text[5:].strip()
        if not prompt: await m.answer("Напиши: /pic кот в космосе"); return
        await m.answer("Рисую... 🎨  ")
        try:
            en = await tr(prompt)
            url = f"https://image.pollinations.ai/prompt/{quote(en)}?width=1024&height=1024&nologo=true"
            async with aiohttp.ClientSession() as s:
                async with s.get(url) as r:
                    if r.status != 200: await m.answer(f"Ошибка {r.status}"); return
                    img = await r.read()
            await m.answer_photo(BufferedInputFile(img, filename="i.jpg"), caption=f"🎨   {prompt}")
        except Exception as e: await m.answer(f"Ошибка: {e}")
        return
    await m.answer("Думаю...")
    hist.setdefault(uid, []).append({"role": "user", "content": text})
    hist[uid] = hist[uid][-MAX:]
    try:
        h = {"Authorization": f"Bearer {KEY}"}
        p = {"model": "openai", "messages": [{"role": "system", "content": "Ты полезный помощник. Отвечай кратко."}, *hist[uid]]}
        async with aiohttp.ClientSession() as s:
            async with s.post("https://gen.pollinations.ai/v1/chat/completions", headers=h, json=p) as r:
                data = await r.json()
        ans = data["choices"][0]["message"]["content"]
        hist[uid].append({"role": "assistant", "content": ans})
        await m.answer(ans)
    except Exception as e:
        await m.answer(f"Ошибка: {e}")

async def main():
    threading.Thread(target=run_server, daemon=True).start()
    await dp.start_polling(bot)

asyncio.run(main())


