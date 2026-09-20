import re

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from services.reading_plans import get_reading_plan

from bot.states import PlanReminderState
from bot.keyboards.plan_reminder_keyboard import (
    plan_reminder_settings_keyboard,
)


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


@router.callback_query(
    F.data.startswith("plan_reminder_enable:")
)
async def enable_plan_reminder(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    bible_service = create_bible_service()

    # Օգտագործում ենք Օրվա համարի user-ի արդեն ընտրած ժամը
    daily_time = bible_service.get_daily_time(
        user_id=callback.from_user.id,
    )

    if daily_time is None:
        hour = 9
        minute = 0
    else:
        hour, minute = daily_time

    bible_service.set_reading_plan_reminder(
        user_id=callback.from_user.id,
        plan_id=plan_id,
        hour=hour,
        minute=minute,
    )

    plan = get_reading_plan(plan_id)

    title = (
        plan["title"]
        if plan is not None
        else "Ընթերցման պլան"
    )

    time_text = f"{hour:02d}:{minute:02d}"

    await callback.message.edit_text(
        text=(
            f"🔔 <b>Հիշեցումը միացված է</b>\n\n"
            f"{title}\n\n"
            f"Ամեն օր ժամը <b>{time_text}</b>-ին "
            "կհիշեցնեմ շարունակել ընթերցումը։\n\n"
            "Եթե ցանկանում եք, կարող եք առանձին "
            "փոխել այս պլանի reminder-ի ժամը։"
        ),
        reply_markup=plan_reminder_settings_keyboard(
            plan_id=plan_id,
        ),
        parse_mode="HTML",
    )

    await callback.answer(
        "🔔 Հիշեցումը միացված է"
    )


@router.callback_query(
    F.data.startswith("plan_reminder_disable:")
)
async def disable_plan_reminder(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    bible_service = create_bible_service()

    bible_service.disable_reading_plan_reminder(
        user_id=callback.from_user.id,
        plan_id=plan_id,
    )

    if callback.message is not None:
        await callback.message.edit_text(
            "🔕 <b>Հիշեցումն անջատված է։</b>\n\n"
            "Պլանը կարող եք շարունակել ցանկացած ժամանակ։",
            parse_mode="HTML",
        )

    await callback.answer(
        "🔕 Հիշեցումն անջատվեց"
    )


@router.callback_query(
    F.data.startswith("plan_reminder_time:")
)
async def change_plan_reminder_time(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    await state.update_data(
        plan_id=plan_id,
    )

    await state.set_state(
        PlanReminderState.waiting_for_time
    )

    if callback.message is not None:
        await callback.message.answer(
            "⏰ <b>Գրեք հիշեցման ժամը</b>\n\n"
            "Օրինակ՝\n"
            "<code>07:30</code>\n"
            "<code>20:00</code>\n"
            "<code>22:15</code>\n\n"
            "Օգտագործեք 24-ժամյա ձևաչափ։",
            parse_mode="HTML",
        )

    await callback.answer()


@router.message(
    PlanReminderState.waiting_for_time,
    Command("cancel"),
)
async def cancel_plan_reminder_time(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()

    await message.answer(
        "❌ Ժամի փոփոխությունը չեղարկվեց։"
    )


@router.message(
    PlanReminderState.waiting_for_time
)
async def save_plan_reminder_time(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    if message.text is None:
        return

    time_text = message.text.strip()

    match = re.fullmatch(
        r"([01]\d|2[0-3]):([0-5]\d)",
        time_text,
    )

    if match is None:
        await message.answer(
            "❌ Ժամը սխալ ձևաչափով է։\n\n"
            "Գրեք օրինակ՝ "
            "<code>20:30</code>",
            parse_mode="HTML",
        )
        return

    data = await state.get_data()

    plan_id = data.get("plan_id")

    if plan_id is None:
        await state.clear()
        return

    hour = int(match.group(1))
    minute = int(match.group(2))

    bible_service = create_bible_service()

    bible_service.set_reading_plan_reminder(
        user_id=message.from_user.id,
        plan_id=plan_id,
        hour=hour,
        minute=minute,
    )

    await state.clear()

    plan = get_reading_plan(plan_id)

    title = (
        plan["title"]
        if plan is not None
        else "Ընթերցման պլան"
    )

    await message.answer(
        text=(
            "✅ <b>Հիշեցման ժամը փոխվեց</b>\n\n"
            f"{title}\n\n"
            f"🔔 Ամեն օր՝ "
            f"<b>{hour:02d}:{minute:02d}</b>"
        ),
        reply_markup=plan_reminder_settings_keyboard(
            plan_id=plan_id,
        ),
        parse_mode="HTML",
    )