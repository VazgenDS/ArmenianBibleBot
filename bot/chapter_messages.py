import asyncio
import logging
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from weakref import WeakValueDictionary

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import Message

from bot.keyboards.verse_keyboard import (
    ChapterViewNavigation,
    build_share_url,
    chapter_keyboard,
)
from services.bible_service import BibleService
from services.book_names import BOOK_ID_TO_NAME


logger = logging.getLogger(__name__)
_view_locks: WeakValueDictionary[tuple[int, int], asyncio.Lock] = WeakValueDictionary()


@dataclass
class ChapterView:
    book_id: int
    chapter: int
    message_ids: list[int]
    first_sent_at: float
    return_to: Sequence[int] | None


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
    previous: ChapterView | None = None,
) -> bool:
    book_name = BOOK_ID_TO_NAME.get(book_id)
    if book_name is None:
        return False

    verses = bible_service.get_chapter(book_name=book_name, chapter=chapter)
    if not verses:
        return False

    title = f"📖 {book_name[:1].upper()}{book_name[1:]} {chapter}"
    verse_lines = [f"{item['verse']}. {item['text']}" for item in verses]
    parts = split_message("\n".join([title, *verse_lines]))
    now = datetime.now(timezone.utc)
    if previous is not None and len(parts) < len(previous.message_ids):
        first_sent = datetime.fromtimestamp(previous.first_sent_at, timezone.utc)
        if now - first_sent >= timedelta(hours=48):
            return False

    bot = message.bot
    chat_id = message.chat.id
    bot_username = (await bot.me()).username
    if bot_username is None:
        raise RuntimeError("The Telegram bot username is unavailable")

    first_sent_at = now.timestamp()
    previous_ids: list[int] = []
    return_to = None
    if previous is not None:
        previous_ids = previous.message_ids
        first_sent_at = previous.first_sent_at
        return_to = previous.return_to
    elif return_verse is not None:
        previous_ids = [message.message_id]
        first_sent_at = message.date.timestamp()
        return_to = (chapter, return_verse)

    keyboard = chapter_keyboard(
        book_id=book_id,
        chapter=chapter,
        has_previous=chapter > 1 and bible_service.chapter_exists(book_id, chapter - 1),
        has_next=bible_service.chapter_exists(book_id, chapter + 1),
        return_to=return_to,
        share_url=build_share_url(
            title, bot_username, start_payload=f"chapter_{book_id}_{chapter}",
        ),
    )

    message_ids, reused_count = await write_chapter_parts(message, parts, previous_ids)
    view = ChapterView(book_id, chapter, message_ids, first_sent_at, return_to)
    bible_service.repository.save_chapter_view(
        chat_id, message_ids[-1], asdict(view), previous_ids[-1] if previous_ids else None,
    )
    await bot.edit_message_reply_markup(
        chat_id=chat_id, message_id=message_ids[-1], reply_markup=keyboard,
    )

    surplus = previous_ids[reused_count:]
    if surplus:
        try:
            await bot.delete_messages(chat_id=chat_id, message_ids=surplus)
        except TelegramBadRequest:
            logger.warning("Could not remove surplus chapter messages", exc_info=True)

    return True


async def write_chapter_parts(
    message: Message,
    parts: list[str],
    previous_ids: list[int],
) -> tuple[list[int], int]:
    bot = message.bot
    chat_id = message.chat.id
    message_ids = []
    reusable_count = min(len(parts), len(previous_ids))

    for index in range(reusable_count):
        message_id = previous_ids[index]
        try:
            await bot.edit_message_text(
                chat_id=chat_id, message_id=message_id, text=parts[index],
            )
        except TelegramBadRequest as error:
            if "message to edit not found" in error.message.casefold():
                # New messages appear at the bottom, so stop reusing old positions here.
                break
            if "message is not modified" not in error.message.casefold():
                raise
        message_ids.append(message_id)

    reused_count = len(message_ids)
    for part in parts[reused_count:]:
        sent = await message.answer(part)
        message_ids.append(sent.message_id)

    return message_ids, reused_count


async def navigate_chapter(
    message: Message,
    bible_service: BibleService,
    navigation: ChapterViewNavigation,
) -> bool:
    key = (message.chat.id, message.message_id)
    async with _view_locks.setdefault(key, asyncio.Lock()):
        saved = bible_service.repository.get_chapter_view(*key)
        if saved is None:
            return False

        view = ChapterView(**saved)
        if (
            view.book_id != navigation.book_id
            or view.chapter != navigation.source_chapter
            or abs(view.chapter - navigation.chapter) != 1
        ):
            return False

        return await send_chapter(
            message, bible_service, view.book_id, navigation.chapter, previous=view,
        )
