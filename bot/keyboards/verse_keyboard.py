from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder


def verse_keyboard(
    book_id: int,
    chapter: int,
    verse: int,
    is_favorite: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="⬅️ Նախորդ",
        callback_data=f"prev:{book_id}:{chapter}:{verse}",
    )

    builder.button(
        text="📖 Գլուխ",
        callback_data=f"chapter:{book_id}:{chapter}:{verse}",
    )

    builder.button(
        text="➡️ Հաջորդ",
        callback_data=f"next:{book_id}:{chapter}:{verse}",
    )

    builder.adjust(3)

    builder.row(
        InlineKeyboardButton(
            text=(
                "❤️ Պահպանված"
                if is_favorite
                else "❤️ Պահպանել"
            ),
            callback_data=(
                f"favorite:{book_id}:{chapter}:{verse}"
            ),
        )
    )

    return builder.as_markup()

def chapter_keyboard(
    book_id: int,
    chapter: int,
    verse: int,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🔙 Վերադառնալ համարին",
        callback_data=f"verse:{book_id}:{chapter}:{verse}",
    )

    return builder.as_markup()

def search_results_keyboard(
    results: list[dict],
    offset: int = 0,
    has_more: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for result in results:
        builder.button(
            text=(
                f"📖 {result['book_name']} "
                f"{result['chapter']}:{result['verse']}"
            ),
            callback_data=(
                f"search_verse:{result['book_id']}:"
                f"{result['chapter']}:"
                f"{result['verse']}"
            ),
        )

    builder.adjust(1)

    pagination_buttons: list[InlineKeyboardButton] = []

    if offset > 0:
        previous_offset = max(0, offset - 20)

        pagination_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Նախորդ 20",
                callback_data=f"search_page:{previous_offset}",
            )
        )

    if has_more:
        next_offset = offset + 20

        pagination_buttons.append(
            InlineKeyboardButton(
                text="Ավելին ➡️",
                callback_data=f"search_page:{next_offset}",
            )
        )

    if pagination_buttons:
        builder.row(*pagination_buttons)

    return builder.as_markup()