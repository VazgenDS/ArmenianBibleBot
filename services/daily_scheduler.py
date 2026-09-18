from datetime import datetime
from zoneinfo import ZoneInfo

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService

from bot.keyboards.verse_keyboard import verse_keyboard


YEREVAN_TZ = ZoneInfo("Asia/Yerevan")


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


async def send_daily_verse_to_subscribers(
    bot: Bot,
) -> None:
    bible_service = create_bible_service()

    now = datetime.now(
        YEREVAN_TZ
    )

    subscribers = (
        bible_service
        .get_daily_subscribers_for_time(
            hour=now.hour,
            minute=now.minute,
        )
    )

    if not subscribers:
        return

    daily_verse = (
        bible_service.get_daily_verse()
    )

    if daily_verse is None:
        return

    book_id = daily_verse["book_id"]
    book_name = daily_verse["book_name"]
    chapter = daily_verse["chapter"]
    verse = daily_verse["verse"]
    verse_text = daily_verse["text"]

    display_book_name = (
        book_name[:1].upper()
        + book_name[1:]
    )

    share_text = (
        f"📖 {display_book_name} "
        f"{chapter}:{verse}\n\n"
        f"{verse_text}"
    )

    bot_info = await bot.get_me()
    bot_username = bot_info.username

    for user_id in subscribers:
        try:
            is_favorite = (
                bible_service.is_favorite(
                    user_id=user_id,
                    book_id=book_id,
                    chapter=chapter,
                    verse=verse,
                )
            )

            has_note = bible_service.has_note(
                user_id=user_id,
                book_id=book_id,
                chapter=chapter,
                verse=verse,
            )

            await bot.send_message(
                chat_id=user_id,
                text=(
                    "📅 <b>Օրվա համար</b>\n\n"
                    f"📖 <b>{display_book_name} "
                    f"{chapter}:{verse}</b>\n\n"
                    f"{verse_text}"
                ),
                reply_markup=verse_keyboard(
                    book_id=book_id,
                    chapter=chapter,
                    verse=verse,
                    is_favorite=is_favorite,
                    has_note=has_note,
                    share_text=share_text,
                    bot_username=bot_username,
                ),
                parse_mode="HTML",
            )

        except TelegramForbiddenError:
            bible_service.unsubscribe_daily(
                user_id=user_id,
            )