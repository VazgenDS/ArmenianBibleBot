from aiogram.types import Message

from bot.keyboards.verse_keyboard import chapter_keyboard
from services.bible_service import BibleService
from services.book_names import BOOK_ID_TO_NAME


def split_message(text: str, max_length: int = 4000) -> list[str]:
    parts = []
    while len(text) > max_length:
        line_break = text.rfind("\n", 0, max_length + 1)
        if line_break > 0:
            parts.append(text[:line_break])
            text = text[line_break + 1:]
        else:
            parts.append(text[:max_length])
            text = text[max_length:]
    if text:
        parts.append(text)
    return parts


async def send_chapter(
    message: Message,
    bible_service: BibleService,
    book_id: int,
    chapter: int,
    *,
    return_verse: int | None = None,
) -> bool:
    book_name = BOOK_ID_TO_NAME.get(book_id)
    if book_name is None:
        return False

    verses = bible_service.get_chapter(book_name=book_name, chapter=chapter)
    if not verses:
        return False

    display_name = book_name[:1].upper() + book_name[1:]
    verse_lines = [f"{item['verse']}. {item['text']}" for item in verses]
    parts = split_message("\n".join([f"📖 {display_name} {chapter}", *verse_lines]))
    keyboard = chapter_keyboard(
        book_id=book_id,
        chapter=chapter,
        has_previous=chapter > 1 and bible_service.chapter_exists(book_id, chapter - 1),
        has_next=bible_service.chapter_exists(book_id, chapter + 1),
        return_verse=return_verse,
    )

    last_index = len(parts) - 1
    for index, part in enumerate(parts):
        send = message.edit_text if index == 0 and return_verse is not None else message.answer
        await send(part, reply_markup=keyboard if index == last_index else None)

    return True
