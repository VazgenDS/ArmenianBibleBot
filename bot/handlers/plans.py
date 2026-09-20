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
from services.book_names import BOOK_ID_TO_NAME
from services.reading_plans import (
    READING_PLANS,
    get_reading_plan,
)
from bot.keyboards.plan_reminder_keyboard import (
    plan_reminder_question_keyboard,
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


def get_plans_menu_text(
    user_id: int,
) -> str:
    bible_service = create_bible_service()

    streak = bible_service.get_reading_streak(
        user_id=user_id,
    )

    return (
        "📚 <b>Ընթերցման պլաններ</b>\n\n"
        f"🔥 Շարունակական ընթերցում՝ "
        f"<b>{streak['current_streak']} օր</b>\n"
        f"🏆 Լավագույն արդյունք՝ "
        f"<b>{streak['best_streak']} օր</b>\n\n"
        "Ընտրեք բաժինը 👇"
    )


def progress_bar(
    completed: int,
    total: int,
) -> str:
    if total <= 0:
        return "░░░░░░░░░░"

    filled = int(
        completed / total * 10
    )

    filled = min(
        10,
        max(0, filled),
    )

    return (
        "█" * filled
        + "░" * (10 - filled)
    )

def get_streak_milestone(
    current_streak: int,
) -> str:
    milestones = {
        7: (
            "🔥 <b>7 օր անընդմեջ</b>\n"
            "🎉 Մեկ շաբաթ շարունակական ընթերցում"
        ),
        30: (
            "🔥 <b>30 օր անընդմեջ</b>\n"
            "🎉 Մեկ ամիս շարունակական ընթերցում"
        ),
        100: (
            "🔥 <b>100 օր անընդմեջ</b>\n"
            "🏆 Հիանալի շարունակականություն"
        ),
        365: (
            "🔥 <b>365 օր անընդմեջ</b>\n"
            "🏆 Մեկ ամբողջ տարի շարունակական ընթերցում"
        ),
    }

    return milestones.get(
        current_streak,
        "",
    )

def plans_menu_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="📚 Բոլոր պլանները",
        callback_data="plans_all",
    )

    builder.button(
        text="▶️ Իմ պլանները",
        callback_data="plans_mine",
    )

    builder.button(
        text="⏸ Դադարեցված պլանները",
        callback_data="plans_paused",
    )

    builder.button(
        text="🏆 Ավարտված պլանները",
        callback_data="plans_completed",
    )

    builder.adjust(1)

    return builder.as_markup()

