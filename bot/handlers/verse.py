import re

from aiogram import Router
from aiogram.types import Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService


router = Router()

VERSE_PATTERN = re.compile(
    r"^\s*(?P<book_name>[^\d:։]+?)\s+"
    r"(?P<chapter>\d+)\s*[:։]\s*"
    r"(?P<verse>\d+)\s*$"
)


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(repository=repository)


@router.message()
async def handle_verse_request(message: Message) -> None:
    if not message.text:
        return

    match = VERSE_PATTERN.match(message.text)

    if match is None:
        await message.answer(
            "Չհասկացա հասցեն։\n\n"
            "Գրիր այս ձևով՝\n"
            "Հովհաննես 3:16"
        )
        return

    book_name = match.group("book_name").strip()
    chapter = int(match.group("chapter"))
    verse = int(match.group("verse"))

    bible_service = create_bible_service()

    verse_text = bible_service.get_verse_text(
        book_name=book_name,
        chapter=chapter,
        verse=verse,
    )

    if verse_text is None:
        await message.answer(
            "Այդ համարը դեռ չեմ գտել տվյալների բազայում։"
        )
        return

    await message.answer(
        f"📖 {book_name} {chapter}:{verse}\n\n"
        f"{verse_text}"
    )