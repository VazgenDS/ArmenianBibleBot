from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder


def main_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🔍 Որոնել",
        callback_data="menu:search",
    )

    builder.button(
        text="❤️ Սիրելի համարներ",
        callback_data="menu:favorites",
    )

    builder.button(
        text="📖 Ինչպես օգտագործել",
        callback_data="menu:help",
    )

    builder.adjust(2, 1)

    return builder.as_markup()