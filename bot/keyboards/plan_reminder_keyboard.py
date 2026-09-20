from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder


def plan_reminder_question_keyboard(
    plan_id: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="🔔 Այո",
            callback_data=(
                f"plan_reminder_enable:{plan_id}"
            ),
        ),
        InlineKeyboardButton(
            text="Ոչ, պետք չէ",
            callback_data=(
                f"plan_reminder_disable:{plan_id}"
            ),
        ),
    )

    return builder.as_markup()


def plan_reminder_settings_keyboard(
    plan_id: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="⏰ Փոխել ժամը",
            callback_data=(
                f"plan_reminder_time:{plan_id}"
            ),
        ),
        InlineKeyboardButton(
            text="🔕 Անջատել",
            callback_data=(
                f"plan_reminder_disable:{plan_id}"
            ),
        ),
    )

    return builder.as_markup()