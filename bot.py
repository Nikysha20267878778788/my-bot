import asyncio
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.client.telegram import TelegramAPIServer
from aiogram import Bot, Dispatcher
from aiogram.types import Message

session = AiohttpSession(
    api=TelegramAPIServer.from_base("https://lingering-wildflower-dc9f.nica-syrovatskaya.workers.dev")
)
bot = Bot(token="9281683065:AAHBCr3ixshepDNNFmLVjl7qa8ReenjpTJM", session=session)
dp = Dispatcher()

@dp.message()
async def echo(message: Message):
    await message.answer(message.text or "привет")

async def main():
    await dp.start_polling(bot)

asyncio.run(main())