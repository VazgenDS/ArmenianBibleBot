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
        text="📝 Իմ նշումները",
        callback_data="menu:notes",
    )

    builder.button(
        text="📅 Օրվա համարը",
        callback_data="menu:daily",
    )

    builder.button(
        text="📚 Ընթերցման պլաններ",
        callback_data="plans_menu",
    )

    builder.button(
        text="📖 Ինչպես օգտագործել",
        callback_data="menu:help",
    )

    builder.adjust(2, 2, 1, 1)

    return builder.as_markup()