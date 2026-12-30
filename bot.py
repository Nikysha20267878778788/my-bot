import asyncio
import aiohttp
from aiogram import Bot, Dispatcher
from aiogram.types import Message

BOT_TOKEN = "9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM"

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
    await dp.start_polling(bot)

asyncio.run(main())
