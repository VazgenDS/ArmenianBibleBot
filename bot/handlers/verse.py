from aiogram import Router
from aiogram.types import Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from services.parser import (
    parse_chapter,
    parse_single_verse,
    parse_verse_range,
)

from services.book_names import (
    get_book_id,
    get_canonical_book_name,
)

from bot.keyboards.verse_keyboard import verse_keyboard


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


@router.message()
async def handle_verse_request(message: Message) -> None:
    if not message.text:
        return

    bible_service = create_bible_service()

    # 1. Համարների միջակայք՝ Հովհաննես 3:16-18
    range_request = parse_verse_range(message.text)

    if range_request is not None:
        if range_request.start_verse > range_request.end_verse:
            await message.answer(
                "Համարների միջակայքը սխալ է։\n\n"
                "Գրիր օրինակ՝ Հովհաննես 3:16-18"
            )
            return

        verses = bible_service.get_verse_range(
            book_name=range_request.book_name,
            chapter=range_request.chapter,
            start_verse=range_request.start_verse,
            end_verse=range_request.end_verse,
        )

        expected_count = (
            range_request.end_verse
            - range_request.start_verse
            + 1
        )

        if len(verses) != expected_count:
            await message.answer(
                "Այդ միջակայքը ամբողջությամբ չգտա։\n\n"
                "Ստուգիր գլուխը և համարները։"
            )
            return

        display_book_name = (
            get_canonical_book_name(range_request.book_name)
            or range_request.book_name
        )

        verse_lines = [
            f"{item['verse']}. {item['text']}"
            for item in verses
        ]

        response_text = (
            f"📖 {display_book_name} "
            f"{range_request.chapter}:"
            f"{range_request.start_verse}-"
            f"{range_request.end_verse}\n\n"
            + "\n\n".join(verse_lines)
        )

        message_parts = split_message(response_text)

        for index, part in enumerate(
            message_parts,
            start=1,
        ):
            if len(message_parts) > 1:
                part = (
                    f"{part}\n\n"
                    f"Մաս {index}/{len(message_parts)}"
                )

            await message.answer(part)

        return

    # 2. Մեկ համար՝ Հովհաննես 3:16
    verse_request = parse_single_verse(message.text)

    if verse_request is not None:
        verse_text = bible_service.get_verse_text(
            book_name=verse_request.book_name,
            chapter=verse_request.chapter,
            verse=verse_request.verse,
        )

        if verse_text is None:
            await message.answer(
                "Այդ համարը չգտա տվյալների բազայում։"
            )
            return

        display_book_name = (
            get_canonical_book_name(verse_request.book_name)
            or verse_request.book_name
        )

        book_id = get_book_id(
            verse_request.book_name
        )

        if book_id is None:
            await message.answer(
                "Գիրքը չգտա։"
            )
            return

        is_favorite = False

        if message.from_user is not None:
            is_favorite = bible_service.is_favorite(
                user_id=message.from_user.id,
                book_id=book_id,
                chapter=verse_request.chapter,
                verse=verse_request.verse,
            )

        has_note = False

        if message.from_user is not None:
            has_note = bible_service.has_note(
                user_id=message.from_user.id,
                book_id=book_id,
                chapter=verse_request.chapter,
                verse=verse_request.verse,
            )    

        share_text = (
            f"📖 {display_book_name} "
            f"{verse_request.chapter}:"
            f"{verse_request.verse}\n\n"
            f"{verse_text}"
        )
        
        bot_info = await message.bot.get_me()
        bot_username = bot_info.username    

        await message.answer(
            text=(
                f"📖 {display_book_name} "
                f"{verse_request.chapter}:"
                f"{verse_request.verse}\n\n"
                f"{verse_text}"
            ),
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=verse_request.chapter,
                verse=verse_request.verse,
                is_favorite=is_favorite,
                has_note=has_note,
                share_text=share_text,
                bot_username=bot_username, 
            ),
        )

        return

    # 3. Ամբողջ գլուխ՝ Հովհաննես 3
    chapter_request = parse_chapter(message.text)

    if chapter_request is not None:
        verses = bible_service.get_chapter(
            book_name=chapter_request.book_name,
            chapter=chapter_request.chapter,
        )

        if not verses:
            await message.answer(
                "Այդ գլուխը չգտա տվյալների բազայում։"
            )
            return

        display_book_name = (
            get_canonical_book_name(chapter_request.book_name)
            or chapter_request.book_name
        )

        chapter_lines = [
            f"{item['verse']}. {item['text']}"
            for item in verses
        ]

        chapter_text = (
            f"📖 {display_book_name} "
            f"{chapter_request.chapter}\n\n"
            + "\n\n".join(chapter_lines)
        )

        message_parts = split_message(
            chapter_text
        )

        for index, part in enumerate(
            message_parts,
            start=1,
        ):
            if len(message_parts) > 1:
                part = (
                    f"{part}\n\n"
                    f"Մաս {index}/{len(message_parts)}"
                )

            await message.answer(part)

        return

    await message.answer(
        "Չհասկացա հասցեն։\n\n"
        "Գրիր օրինակ՝\n"
        "Հովհաննես 3:16\n"
        "Հովհաննես 3:16-18\n"
        "Հովհաննես 3"
    )