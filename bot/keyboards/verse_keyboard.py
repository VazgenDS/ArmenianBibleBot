from collections.abc import Sequence
from urllib.parse import quote

from aiogram.filters.callback_data import CallbackData
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from aiogram.utils.keyboard import InlineKeyboardBuilder


def build_share_url(
    text: str,
    bot_username: str,
    *,
    start_payload: str | None = None,
) -> str:
    bot_url = f"https://t.me/{bot_username}"
    if start_payload is not None:
        bot_url += f"?start={quote(start_payload, safe='')}"

    return (
        "https://t.me/share/url?"
        f"url={quote(bot_url, safe='')}"
        f"&text={quote(text, safe='')}"
    )


def verse_keyboard(
    book_id: int,
    chapter: int,
    verse: int,
    is_favorite: bool = False,
    has_note: bool = False,
    share_text: str | None = None,
    bot_username: str | None = None,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    builder.button(
        text="⬅️ Նախորդ",
        callback_data=f"prev:{book_id}:{chapter}:{verse}",
    )

    builder.button(
        text="📖 Գլուխ",
        callback_data=f"chapter:{book_id}:{chapter}:{verse}",
    )

    builder.button(
        text="➡️ Հաջորդ",
        callback_data=f"next:{book_id}:{chapter}:{verse}",
    )

    builder.adjust(3)

    builder.row(
        InlineKeyboardButton(
            text=(
                "❤️ Պահպանված"
                if is_favorite
                else "❤️ Պահպանել"
            ),
            callback_data=(
                f"favorite:{book_id}:{chapter}:{verse}"
            ),
        ),
        InlineKeyboardButton(
            text=(
                "📝 Իմ նշումը"
                if has_note
                else "📝 Նշում"
            ),
            callback_data=(
                f"note:{book_id}:{chapter}:{verse}"
            ),
        ),
    )

    if share_text and bot_username:
        builder.row(
            InlineKeyboardButton(
                text="📤 Կիսվել",
                url=build_share_url(
                    text=share_text,
                    bot_username=bot_username,
                ),
            )
        )

    return builder.as_markup()

class ChapterNavigation(CallbackData, prefix="chapter_nav"):
    book_id: int
    chapter: int


class ChapterViewNavigation(CallbackData, prefix="chapter_view"):
    book_id: int
    source_chapter: int
    chapter: int


def chapter_keyboard(
    book_id: int,
    chapter: int,
    *,
    has_previous: bool,
    has_next: bool,
    return_to: Sequence[int] | None,
    share_url: str,
) -> InlineKeyboardMarkup:
    navigation = []
    if has_previous:
        navigation.append(InlineKeyboardButton(
            text="⬅️ Նախորդ գլուխ",
            callback_data=ChapterViewNavigation(
                book_id=book_id, source_chapter=chapter, chapter=chapter - 1,
            ).pack(),
        ))
    if has_next:
        navigation.append(InlineKeyboardButton(
            text="Հաջորդ գլուխ ➡️",
            callback_data=ChapterViewNavigation(
                book_id=book_id, source_chapter=chapter, chapter=chapter + 1,
            ).pack(),
        ))

    builder = InlineKeyboardBuilder()
    if navigation:
        builder.row(*navigation)
    if return_to is not None:
        origin_chapter, origin_verse = return_to
        builder.row(InlineKeyboardButton(
            text="🔙 Վերադառնալ համարին",
            callback_data=f"verse:{book_id}:{origin_chapter}:{origin_verse}",
        ))
    builder.row(InlineKeyboardButton(text="📤 Կիսվել", url=share_url))
    return builder.as_markup()


def search_results_keyboard(
    results: list[dict],
    offset: int = 0,
    has_more: bool = False,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    for result in results:
        builder.button(
            text=(
                f"📖 {result['book_name']} "
                f"{result['chapter']}:{result['verse']}"
            ),
            callback_data=(
                f"search_verse:{result['book_id']}:"
                f"{result['chapter']}:"
                f"{result['verse']}"
            ),
        )

    builder.adjust(1)

    pagination_buttons: list[InlineKeyboardButton] = []

    if offset > 0:
        previous_offset = max(0, offset - 20)

        pagination_buttons.append(
            InlineKeyboardButton(
                text="⬅️ Նախորդ 20",
                callback_data=f"search_page:{previous_offset}",
            )
        )

    if has_more:
        next_offset = offset + 20

        pagination_buttons.append(
            InlineKeyboardButton(
                text="Ավելին ➡️",
                callback_data=f"search_page:{next_offset}",
            )
        )

    if pagination_buttons:
        builder.row(*pagination_buttons)

    return builder.as_markup()
