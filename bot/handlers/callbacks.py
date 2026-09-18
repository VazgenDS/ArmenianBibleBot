from aiogram import F, Router
from aiogram.types import CallbackQuery

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from services.book_names import BOOK_ID_TO_NAME

from bot.keyboards.verse_keyboard import (
    chapter_keyboard,
    verse_keyboard,
)


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(repository=repository)


def split_message(
    text: str,
    max_length: int = 4000,
) -> list[str]:
    parts: list[str] = []
    current_part = ""

    for line in text.splitlines():
        candidate = f"{current_part}\n{line}".strip()

        if len(candidate) <= max_length:
            current_part = candidate
        else:
            if current_part:
                parts.append(current_part)

            current_part = line

    if current_part:
        parts.append(current_part)

    return parts


def get_display_book_name(
    book_id: int,
) -> str | None:
    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        return None

    return book_name[:1].upper() + book_name[1:]


def build_share_text(
    display_book_name: str,
    chapter: int,
    verse: int,
    verse_content: str,
) -> str:
    return (
        f"📖 {display_book_name} "
        f"{chapter}:{verse}\n\n"
        f"{verse_content}"
    )


async def edit_verse_message(
    callback: CallbackQuery,
    book_id: int,
    chapter: int,
    verse: int,
) -> bool:
    bible_service = create_bible_service()

    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return False

    verse_content = bible_service.get_verse_text(
        book_name=book_name,
        chapter=chapter,
        verse=verse,
    )

    if verse_content is None:
        return False

    display_book_name = get_display_book_name(
        book_id
    )

    if display_book_name is None:
        return False

    is_favorite = bible_service.is_favorite(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    share_text = build_share_text(
        display_book_name=display_book_name,
        chapter=chapter,
        verse=verse,
        verse_content=verse_content,
    )

    bot_info = await callback.bot.get_me()
    bot_username = bot_info.username

    if callback.message is not None:
        await callback.message.edit_text(
            text=share_text,
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                is_favorite=is_favorite,
                share_text=share_text,
                bot_username=bot_username,
            ),
        )

    return True


