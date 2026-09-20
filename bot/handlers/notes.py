from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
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

from bot.states import NoteState
from bot.keyboards.verse_keyboard import verse_keyboard


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


def get_display_book_name(
    book_id: int,
) -> str:
    book_name = BOOK_ID_TO_NAME.get(
        book_id,
        "Անհայտ գիրք",
    )

    return (
        book_name[:1].upper()
        + book_name[1:]
    )


def note_actions_keyboard(
    book_id: int,
    chapter: int,
    verse: int,
    source_message_id: int,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.row(
        InlineKeyboardButton(
            text="✏️ Խմբագրել",
            callback_data=(
                f"note_edit:"
                f"{book_id}:"
                f"{chapter}:"
                f"{verse}:"
                f"{source_message_id}"
            ),
        ),
        InlineKeyboardButton(
            text="🗑 Ջնջել",
            callback_data=(
                f"note_delete:"
                f"{book_id}:"
                f"{chapter}:"
                f"{verse}:"
                f"{source_message_id}"
            ),
        ),
    )

    return builder.as_markup()


def notes_list_keyboard(
    notes: list[dict],
    offset: int = 0,
    has_more: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for note in notes:
        builder.button(
            text=(
                f"📖 {note['book_name']} "
                f"{note['chapter']}:{note['verse']}"
            ),
            callback_data=(
                f"notes_view:{note['book_id']}:"
                f"{note['chapter']}:"
                f"{note['verse']}"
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
                    f"notes_page:{previous_offset}"
                ),
            )
        )

    if has_more:
        next_offset = offset + 10

        pagination_buttons.append(
            InlineKeyboardButton(
                text="Հաջորդ 10 ➡️",
                callback_data=(
                    f"notes_page:{next_offset}"
                ),
            )
        )

    if pagination_buttons:
        builder.row(*pagination_buttons)

    return builder.as_markup()


async def refresh_verse_keyboard(
    callback: CallbackQuery,
    source_message_id: int,
    book_id: int,
    chapter: int,
    verse: int,
) -> None:
    if source_message_id == 0:
        return

    if callback.message is None:
        return

    bible_service = create_bible_service()

    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        return

    verse_content = bible_service.get_verse_text(
        book_name=book_name,
        chapter=chapter,
        verse=verse,
    )

    if verse_content is None:
        return

    display_book_name = get_display_book_name(
        book_id
    )

    is_favorite = bible_service.is_favorite(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    has_note = bible_service.has_note(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    share_text = (
        f"📖 {display_book_name} "
        f"{chapter}:{verse}\n\n"
        f"{verse_content}"
    )

    bot_info = await callback.bot.get_me()
    bot_username = bot_info.username

    try:
        await callback.bot.edit_message_reply_markup(
            chat_id=callback.message.chat.id,
            message_id=source_message_id,
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                is_favorite=is_favorite,
                has_note=has_note,
                share_text=share_text,
                bot_username=bot_username,
            ),
        )
    except Exception:
        pass


async def send_notes_list(
    message: Message,
    user_id: int,
) -> None:
    bible_service = create_bible_service()

    page_size = 10

    all_notes = bible_service.get_notes(
        user_id=user_id,
        limit=page_size + 1,
        offset=0,
    )

    has_more = len(all_notes) > page_size
    notes = all_notes[:page_size]

    if not notes:
        await message.answer(
            "📝 Դեռ անձնական նշումներ չունեք։\n\n"
            "Բացեք որևէ համար և սեղմեք "
            "«📝 Նշում» կոճակը։"
        )
        return

    await message.answer(
        text=(
            "📝 <b>Իմ նշումները</b>\n\n"
            f"Ցուցադրվում են 1–{len(notes)}։\n\n"
            "Ընտրեք համարը՝ նշումը բացելու համար։"
        ),
        reply_markup=notes_list_keyboard(
            notes=notes,
            offset=0,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )


@router.callback_query(
    F.data.startswith("note:")
)
async def open_note(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    source_message_id = (
        callback.message.message_id
    )

    bible_service = create_bible_service()

    existing_note = bible_service.get_note(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    display_book_name = (
        get_display_book_name(book_id)
    )

    if existing_note:
        await callback.message.answer(
            text=(
                "📝 <b>Ձեր նշումը</b>\n\n"
                f"📖 {display_book_name} "
                f"{chapter}:{verse}\n\n"
                f"{existing_note}"
            ),
            reply_markup=note_actions_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                source_message_id=(
                    source_message_id
                ),
            ),
            parse_mode="HTML",
        )

        await callback.answer()
        return

    await state.update_data(
        book_id=book_id,
        chapter=chapter,
        verse=verse,
        source_message_id=source_message_id,
    )

    await state.set_state(
        NoteState.waiting_for_note
    )

    await callback.message.answer(
        f"📝 <b>Նոր նշում</b>\n\n"
        f"📖 {display_book_name} "
        f"{chapter}:{verse}\n\n"
        "Գրեք Ձեր նշումը 👇\n\n"
        "Չեղարկելու համար՝ /cancel",
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("note_edit:")
)
async def edit_note(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        book_id_text,
        chapter_text,
        verse_text,
        source_message_id_text,
    ) = callback.data.split(":")

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    source_message_id = int(
        source_message_id_text
    )

    await state.update_data(
        book_id=book_id,
        chapter=chapter,
        verse=verse,
        source_message_id=source_message_id,
    )

    await state.set_state(
        NoteState.waiting_for_note
    )

    display_book_name = (
        get_display_book_name(book_id)
    )

    await callback.message.answer(
        f"✏️ <b>Խմբագրել նշումը</b>\n\n"
        f"📖 {display_book_name} "
        f"{chapter}:{verse}\n\n"
        "Գրեք նոր տարբերակը 👇\n\n"
        "Չեղարկելու համար՝ /cancel",
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("note_delete:")
)
async def delete_note(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        book_id_text,
        chapter_text,
        verse_text,
        source_message_id_text,
    ) = callback.data.split(":")

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    source_message_id = int(
        source_message_id_text
    )

    bible_service = create_bible_service()

    bible_service.delete_note(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    display_book_name = (
        get_display_book_name(book_id)
    )

    await callback.message.edit_text(
        "🗑 <b>Նշումը ջնջվեց։</b>\n\n"
        f"📖 {display_book_name} "
        f"{chapter}:{verse}",
        parse_mode="HTML",
    )

    await refresh_verse_keyboard(
        callback=callback,
        source_message_id=source_message_id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    await callback.answer(
        "🗑 Նշումը ջնջվեց"
    )


@router.message(
    NoteState.waiting_for_note,
    Command("cancel"),
)
async def cancel_note(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()

    await message.answer(
        "❌ Նշումը չեղարկվեց։"
    )


@router.message(
    NoteState.waiting_for_note
)
async def save_note(
    message: Message,
    state: FSMContext,
) -> None:
    if not message.text:
        await message.answer(
            "📝 Նշումը պետք է տեքստ լինի։"
        )
        return

    if message.from_user is None:
        return

    note_text = message.text.strip()

    if not note_text:
        await message.answer(
            "Գրեք նշման տեքստը։"
        )
        return

    data = await state.get_data()

    book_id = data.get("book_id")
    chapter = data.get("chapter")
    verse = data.get("verse")
    source_message_id = data.get(
        "source_message_id"
    )

    if (
        book_id is None
        or chapter is None
        or verse is None
    ):
        await state.clear()

        await message.answer(
            "Չհաջողվեց պահպանել նշումը։"
        )
        return

    bible_service = create_bible_service()

    bible_service.save_note(
        user_id=message.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
        note=note_text,
    )

    display_book_name = (
        get_display_book_name(book_id)
    )

    await state.clear()

    await message.answer(
        f"✅ <b>Նշումը պահպանվեց։</b>\n\n"
        f"📖 {display_book_name} "
        f"{chapter}:{verse}",
        parse_mode="HTML",
    )

    if source_message_id is not None:
        book_name = BOOK_ID_TO_NAME.get(
            book_id
        )

        if book_name is not None:
            verse_content = (
                bible_service.get_verse_text(
                    book_name=book_name,
                    chapter=chapter,
                    verse=verse,
                )
            )

            if verse_content is not None:
                is_favorite = (
                    bible_service.is_favorite(
                        user_id=message.from_user.id,
                        book_id=book_id,
                        chapter=chapter,
                        verse=verse,
                    )
                )

                share_text = (
                    f"📖 {display_book_name} "
                    f"{chapter}:{verse}\n\n"
                    f"{verse_content}"
                )

                bot_info = (
                    await message.bot.get_me()
                )

                try:
                    await message.bot.edit_message_reply_markup(
                        chat_id=message.chat.id,
                        message_id=source_message_id,
                        reply_markup=verse_keyboard(
                            book_id=book_id,
                            chapter=chapter,
                            verse=verse,
                            is_favorite=is_favorite,
                            has_note=True,
                            share_text=share_text,
                            bot_username=(
                                bot_info.username
                            ),
                        ),
                    )
                except Exception:
                    pass


@router.message(Command("notes"))
async def show_notes(
    message: Message,
) -> None:
    if message.from_user is None:
        return

    await send_notes_list(
        message=message,
        user_id=message.from_user.id,
    )


@router.callback_query(
    F.data == "menu:notes"
)
async def menu_notes(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    await send_notes_list(
        message=callback.message,
        user_id=callback.from_user.id,
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("notes_page:")
)
async def show_notes_page(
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

    all_notes = bible_service.get_notes(
        user_id=callback.from_user.id,
        limit=page_size + 1,
        offset=offset,
    )

    has_more = len(all_notes) > page_size
    notes = all_notes[:page_size]

    if not notes:
        await callback.answer(
            "Այլ նշումներ չկան։",
            show_alert=True,
        )
        return

    first_number = offset + 1
    last_number = offset + len(notes)

    await callback.message.edit_text(
        text=(
            "📝 <b>Իմ նշումները</b>\n\n"
            f"Ցուցադրվում են "
            f"{first_number}–{last_number}։\n\n"
            "Ընտրեք համարը՝ "
            "նշումը բացելու համար։"
        ),
        reply_markup=notes_list_keyboard(
            notes=notes,
            offset=offset,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data.startswith("notes_view:")
)
async def view_note_from_list(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    (
        _,
        book_id_text,
        chapter_text,
        verse_text,
    ) = callback.data.split(":")

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    bible_service = create_bible_service()

    note = bible_service.get_note(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    if note is None:
        await callback.answer(
            "Այս նշումը այլևս գոյություն չունի։",
            show_alert=True,
        )
        return

    display_book_name = get_display_book_name(
        book_id
    )

    await callback.message.answer(
        text=(
            "📝 <b>Ձեր նշումը</b>\n\n"
            f"📖 {display_book_name} "
            f"{chapter}:{verse}\n\n"
            f"{note}"
        ),
        reply_markup=note_actions_keyboard(
            book_id=book_id,
            chapter=chapter,
            verse=verse,
            source_message_id=0,
        ),
        parse_mode="HTML",
    )

    await callback.answer()
