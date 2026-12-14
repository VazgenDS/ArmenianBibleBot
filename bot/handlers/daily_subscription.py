import re
from unicodedata import normalize

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.states import DailyTimeState
from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService


router = Router()

# Armenian punctuation and formatting marks can enter pasted times.
TIME_TRANSLATION = str.maketrans(
    {"։": ":", "∶": ":", **dict.fromkeys("\u200b\u200e\u200f\ufeff")},
)


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


@router.message(Command("daily_on"))
async def daily_on(
    message: Message,
) -> None:
    if message.from_user is None:
        return

    bible_service = create_bible_service()

    added = bible_service.subscribe_daily(
        user_id=message.from_user.id,
    )

    daily_time = bible_service.get_daily_time(
        user_id=message.from_user.id,
    )

    if daily_time is None:
        hour = 9
        minute = 0
    else:
        hour, minute = daily_time

    time_text = f"{hour:02d}:{minute:02d}"

    if added:
        await message.answer(
            "✅ Օրվա համարի ավտոմատ ուղարկումը "
            "միացված է։\n\n"
            f"⏰ Ժամը՝ {time_text}\n"
            "📍 Երևանի ժամով։\n\n"
            "Ժամը փոխելու համար գրեք, օրինակ՝\n"
            "/daily_time 21:30"
        )

    else:
        await message.answer(
            "📅 Օրվա համարի ավտոմատ ուղարկումն "
            "արդեն միացված է։\n\n"
            f"⏰ Ժամը՝ {time_text}\n"
            "📍 Երևանի ժամով։"
        )


@router.message(Command("daily_off"))
async def daily_off(
    message: Message,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    bible_service = create_bible_service()

    removed = bible_service.unsubscribe_daily(
        user_id=message.from_user.id,
    )
    if await state.get_state() == DailyTimeState.waiting_for_time.state:
        await state.clear()

    if removed:
        await message.answer(
            "🔕 Օրվա համարի ավտոմատ ուղարկումն "
            "անջատվեց։\n\n"
            "Ձեր ընտրած ժամը պահպանվել է։ "
            "/daily_on հրամանով կարող եք "
            "նորից միացնել։"
        )

    else:
        await message.answer(
            "🔕 Օրվա համարի ավտոմատ ուղարկումն "
            "արդեն անջատված է։"
        )


@router.message(Command("daily_time"))
async def daily_time(
    message: Message,
    command: CommandObject,
    state: FSMContext,
) -> None:
    if message.from_user is None:
        return

    if command.args is None:
        await state.clear()
        await state.set_state(DailyTimeState.waiting_for_time)
        await message.answer(
            "⏰ Գրեք ժամը Երևանի ժամով, օրինակ՝ <code>08:30</code>։\n\n"
            "Չեղարկելու համար գրեք /cancel։",
            parse_mode="HTML",
        )
        return

    await save_daily_time(message, state, command.args)


@router.message(DailyTimeState.waiting_for_time, Command("cancel"))
async def cancel_daily_time(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("❌ Ժամի փոփոխությունը չեղարկվեց։")


@router.message(DailyTimeState.waiting_for_time, F.text, ~F.text.regexp(r"^\s*/"))
async def receive_daily_time(message: Message, state: FSMContext) -> None:
    await save_daily_time(message, state, message.text or "")


async def save_daily_time(
    message: Message,
    state: FSMContext,
    supplied_time: str,
) -> None:
    if message.from_user is None:
        return

    waiting_for_time = await state.get_state() == DailyTimeState.waiting_for_time.state
    time_text = normalize("NFKC", supplied_time).translate(TIME_TRANSLATION).strip()

    match = re.fullmatch(
        r"([01]?\d|2[0-3])\s*:\s*([0-5]\d)",
        time_text,
    )

    if match is None:
        command_prefix = "" if waiting_for_time else "/daily_time "
        await message.answer(
            "❌ Ժամի ձևաչափը սխալ է։\n\n"
            "Օգտագործեք 24-ժամյա ձևաչափ՝\n"
            f"<code>{command_prefix}07:30</code>\n"
            f"<code>{command_prefix}21:15</code>",
            parse_mode="HTML",
        )
        return

    hour = int(match.group(1))
    minute = int(match.group(2))

    bible_service = create_bible_service()

    bible_service.set_daily_time(
        user_id=message.from_user.id,
        hour=hour,
        minute=minute,
    )
    if waiting_for_time:
        await state.clear()

    await message.answer(
        "✅ Օրվա համարի ժամը պահպանվեց։\n\n"
        f"⏰ Ամեն օր՝ <b>{hour:02d}:{minute:02d}</b>\n"
        "📍 Երևանի ժամով։\n\n"
        "🔔 Ավտոմատ ուղարկումը նույնպես միացված է։",
        parse_mode="HTML",
    )
