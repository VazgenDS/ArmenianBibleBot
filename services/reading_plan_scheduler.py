from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError
from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from services.reading_plans import get_reading_plan


YEREVAN_TZ = ZoneInfo(
    "Asia/Yerevan"
)


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


async def send_reading_plan_reminders(
    bot: Bot,
) -> None:
    now = datetime.now(
        YEREVAN_TZ
    )

    today = now.date().isoformat()

    bible_service = create_bible_service()

    reminders = (
        bible_service
        .get_reading_plan_reminders_for_time(
            hour=now.hour,
            minute=now.minute,
        )
    )

    for reminder in reminders:
        user_id = int(
            reminder["user_id"]
        )

        plan_id = reminder["plan_id"]

        current_day = int(
            reminder["current_day"]
        )

        last_date = reminder[
            "last_reminder_date"
        ]

        if last_date == today:
            continue

        plan = get_reading_plan(
            plan_id
        )

        if plan is None:
            continue

        total_days = len(
            plan["days"]
        )

        if current_day > total_days:
            continue

        builder = InlineKeyboardBuilder()

        builder.row(
            InlineKeyboardButton(
                text="📖 Բացել այսօրվա ընթերցումը",
                callback_data=(
                    f"plan_current:{plan_id}"
                ),
            )
        )

        try:
            await bot.send_message(
                chat_id=user_id,
                text=(
                    "🔔 <b>Ընթերցման հիշեցում</b>\n\n"
                    f"{plan['title']}\n\n"
                    f"📅 Օր "
                    f"<b>{current_day}/"
                    f"{total_days}</b>\n\n"
                    "Ժամանակն է շարունակել "
                    "այսօրվա ընթերցումը 📖"
                ),
                reply_markup=(
                    builder.as_markup()
                ),
                parse_mode="HTML",
            )

            bible_service.mark_reading_plan_reminder_sent(
                user_id=user_id,
                plan_id=plan_id,
                reminder_date=today,
            )

        except TelegramForbiddenError:
            bible_service.disable_reading_plan_reminder(
                user_id=user_id,
                plan_id=plan_id,
            )