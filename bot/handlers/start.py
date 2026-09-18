from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import CallbackQuery, Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService

from bot.keyboards.main_menu import main_menu_keyboard
from bot.handlers.favorites import favorites_keyboard

from aiogram.fsm.context import FSMContext
from bot.states import SearchState


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(repository=repository)


@router.message(CommandStart())
async def start_handler(message: Message) -> None:
    await message.answer(
        """
📖 <b>Բարի գալուստ Հայերեն Աստվածաշնչի բոտ</b> 👋

Այս բոտի միջոցով կարող ես կարդալ, որոնել և ուսումնասիրել Աստվածաշունչը անմիջապես Telegram-ում։

<b>📚 Հիմնական հնարավորություններ</b>

🔎 <b>Գտնել համար</b>
<code>Հովհաննես 3:16</code>

📖 <b>Բացել ամբողջ գլուխը</b>
<code>Հովհաննես 3</code>

📚 <b>Բացել համարների միջակայք</b>
<code>Հովհաննես 3:16-18</code>

🔍 <b>Որոնել բառերով</b>
<code>/search սեր</code>

Կարող ես որոնել նաև մի քանի բառով՝
<code>/search սեր հավատ</code>

❤️ <b>Սիրելի համարներ</b>
Կարող ես պահպանել քեզ համար կարևոր համարները և ցանկացած պահի վերադառնալ դրանց։

🧭 Յուրաքանչյուր համարից կարող ես անցնել նախորդ կամ հաջորդ համարին և բացել ամբողջ գլուխը։

<b>Շուտով</b> ✨
📝 Անձնական նշումներ
📅 Օրվա համար
📚 Ընթերցման պլաններ
📤 Համարով կիսվել

━━━━━━━━━━━━━━

Ընտրիր ներքևի տարբերակներից մեկը 👇
        """,
        parse_mode="HTML",
        reply_markup=main_menu_keyboard(),
    )


@router.callback_query(F.data == "menu:search")
async def menu_search(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    await state.set_state(
        SearchState.waiting_for_query
    )

    if callback.message is not None:
        await callback.message.answer(
            "🔍 <b>Ի՞նչ ես ուզում որոնել։</b>\n\n"
            "Ուղղակի գրիր բառը կամ բառերը, օրինակ՝\n\n"
            "<code>սեր</code>\n"
            "<code>սեր հավատ</code>\n"
            "<code>Աստված սեր է</code>\n\n"
            "❌ Չեղարկելու համար գրիր /cancel",
            parse_mode="HTML",
        )

    await callback.answer()


@router.callback_query(F.data == "menu:favorites")
async def menu_favorites(
    callback: CallbackQuery,
) -> None:
    if callback.message is None:
        return

    bible_service = create_bible_service()

    page_size = 10

    all_favorites = bible_service.get_favorites(
        user_id=callback.from_user.id,
        limit=page_size + 1,
        offset=0,
    )

    has_more = (
        len(all_favorites) > page_size
    )

    favorites = all_favorites[:page_size]

    if not favorites:
        await callback.message.answer(
            "❤️ Դեռ սիրելի համարներ չունես։\n\n"
            "Բացիր որևէ համար և սեղմիր "
            "«❤️ Պահպանել» կոճակը։"
        )

        await callback.answer()
        return

    await callback.message.answer(
        text=(
            "❤️ <b>Սիրելի համարներ</b>\n\n"
            f"Ցուցադրվում են "
            f"1–{len(favorites)}։\n\n"
            "Ընտրիր համարը՝ բացելու համար։"
        ),
        reply_markup=favorites_keyboard(
            favorites=favorites,
            offset=0,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(F.data == "menu:help")
async def menu_help(callback: CallbackQuery) -> None:
    if callback.message is not None:
        await callback.message.answer(
            """
📖 <b>Ինչպես օգտագործել բոտը</b>

<b>Մեկ համար</b>
<code>Հովհաննես 3:16</code>

<b>Մի քանի համար</b>
<code>Հովհաննես 3:16-18</code>

<b>Ամբողջ գլուխ</b>
<code>Հովհաննես 3</code>

<b>Բառով որոնում</b>
<code>/search սեր</code>

<b>Մի քանի բառով որոնում</b>
<code>/search Աստված սեր</code>

❤️ Համարը սիրելիներում պահելու համար բացիր այն և սեղմիր <b>❤️ Պահպանել</b>։

Որոնման համակարգը հասկանում է նաև բառաձևերը և դասական/նոր ուղղագրության տարբերությունները։
            """,
            parse_mode="HTML",
        )

    await callback.answer()

    from bot.states import SearchState
    from bot.states import SearchState