def completed_plans_keyboard(
    completed_plans: list[dict],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for progress in completed_plans:
        plan_id = progress["plan_id"]

        plan = get_reading_plan(
            plan_id
        )

        if plan is None:
            continue

        builder.button(
            text=(
                f"🏆 {plan['title']}"
            ),
            callback_data=(
                f"plan_open:{plan_id}"
            ),
        )

    builder.adjust(1)

    builder.row(
        InlineKeyboardButton(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )
    )

    return builder.as_markup()


def all_plans_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for plan in READING_PLANS.values():
        builder.button(
            text=plan["title"],
            callback_data=(
                f"plan_open:{plan['id']}"
            ),
        )

    builder.adjust(1)

    builder.row(
        InlineKeyboardButton(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )
    )

    return builder.as_markup()


def my_plans_keyboard(
    started_plans: list[dict],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for progress in started_plans:
        plan_id = progress["plan_id"]

        plan = get_reading_plan(
            plan_id
        )

        if plan is None:
            continue

        total_days = len(
            plan["days"]
        )

        current_day = progress[
            "current_day"
        ]

        if current_day > total_days:
            status = "✅"
            day_text = "Ավարտված"

        elif progress["is_active"]:
            status = "▶️"
            day_text = (
                f"Օր {current_day}/{total_days}"
            )

        else:
            status = "⏸"
            day_text = (
                f"Օր {current_day}/{total_days}"
            )

        builder.button(
            text=(
                f"{status} "
                f"{plan['title']} • "
                f"{day_text}"
            ),
            callback_data=(
                f"plan_open:{plan_id}"
            ),
        )

    builder.adjust(1)

    builder.row(
        InlineKeyboardButton(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )
    )

    return builder.as_markup()

def plan_intro_keyboard(
    plan_id: str,
    started: bool,
    is_active: bool = True,
    reminder_enabled: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    if not started:
        builder.button(
            text="▶️ Սկսել պլանը",
            callback_data=f"plan_start:{plan_id}",
        )

    else:
        if is_active:
            builder.button(
                text="▶️ Շարունակել",
                callback_data=f"plan_current:{plan_id}",
            )

            builder.button(
                text="⏸ Դադարեցնել",
                callback_data=f"plan_pause:{plan_id}",
            )

        else:
            builder.button(
                text="▶️ Վերսկսել",
                callback_data=f"plan_resume:{plan_id}",
            )

        builder.button(
            text="🔄 Սկսել սկզբից",
            callback_data=f"plan_restart:{plan_id}",
        )
        builder.button(
            text="📅 Օրերի պատմություն",
            callback_data=f"plan_history:{plan_id}:0",
        )

        if reminder_enabled:
            builder.button(
                text="⏰ Փոխել հիշեցման ժամը",
                callback_data=(
                    f"plan_reminder_time:{plan_id}"
                ),
            )

            builder.button(
                text="🔕 Անջատել հիշեցումը",
                callback_data=(
                    f"plan_reminder_disable:{plan_id}"
                ),
            )

        else:
            builder.button(
                text="🔔 Միացնել հիշեցումը",
                callback_data=(
                    f"plan_reminder_enable:{plan_id}"
                ),
            )

    builder.adjust(1)

    return builder.as_markup()

def plan_history_keyboard(
    plan_id: str,
    current_day: int,
    completed_days: int,
    total_days: int,
    offset: int = 0,
    page_size: int = 10,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    start_day = offset + 1

    end_day = min(
        offset + page_size,
        total_days,
    )

    for day in range(
        start_day,
        end_day + 1,
    ):
        if day <= completed_days:
            icon = "✅"
        elif day == current_day:
            icon = "📖"
        else:
            icon = "⬜"

        builder.button(
            text=f"{icon} Օր {day}",
            callback_data=(
                f"plan_history_day:"
                f"{plan_id}:{day}"
            ),
        )

    builder.adjust(2)

    navigation = []

    if offset > 0:
        previous_offset = max(
            0,
            offset - page_size,
        )

        navigation.append(
            InlineKeyboardButton(
                text="⬅️ Նախորդ",
                callback_data=(
                    f"plan_history:"
                    f"{plan_id}:"
                    f"{previous_offset}"
                ),
            )
        )

    if end_day < total_days:
        next_offset = offset + page_size

        navigation.append(
            InlineKeyboardButton(
                text="Հաջորդ ➡️",
                callback_data=(
                    f"plan_history:"
                    f"{plan_id}:"
                    f"{next_offset}"
                ),
            )
        )

    if navigation:
        builder.row(*navigation)

    builder.row(
        InlineKeyboardButton(
            text="🔙 Վերադառնալ պլանին",
            callback_data=f"plan_open:{plan_id}",
        )
    )

    return builder.as_markup()


def plan_day_keyboard(
    plan_id: str,
    day: int,
    readings: list[dict],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for reading in readings:
        builder.button(
            text=(
                f"📖 {reading['book_name']} "
                f"{reading['chapter']}"
            ),
            callback_data=(
                f"plan_chapter:"
                f"{plan_id}:"
                f"{reading['book_id']}:"
                f"{reading['chapter']}"
            ),
        )

    builder.adjust(1)

    builder.row(
        InlineKeyboardButton(
            text="✅ Ավարտել այս օրը",
            callback_data=(
                f"plan_complete:"
                f"{plan_id}:"
                f"{day}"
            ),
        )
    )

    return builder.as_markup()


def plan_back_keyboard(
    plan_id: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="🔙 Վերադառնալ պլանին",
        callback_data=(
            f"plan_current:{plan_id}"
        ),
    )

    return builder.as_markup()


def split_message(
    text: str,
    max_length: int = 4000,
) -> list[str]:
    parts: list[str] = []
    current_part = ""

    for line in text.splitlines():
        candidate = (
            f"{current_part}\n{line}"
            .strip()
        )

        if len(candidate) <= max_length:
            current_part = candidate
        else:
            if current_part:
                parts.append(current_part)

            current_part = line

    if current_part:
        parts.append(current_part)

    return parts


async def show_current_plan_day(
    callback: CallbackQuery,
    plan_id: str,
) -> None:
    if callback.message is None:
        return

    plan = get_reading_plan(plan_id)

    if plan is None:
        await callback.answer(
            "Պլանը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    progress = (
        bible_service
        .get_reading_plan_progress(
            user_id=callback.from_user.id,
            plan_id=plan_id,
        )
    )

    if progress is None:
        await callback.answer(
            "Սկզբում սկսեք պլանը։",
            show_alert=True,
        )
        return

    total_days = len(plan["days"])

    current_day = progress["current_day"]
    completed_days = (
        progress["completed_days"]
    )

    if current_day > total_days:
        await callback.message.edit_text(
            text=(
                f"🎉 <b>{plan['title']}</b>\n\n"
                "Դուք ավարտել ես այս "
                "ընթերցման պլանը։\n\n"
                f"✅ {total_days}/{total_days} օր\n"
                "██████████ 100%"
            ),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    readings = plan["days"][
        current_day - 1
    ]

    reading_lines = [
        (
            f"📖 {reading['book_name']} "
            f"{reading['chapter']}"
        )
        for reading in readings
    ]

    bar = progress_bar(
        completed=completed_days,
        total=total_days,
    )

    percentage = int(
        completed_days
        / total_days
        * 100
    )

    await callback.message.edit_text(
        text=(
            f"<b>{plan['title']}</b>\n\n"
            f"📅 <b>Օր "
            f"{current_day}/{total_days}</b>\n\n"
            f"{bar} {percentage}%\n\n"
            "<b>Այսօր կարդա՝</b>\n\n"
            + "\n".join(reading_lines)
            + "\n\n"
            "Սեղմեք գլխի վրա՝ "
            "կարդալու համար 👇"
        ),
        reply_markup=plan_day_keyboard(
            plan_id=plan_id,
            day=current_day,
            readings=readings,
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.message(Command("plans"))
async def show_plans(
    message: Message,
) -> None:
    if message.from_user is None:
        return

    await message.answer(
        text=get_plans_menu_text(
            user_id=message.from_user.id,
        ),
        reply_markup=plans_menu_keyboard(),
        parse_mode="HTML",
    )


@router.callback_query(
    F.data.startswith("plan_open:")
)
async def open_plan(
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

    plan = get_reading_plan(plan_id)

    if plan is None:
        await callback.answer(
            "Պլանը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    progress = (
        bible_service
        .get_reading_plan_progress(
            user_id=callback.from_user.id,
            plan_id=plan_id,
        )
    )

    total_days = len(plan["days"])

    if (
        progress is not None
        and progress["current_day"] > total_days
    ):
        await callback.message.edit_text(
            text=(
                f"<b>{plan['title']}</b>\n\n"
                f"{plan['description']}\n\n"
                "🎉 Այս պլանն արդեն ավարտել ես։\n\n"
                "✅ 100%"
            ),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    started = progress is not None

    is_active = True
    reminder_enabled = False

    if progress is not None:
        is_active = progress["is_active"]
        reminder_enabled = progress[
            "reminder_enabled"
        ]

    extra_text = ""

    if progress is not None:
        status = (
            "▶️ Ակտիվ"
            if progress["is_active"]
            else "⏸ Դադարեցված"
        )

        extra_text = (
            "\n\n"
            f"📍 Այժմ՝ Օր "
            f"{progress['current_day']}/"
            f"{total_days}\n"
            f"✅ Ավարտված՝ "
            f"{progress['completed_days']} օր\n"
            f"{status}"
        )

    await callback.message.edit_text(
        text=(
            f"<b>{plan['title']}</b>\n\n"
            f"{plan['description']}"
            f"{extra_text}"
        ),
        reply_markup=plan_intro_keyboard(
            plan_id=plan_id,
            started=started,
            is_active=is_active,
            reminder_enabled=reminder_enabled,
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("plan_start:")
)
async def start_plan(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    plan = get_reading_plan(plan_id)

    if plan is None:
        await callback.answer(
            "Պլանը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    started_now = (
        bible_service.start_reading_plan(
            user_id=callback.from_user.id,
            plan_id=plan_id,
        )
    )

    await show_current_plan_day(
        callback=callback,
        plan_id=plan_id,
    )

    if (
        started_now
        and callback.message is not None
    ):
        await callback.message.answer(
            text=(
                "🔔 <b>Կցանկանա՞ս, որ ամեն օր "
                "հիշեցնեմ շարունակել այս պլանը։</b>\n\n"
                "Հիշեցումը կմիանա միայն Ձեր "
                "համաձայնությունից հետո։"
            ),
            reply_markup=(
                plan_reminder_question_keyboard(
                    plan_id=plan_id,
                )
            ),
            parse_mode="HTML",
        )


@router.callback_query(
    F.data.startswith("plan_current:")
)
async def current_plan(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    await show_current_plan_day(
        callback=callback,
        plan_id=plan_id,
    )


@router.callback_query(
    F.data.startswith("plan_complete:")
)
async def complete_plan_day(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        plan_id,
        day_text,
    ) = callback.data.split(":")

    try:
        day = int(day_text)

    except ValueError:
        await callback.answer(
            "Օրը սխալ է։",
            show_alert=True,
        )
        return

    plan = get_reading_plan(plan_id)

    if plan is None:
        await callback.answer(
            "Պլանը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    completed = (
        bible_service
        .complete_reading_plan_day(
            user_id=callback.from_user.id,
            plan_id=plan_id,
            expected_day=day,
        )
    )

    if not completed:
        await callback.answer(
            "Այս օրն արդեն ավարտված է։",
            show_alert=True,
        )
        return

    streak = bible_service.get_reading_streak(
        user_id=callback.from_user.id,
    )

    current_streak = streak[
        "current_streak"
    ]

    best_streak = streak[
        "best_streak"
    ]

    milestone = get_streak_milestone(
        current_streak=current_streak,
    )

    streak_text = (
        f"🔥 Շարունակական ընթերցում՝ "
        f"<b>{current_streak} օր</b>\n"
        f"🏆 Լավագույն արդյունք՝ "
        f"<b>{best_streak} օր</b>"
    )

    if milestone:
        streak_text += (
            "\n\n"
            + milestone
        )

    total_days = len(
        plan["days"]
    )

    # Եթե պլանի վերջին օրն է
    if day >= total_days:
        await callback.message.edit_text(
            text=(
                f"🎉 <b>{plan['title']}</b>\n\n"
                "Շնորհավորում եմ։ "
                "Դուք ավարտեցիր ամբողջ պլանը։\n\n"
                f"✅ {total_days}/{total_days} օր\n"
                "██████████ 100%\n\n"
                f"{streak_text}"
            ),
            parse_mode="HTML",
        )

        await callback.answer(
            "🎉 Պլանն ավարտված է"
        )
        return

    # Սովորական օրվա ավարտ
    await callback.message.answer(
        text=(
            f"✅ <b>Օր {day} ավարտված է</b>\n\n"
            f"{streak_text}"
        ),
        parse_mode="HTML",
    )

    await show_current_plan_day(
        callback=callback,
        plan_id=plan_id,
    )


@router.callback_query(
    F.data.startswith("plan_chapter:")
)
async def open_plan_chapter(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        plan_id,
        book_id_text,
        chapter_text,
    ) = callback.data.split(":")

    book_id = int(book_id_text)
    chapter = int(chapter_text)

    book_name = BOOK_ID_TO_NAME.get(
        book_id
    )

    if book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    verses = bible_service.get_chapter(
        book_name=book_name,
        chapter=chapter,
    )

    if not verses:
        await callback.answer(
            "Գլուխը չգտա։",
            show_alert=True,
        )
        return

    display_book_name = (
        book_name[:1].upper()
        + book_name[1:]
    )

    lines = [
        f"{item['verse']}. {item['text']}"
        for item in verses
    ]

    chapter_content = (
        f"📖 <b>{display_book_name} "
        f"{chapter}</b>\n\n"
        + "\n\n".join(lines)
    )

    parts = split_message(
        chapter_content
    )

    for index, part in enumerate(parts):
        if index == 0:
            await callback.message.answer(
                text=part,
                reply_markup=plan_back_keyboard(
                    plan_id=plan_id,
                ),
                parse_mode="HTML",
            )
        else:
            await callback.message.answer(
                text=part,
                parse_mode="HTML",
            )

    await callback.answer()

@router.callback_query(
    F.data.startswith("plan_pause:")
)
async def pause_plan(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    bible_service = create_bible_service()

    bible_service.pause_reading_plan(
        user_id=callback.from_user.id,
        plan_id=plan_id,
    )

    await callback.answer(
        "⏸ Պլանը դադարեցվեց"
    )

    if callback.message is not None:
        plan = get_reading_plan(plan_id)

        if plan is not None:
            await callback.message.edit_text(
                text=(
                    f"<b>{plan['title']}</b>\n\n"
                    "⏸ Պլանը դադարեցված է։\n\n"
                    "Ձեր առաջընթացը պահպանված է։"
                ),
                reply_markup=plan_intro_keyboard(
                    plan_id=plan_id,
                    started=True,
                    is_active=False,
                ),
                parse_mode="HTML",
            )


@router.callback_query(
    F.data.startswith("plan_resume:")
)
async def resume_plan(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    bible_service = create_bible_service()

    bible_service.resume_reading_plan(
        user_id=callback.from_user.id,
        plan_id=plan_id,
    )

    await callback.answer(
        "▶️ Պլանը շարունակվում է"
    )

    await show_current_plan_day(
        callback=callback,
        plan_id=plan_id,
    )

def restart_confirmation_keyboard(
    plan_id: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✅ Այո, սկսել սկզբից",
            callback_data=(
                f"plan_restart_confirm:{plan_id}"
            ),
        ),
        InlineKeyboardButton(
            text="❌ Չեղարկել",
            callback_data=(
                f"plan_open:{plan_id}"
            ),
        ),
    )

    return builder.as_markup()

@router.callback_query(
    F.data.startswith("plan_restart:")
)
async def restart_plan_question(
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

    plan = get_reading_plan(plan_id)

    if plan is None:
        return

    await callback.message.edit_text(
        text=(
            "⚠️ <b>Սկսե՞լ պլանը սկզբից</b>\n\n"
            f"{plan['title']}\n\n"
            "Ձեր ներկայիս առաջընթացը կզրոյացվի։"
        ),
        reply_markup=restart_confirmation_keyboard(
            plan_id
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith(
        "plan_restart_confirm:"
    )
)
async def restart_plan_confirm(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, plan_id = callback.data.split(
        ":",
        maxsplit=1,
    )

    bible_service = create_bible_service()

    bible_service.restart_reading_plan(
        user_id=callback.from_user.id,
        plan_id=plan_id,
    )

    await callback.answer(
        "🔄 Պլանը սկսվեց սկզբից"
    )

    await show_current_plan_day(
        callback=callback,
        plan_id=plan_id,
    )    

@router.callback_query(
    F.data == "plans_menu"
)
async def show_plans_menu(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    await callback.message.edit_text(
        text=get_plans_menu_text(
            user_id=callback.from_user.id,
        ),
        reply_markup=plans_menu_keyboard(),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data == "plans_all"
)
async def show_all_plans(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    await callback.message.edit_text(
        text=(
            "📚 <b>Բոլոր պլանները</b>\n\n"
            "Ընտրեք ընթերցման պլանը 👇"
        ),
        reply_markup=all_plans_keyboard(),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data == "plans_mine"
)
async def show_my_plans(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    bible_service = create_bible_service()

    started_plans = (
        bible_service
        .get_started_reading_plans(
            user_id=callback.from_user.id,
        )
    )
    active_plans = []

    for progress in started_plans:
        plan = get_reading_plan(
            progress["plan_id"]
        )

        if plan is None:
            continue

        total_days = len(
            plan["days"]
        )

        if (
            progress["current_day"] <= total_days
            and progress["is_active"]
        ):
            active_plans.append(
                progress
            )

    if not active_plans:
        builder = InlineKeyboardBuilder()

        builder.button(
            text="📚 Տեսնել բոլոր պլանները",
            callback_data="plans_all",
        )

        builder.button(
            text="⏸ Դադարեցված պլանները",
            callback_data="plans_paused",
        )

        builder.button(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )

        builder.adjust(1)

        await callback.message.edit_text(
            text=(
                "▶️ <b>Իմ պլանները</b>\n\n"
                "Այս պահին ակտիվ ընթերցման "
                "պլան չունեք։"
            ),
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    await callback.message.edit_text(
        text=(
            "▶️ <b>Իմ պլանները</b>\n\n"
            "Այստեղ են միայն այն պլանները, "
            "որոնք այս պահին անցնում ես։"
        ),
        reply_markup=my_plans_keyboard(
            started_plans=active_plans,
        ),
        parse_mode="HTML",
    )

    await callback.answer()    

@router.callback_query(
    F.data.startswith("plan_history:")
)
async def show_plan_history(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        plan_id,
        offset_text,
    ) = callback.data.split(":")

    try:
        offset = int(offset_text)
    except ValueError:
        offset = 0

    plan = get_reading_plan(
        plan_id
    )

    if plan is None:
        await callback.answer(
            "Պլանը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    progress = (
        bible_service
        .get_reading_plan_progress(
            user_id=callback.from_user.id,
            plan_id=plan_id,
        )
    )

    if progress is None:
        await callback.answer(
            "Այս պլանը դեռ չեք սկսել։",
            show_alert=True,
        )
        return

    total_days = len(
        plan["days"]
    )

    current_day = progress[
        "current_day"
    ]

    completed_days = progress[
        "completed_days"
    ]

    percentage = int(
        completed_days
        / total_days
        * 100
    )

    bar = progress_bar(
        completed=completed_days,
        total=total_days,
    )

    await callback.message.edit_text(
        text=(
            f"<b>{plan['title']}</b>\n\n"
            "📅 <b>Օրերի պատմություն</b>\n\n"
            f"{bar} {percentage}%\n\n"
            f"✅ Ավարտված՝ "
            f"{completed_days}/{total_days}\n\n"
            "✅ ավարտված օր\n"
            "📖 ընթացիկ օր\n"
            "⬜ դեռ չկարդացված"
        ),
        reply_markup=plan_history_keyboard(
            plan_id=plan_id,
            current_day=current_day,
            completed_days=completed_days,
            total_days=total_days,
            offset=offset,
        ),
        parse_mode="HTML",
    )

    await callback.answer()

@router.callback_query(
    F.data.startswith("plan_history_day:")
)
async def show_history_day(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        plan_id,
        day_text,
    ) = callback.data.split(":")

    try:
        day = int(day_text)
    except ValueError:
        return

    plan = get_reading_plan(
        plan_id
    )

    if plan is None:
        return

    total_days = len(
        plan["days"]
    )

    if day < 1 or day > total_days:
        return

    bible_service = create_bible_service()

    progress = (
        bible_service
        .get_reading_plan_progress(
            user_id=callback.from_user.id,
            plan_id=plan_id,
        )
    )

    if progress is None:
        return

    readings = plan["days"][
        day - 1
    ]

    reading_lines = [
        (
            f"📖 {reading['book_name']} "
            f"{reading['chapter']}"
        )
        for reading in readings
    ]

    if day <= progress["completed_days"]:
        status = "✅ Ավարտված"

    elif day == progress["current_day"]:
        status = "📖 Ընթացիկ օր"

    else:
        status = "⬜ Դեռ չկարդացված"

    builder = InlineKeyboardBuilder()

    for reading in readings:
        builder.button(
            text=(
                f"📖 {reading['book_name']} "
                f"{reading['chapter']}"
            ),
            callback_data=(
                f"plan_chapter:"
                f"{plan_id}:"
                f"{reading['book_id']}:"
                f"{reading['chapter']}"
            ),
        )

    builder.adjust(1)

    history_offset = (
        (day - 1) // 10
    ) * 10

    builder.row(
        InlineKeyboardButton(
            text="🔙 Օրերի պատմություն",
            callback_data=(
                f"plan_history:"
                f"{plan_id}:"
                f"{history_offset}"
            ),
        )
    )

    await callback.message.edit_text(
        text=(
            f"<b>{plan['title']}</b>\n\n"
            f"📅 <b>Օր {day}/"
            f"{total_days}</b>\n"
            f"{status}\n\n"
            "<b>Ընթերցում՝</b>\n\n"
            + "\n".join(reading_lines)
        ),
        reply_markup=builder.as_markup(),
        parse_mode="HTML",
    )

    await callback.answer()

@router.callback_query(
    F.data == "plans_completed"
)
async def show_completed_plans(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    bible_service = create_bible_service()

    started_plans = (
        bible_service
        .get_started_reading_plans(
            user_id=callback.from_user.id,
        )
    )

    completed_plans = []

    for progress in started_plans:
        plan = get_reading_plan(
            progress["plan_id"]
        )

        if plan is None:
            continue

        total_days = len(
            plan["days"]
        )

        if progress["current_day"] > total_days:
            completed_plans.append(
                progress
            )

    if not completed_plans:
        builder = InlineKeyboardBuilder()

        builder.button(
            text="📚 Տեսնել բոլոր պլանները",
            callback_data="plans_all",
        )

        builder.button(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )

        builder.adjust(1)

        await callback.message.edit_text(
            text=(
                "🏆 <b>Ավարտված պլանները</b>\n\n"
                "Դեռ ոչ մի ընթերցման պլան "
                "ամբողջությամբ չեք ավարտել։"
            ),
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    await callback.message.edit_text(
        text=(
            "🏆 <b>Ավարտված պլանները</b>\n\n"
            f"Ավարտել եք "
            f"<b>{len(completed_plans)}</b> պլան։ 🎉\n\n"
            "Ընտրեք պլանը՝ մանրամասները "
            "տեսնելու համար։"
        ),
        reply_markup=completed_plans_keyboard(
            completed_plans=completed_plans,
        ),
        parse_mode="HTML",
    )

    await callback.answer()

@router.callback_query(
    F.data == "plans_paused"
)
async def show_paused_plans(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    bible_service = create_bible_service()

    started_plans = (
        bible_service
        .get_started_reading_plans(
            user_id=callback.from_user.id,
        )
    )

    paused_plans = []

    for progress in started_plans:
        plan = get_reading_plan(
            progress["plan_id"]
        )

        if plan is None:
            continue

        total_days = len(
            plan["days"]
        )

        if (
            progress["current_day"] <= total_days
            and not progress["is_active"]
        ):
            paused_plans.append(
                progress
            )

    if not paused_plans:
        builder = InlineKeyboardBuilder()

        builder.button(
            text="▶️ Իմ պլանները",
            callback_data="plans_mine",
        )

        builder.button(
            text="🔙 Վերադառնալ",
            callback_data="plans_menu",
        )

        builder.adjust(1)

        await callback.message.edit_text(
            text=(
                "⏸ <b>Դադարեցված պլանները</b>\n\n"
                "Դադարեցված ընթերցման պլաններ չունեք։"
            ),
            reply_markup=builder.as_markup(),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    await callback.message.edit_text(
        text=(
            "⏸ <b>Դադարեցված պլանները</b>\n\n"
            "Այստեղ են այն պլանները, որոնք "
            "դադարեցրել եք։\n\n"
            "Ընտրեք պլանը՝ այն շարունակելու համար։"
        ),
        reply_markup=my_plans_keyboard(
            started_plans=paused_plans,
        ),
        parse_mode="HTML",
    )

    await callback.answer() 