@router.callback_query(
    F.data.startswith("prev:")
)
async def show_previous_verse(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    bible_service = create_bible_service()

    if verse > 1:
        target_chapter = chapter
        target_verse = verse - 1

    else:
        previous_chapter = chapter - 1

        if previous_chapter < 1:
            await callback.answer(
                "Սա գրքի առաջին համարն է։",
                show_alert=True,
            )
            return

        last_verse = (
            bible_service.get_last_verse_number(
                book_id=book_id,
                chapter=previous_chapter,
            )
        )

        if last_verse is None:
            await callback.answer(
                "Նախորդ գլուխը չգտա։",
                show_alert=True,
            )
            return

        target_chapter = previous_chapter
        target_verse = last_verse

    was_shown = await edit_verse_message(
        callback=callback,
        book_id=book_id,
        chapter=target_chapter,
        verse=target_verse,
    )

    if not was_shown:
        await callback.answer(
            "Նախորդ համարը չգտա։",
            show_alert=True,
        )
        return

    await callback.answer()


@router.callback_query(
    F.data.startswith("next:")
)
async def show_next_verse(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    bible_service = create_bible_service()

    next_verse = verse + 1

    was_shown = await edit_verse_message(
        callback=callback,
        book_id=book_id,
        chapter=chapter,
        verse=next_verse,
    )

    if was_shown:
        await callback.answer()
        return

    next_chapter = chapter + 1

    if not bible_service.chapter_exists(
        book_id=book_id,
        chapter=next_chapter,
    ):
        await callback.answer(
            "Սա գրքի վերջին համարն է։",
            show_alert=True,
        )
        return

    was_shown = await edit_verse_message(
        callback=callback,
        book_id=book_id,
        chapter=next_chapter,
        verse=1,
    )

    if not was_shown:
        await callback.answer(
            "Հաջորդ գլուխը չգտա։",
            show_alert=True,
        )
        return

    await callback.answer()


@router.callback_query(
    F.data.startswith("chapter:")
)
async def show_chapter(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    bible_service = create_bible_service()

    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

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

    display_book_name = get_display_book_name(
        book_id
    )

    chapter_lines = [
        f"{item['verse']}. {item['text']}"
        for item in verses
    ]

    chapter_text_content = (
        f"📖 {display_book_name} {chapter}\n\n"
        + "\n\n".join(chapter_lines)
    )

    message_parts = split_message(
        chapter_text_content
    )

    if callback.message is not None:
        await callback.message.edit_text(
            text=message_parts[0],
            reply_markup=chapter_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
            ),
        )

        for index, part in enumerate(
            message_parts[1:],
            start=2,
        ):
            await callback.message.answer(
                f"{part}\n\n"
                f"Մաս {index}/{len(message_parts)}"
            )

    await callback.answer()


@router.callback_query(
    F.data.startswith("verse:")
)
async def return_to_verse(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    was_shown = await edit_verse_message(
        callback=callback,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    if not was_shown:
        await callback.answer(
            "Համարը չգտա։",
            show_alert=True,
        )
        return

    await callback.answer()


@router.callback_query(
    F.data.startswith("search_verse:")
)
async def show_search_verse(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    bible_service = create_bible_service()

    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

    verse_content = bible_service.get_verse_text(
        book_name=book_name,
        chapter=chapter,
        verse=verse,
    )

    if verse_content is None:
        await callback.answer(
            "Համարը չգտա։",
            show_alert=True,
        )
        return

    display_book_name = get_display_book_name(
        book_id
    )

    if display_book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

    is_favorite = bible_service.is_favorite(
        user_id=callback.from_user.id,
        book_id=book_id,
        chapter=chapter,
        verse=verse,
    )

    share_text = build_share_text(
        display_book_name=display_book_name,
        chapter=chapter,
        verse=verse,
        verse_content=verse_content,
    )

    bot_info = await callback.bot.get_me()
    bot_username = bot_info.username

    if callback.message is not None:
        await callback.message.answer(
            text=share_text,
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                is_favorite=is_favorite,
                share_text=share_text,
                bot_username=bot_username,
            ),
        )

    await callback.answer()


@router.callback_query(
    F.data.startswith("favorite:")
)
async def toggle_favorite(
    callback: CallbackQuery,
) -> None:
    if callback.data is None:
        return

    _, book_id_text, chapter_text, verse_text = (
        callback.data.split(":")
    )

    book_id = int(book_id_text)
    chapter = int(chapter_text)
    verse = int(verse_text)

    user_id = callback.from_user.id

    bible_service = create_bible_service()

    book_name = BOOK_ID_TO_NAME.get(book_id)

    if book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

    verse_content = bible_service.get_verse_text(
        book_name=book_name,
        chapter=chapter,
        verse=verse,
    )

    if verse_content is None:
        await callback.answer(
            "Համարը չգտա։",
            show_alert=True,
        )
        return

    display_book_name = get_display_book_name(
        book_id
    )

    if display_book_name is None:
        await callback.answer(
            "Գիրքը չգտա։",
            show_alert=True,
        )
        return

    share_text = build_share_text(
        display_book_name=display_book_name,
        chapter=chapter,
        verse=verse,
        verse_content=verse_content,
    )

    bot_info = await callback.bot.get_me()
    bot_username = bot_info.username

    is_favorite = bible_service.is_favorite(
        user_id=user_id,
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

    if is_favorite:
        bible_service.remove_favorite(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

        new_state = False
        notification = (
            "💔 Համարը հեռացվեց սիրելիներից"
        )

    else:
        bible_service.add_favorite(
            user_id=user_id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

        new_state = True
        notification = (
            "❤️ Համարը պահպանվեց"
        )

    if callback.message is not None:
        await callback.message.edit_reply_markup(
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                is_favorite=new_state,
                has_note=has_note,
                share_text=share_text,
                bot_username=bot_username,
            )
        )

    await callback.answer(notification)