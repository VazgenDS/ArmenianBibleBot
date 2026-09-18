from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService

from bot.keyboards.verse_keyboard import search_results_keyboard


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(repository=repository)


@router.message(Command("favorites"))
async def show_favorites(message: Message) -> None:
    if message.from_user is None:
        return

    bible_service = create_bible_service()

    favorites = bible_service.get_favorites(
        user_id=message.from_user.id,
    )

    if not favorites:
        await message.answer(
            "❤️ Դեռ սիրելի համարներ չունես։\n\n"
            "Բացիր որևէ համար և սեղմիր "
            "«❤️ Պահպանել» կոճակը։"
        )
        return

    await message.answer(
        text=(
            "❤️ <b>Սիրելի համարներ</b>\n\n"
            "Ընտրիր համարը՝ բացելու համար։"
        ),
        reply_markup=search_results_keyboard(
            results=favorites,
        ),
        parse_mode="HTML",
    )