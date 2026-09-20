import asyncio
from zoneinfo import ZoneInfo

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from bot.handlers import register_handlers
from config import load_config
from database.repository import BibleRepository
from services.daily_scheduler import (
    send_daily_verse_to_subscribers,
)
from services.reading_plan_scheduler import (
    send_reading_plan_reminders,
)


async def main() -> None:
    config = load_config()

    # Database
    repository = BibleRepository(
        database_path=config.database_path,
    )

    repository.create_tables()
    repository.ensure_search_index()

    # Bot
    bot = Bot(
        token=config.bot_token,
    )

    # Telegram command menu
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
            BotCommand(
                command="daily_on",
                description="🔔 Միացնել ամենօրյա համարը",
            ),
            BotCommand(
                command="daily_off",
                description="🔕 Անջատել ամենօրյա համարը",
            ),
            BotCommand(
                command="daily_time",
                description="⏰ Ընտրել օրվա համարի ժամը",
            ),
            BotCommand(
                command="plans",
                description="📚 Ընթերցման պլաններ",
            ),
        ]
    )

    # Scheduler
    scheduler = AsyncIOScheduler(
        timezone=ZoneInfo("Asia/Yerevan"),
    )

    scheduler.add_job(
        send_daily_verse_to_subscribers,
        trigger="cron",
        minute="*",
        second=0,
        args=[bot],
        id="daily_verse",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )

    scheduler.add_job(
        send_reading_plan_reminders,
        trigger="cron",
        minute="*",
        second=0,
        args=[bot],
        id="reading_plan_reminders",
        replace_existing=True,
        coalesce=True,
        max_instances=1,
    )
    scheduler.start()

    # Dispatcher
    dispatcher = Dispatcher()

    register_handlers(dispatcher)

    print(
        "BibleBot-ը աշխատում է։ "
        "Կանգնեցնելու համար սեղմիր Ctrl+C։"
    )

    print(
        "📅 Daily scheduler-ը աշխատում է։"
    )

    try:
        await dispatcher.start_polling(bot)

    finally:
        scheduler.shutdown(
            wait=False,
        )

        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())