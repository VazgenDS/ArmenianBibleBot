from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


def favorites_keyboard(
    favorites: list[dict],
    offset: int = 0,
    has_more: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for favorite in favorites:
        builder.button(
            text=(
                f"📖 {favorite['book_name']} "
                f"{favorite['chapter']}:"
                f"{favorite['verse']}"
            ),
            callback_data=(
                f"search_verse:"
                f"{favorite['book_id']}:"
                f"{favorite['chapter']}:"
                f"{favorite['verse']}"
            ),
        )

    builder.adjust(1)

    pagination_buttons: list[
        InlineKeyboardButton
    ] = []

    if offset > 0:
        previous_offset = max(
            0,
            offset - 10,
        )

        pagination_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Նախորդ 10",
                callback_data=(
                    f"favorites_page:"
                    f"{previous_offset}"
                ),
            )
        )

    if has_more:
        next_offset = offset + 10

        pagination_buttons.append(
            InlineKeyboardButton(
                text="Հաջորդ 10 ➡️",
                callback_data=(
                    f"favorites_page:"
                    f"{next_offset}"
                ),
            )
        )

    if pagination_buttons:
        builder.row(*pagination_buttons)

    return builder.as_markup()


@router.message(Command("favorites"))
async def show_favorites(
    message: Message,
) -> None:
    if message.from_user is None:
        return

    bible_service = create_bible_service()

    page_size = 10

    all_favorites = bible_service.get_favorites(
        user_id=message.from_user.id,
        limit=page_size + 1,
        offset=0,
    )

    has_more = (
        len(all_favorites) > page_size
    )

    favorites = all_favorites[:page_size]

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
            f"Ցուցադրվում են "
            f"1–{len(favorites)}։\n\n"
            "Ընտրիր համարը՝ բացելու համար։"
        ),
        reply_markup=favorites_keyboard(
            favorites=favorites,
            offset=0,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )


@router.callback_query(
    F.data.startswith("favorites_page:")
)
async def show_favorites_page(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    _, offset_text = callback.data.split(
        ":",
        maxsplit=1,
    )

    try:
        offset = int(offset_text)
    except ValueError:
        await callback.answer(
            "Էջը չհաջողվեց բացել։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    page_size = 10

    all_favorites = bible_service.get_favorites(
        user_id=callback.from_user.id,
        limit=page_size + 1,
        offset=offset,
    )

    has_more = (
        len(all_favorites) > page_size
    )

    favorites = all_favorites[:page_size]

    if not favorites:
        await callback.answer(
            "Այլ սիրելի համարներ չկան։",
            show_alert=True,
        )
        return

    first_number = offset + 1
    last_number = (
        offset + len(favorites)
    )

    await callback.message.edit_text(
        text=(
            "❤️ <b>Սիրելի համարներ</b>\n\n"
            f"Ցուցադրվում են "
            f"{first_number}–{last_number}։\n\n"
            "Ընտրիր համարը՝ բացելու համար։"
        ),
        reply_markup=favorites_keyboard(
            favorites=favorites,
            offset=offset,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )

    await callback.answer()