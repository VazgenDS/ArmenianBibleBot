import asyncio

from aiogram import Bot, Dispatcher

from bot.handlers import register_handlers
from config import load_config



async def main() -> None:
    config = load_config()

    bot = Bot(token=config.bot_token)
    dispatcher = Dispatcher()

    register_handlers(dispatcher)

    print("BibleBot-ը աշխատում է։ Կանգնեցնելու համար սեղմիր Ctrl+C։")

    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())