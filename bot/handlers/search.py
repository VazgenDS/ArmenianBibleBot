from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from bot.keyboards.verse_keyboard import search_results_keyboard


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

    page_size = 20

    all_results = bible_service.search_verses(
        query=query,
        limit=page_size + 1,
        offset=0,
    )

    has_more = len(all_results) > page_size
    results = all_results[:page_size]

    if not results:
        await message.answer(
            f"🔍 «{query}» բառով ոչինչ չգտնվեց։"
        )
        return

    await message.answer(
    text=(
        f"🔍 Որոնում՝ «{query}»\n"
        f"Ցուցադրվում են արդյունքները 1–{len(results)}։"
    ),
    reply_markup=search_results_keyboard(
        results=results,
        offset=0,
        has_more=has_more,
    ),
)
def extract_search_query(text: str | None) -> str | None:
    if not text:
        return None

    start_marker = "«"
    end_marker = "»"

    start_index = text.find(start_marker)
    end_index = text.find(end_marker, start_index + 1)

    if start_index == -1 or end_index == -1:
        return None

    return text[start_index + 1:end_index].strip()    
@router.callback_query(F.data.startswith("search_page:"))
async def show_search_page(callback: CallbackQuery) -> None:
    if callback.data is None:
        return

    if callback.message is None:
        return

    _, offset_text = callback.data.split(":", maxsplit=1)

    try:
        offset = int(offset_text)
    except ValueError:
        await callback.answer(
            "Էջը չհաջողվեց բացել։",
            show_alert=True,
        )
        return

    query = extract_search_query(callback.message.text)

    if not query:
        await callback.answer(
            "Որոնման բառը չգտա։",
            show_alert=True,
        )
        return

    bible_service = create_bible_service()

    page_size = 20

    all_results = bible_service.search_verses(
        query=query,
        limit=page_size + 1,
        offset=offset,
    )

    has_more = len(all_results) > page_size
    results = all_results[:page_size]

    if not results:
        await callback.answer(
            "Այլ արդյունքներ չկան։",
            show_alert=True,
        )
        return

    first_result_number = offset + 1
    last_result_number = offset + len(results)

    await callback.message.edit_text(
        text=(
            f"🔍 Որոնում՝ «{query}»\n"
            f"Ցուցադրվում են արդյունքները "
            f"{first_result_number}–{last_result_number}։"
        ),
        reply_markup=search_results_keyboard(
            results=results,
            offset=offset,
            has_more=has_more,
        ),
    )

    await callback.answer()