import asyncio

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from bot.handlers import register_handlers
from config import load_config
from database.repository import BibleRepository



async def main() -> None:
    config = load_config()
    repository = BibleRepository(
        database_path=config.database_path,
    )
    repository.create_tables()
    repository.ensure_search_index()

    bot = Bot(token=config.bot_token)

    await bot.set_my_commands(
    [
        BotCommand(
            command="start",
            description="📖 Բացել գլխավոր էջը",
        ),
        BotCommand(
            command="search",
            description="🔍 Որոնել Աստվածաշնչում",
        ),
        BotCommand(
            command="favorites",
            description="❤️ Սիրելի համարներ",
        ),
        BotCommand(
            command="notes",
            description="📝 Իմ նշումները",
        ),
        BotCommand(
            command="daily",
            description="📅 Օրվա համարը",
        ),
    ]
)

    dispatcher = Dispatcher()

    register_handlers(dispatcher)

    print("BibleBot-ը աշխատում է։ Կանգնեցնելու համար սեղմիր Ctrl+C։")

    try:
        await dispatcher.start_polling(bot)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())