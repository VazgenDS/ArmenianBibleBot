from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(config.database_path)

    return BibleService(repository)


@router.message(Command("search"))
async def search_bible(message: Message) -> None:
    if message.text is None:
        return

    parts = message.text.split(maxsplit=1)

    if len(parts) < 2 or not parts[1].strip():
        await message.answer(
            "Գրիր որոնման բառը։\n\n"
            "Օրինակ՝\n"
            "/search սեր"
        )
        return

    query = parts[1].strip()

    bible_service = create_bible_service()

    results = bible_service.search_verses(
        query=query,
        limit=20,
    )

    if not results:
        await message.answer(
            f"🔍 «{query}» բառով ոչինչ չգտնվեց։"
        )
        return

    lines = [
        f"🔍 Որոնում՝ «{query}»",
        f"Ցուցադրվում է առաջին {len(results)} արդյունքը։",
        "",
    ]

    for result in results:
        lines.append(
            f"📖 {result['book_name']} "
            f"{result['chapter']}:{result['verse']}\n"
            f"{result['text']}\n"
        )

    await message.answer(
        "\n".join(lines)
    )