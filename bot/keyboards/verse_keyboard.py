from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def verse_keyboard(
    book_id: int,
    chapter: int,
    verse: int,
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