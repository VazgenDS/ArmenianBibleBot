import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Բարև 👋\n\nԵս Աստվածաշնչի բոտն եմ։\nԳրիր օրինակ.\n\nՀովհաննես 3:16"
    )
    
@dp.message()
async def echo(message: Message):
    await message.answer(
        f"Դու գրեցիր.\n\n{message.text}"
    )


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
print(TOKEN)