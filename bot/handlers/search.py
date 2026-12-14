from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService
from bot.keyboards.verse_keyboard import search_results_keyboard
from bot.states import SearchState


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(config.database_path)

    return BibleService(repository)

async def send_search_results(
    message: Message,
    query: str,
) -> None:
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
            f"🔍 «{query}» որոնմամբ ոչինչ չգտնվեց։"
        )
        return

    await message.answer(
        text=(
            f"🔍 Որոնում՝ «{query}»\n"
            f"Ցուցադրվում են արդյունքները "
            f"1–{len(results)}։"
        ),
        reply_markup=search_results_keyboard(
            results=results,
            offset=0,
            has_more=has_more,
        ),
    )


async def prompt_for_search(message: Message, state: FSMContext) -> None:
    await state.clear()
    await state.set_state(SearchState.waiting_for_query)
    await message.answer(
        text=(
            "🔍 <b>Ի՞նչ եք ցանկանում որոնել։</b>\n\n"

            "Պարզապես գրեք բառը կամ բառերը, օրինակ՝\n\n"

            "<code>սեր</code>\n"
            "<code>սեր հավատ</code>\n"
            "<code>Աստված սեր է</code>\n\n"

            "❌ Չեղարկելու համար գրեք "
            "<code>/cancel</code>"
        ),
        parse_mode="HTML",
    )


@router.message(Command("search"))
async def search_bible(
    message: Message,
    command: CommandObject,
    state: FSMContext,
) -> None:
    query = (command.args or "").strip()
    if not query:
        await prompt_for_search(message, state)
        return

    if await state.get_state() == SearchState.waiting_for_query.state:
        await state.clear()

    await send_search_results(message, query)


@router.message(
    SearchState.waiting_for_query,
    Command("cancel"),
)
async def cancel_search(
    message: Message,
    state: FSMContext,
) -> None:
    await state.clear()

    await message.answer(
        "❌ Որոնումը չեղարկվեց։"
    )


@router.message(SearchState.waiting_for_query, ~F.text | ~F.text.regexp(r"^\s*/"))
async def receive_search_query(
    message: Message,
    state: FSMContext,
) -> None:
    query = (message.text or "").strip()
    if not query:
        await message.answer(
            "Գրեք որոնման բառը։"
        )
        return

    await state.clear()
    await send_search_results(message, query)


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
