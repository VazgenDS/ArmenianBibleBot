import re

from aiogram import F, Router
from aiogram.filters import CommandObject, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from config import load_config
from database.repository import BibleRepository
from services.bible_service import BibleService

from bot.chapter_messages import send_chapter
from bot.handlers.favorites import favorites_keyboard
from bot.keyboards.main_menu import main_menu_keyboard
from bot.keyboards.verse_keyboard import verse_keyboard
from bot.states import SearchState


router = Router()


def create_bible_service() -> BibleService:
    config = load_config()

    repository = BibleRepository(
        database_path=config.database_path,
    )

    return BibleService(
        repository=repository,
    )


@router.message(CommandStart())
async def start_handler(
    message: Message,
    command: CommandObject,
) -> None:
    if message.from_user is None:
        return

    bible_service = create_bible_service()

    # Առաջին /start-ի ժամանակ ստեղծվում է
    # daily subscription-ը:
    #
    # Առաջին անգամ -> True
    # Հետագա անգամներ -> False
    is_first_start = (
        bible_service.ensure_daily_subscription(
            user_id=message.from_user.id,
        )
    )

    chapter_link = re.fullmatch(r"chapter_([0-9]{1,2})_([0-9]{1,3})", command.args or "")

    # Հիմնական /start հաղորդագրությունը
    # ցուցադրվում է ամեն անգամ:
    if chapter_link is None or is_first_start:
        await message.answer(
            text=(
                "📖 <b>Բարի գալուստ Հայերեն "
                "Աստվածաշնչի բոտ</b> 👋\n\n"

                "Այստեղ կարող եք կարդալ, որոնել և "
                "ուսումնասիրել Աստվածաշունչը անմիջապես "
                "Telegram-ում։\n\n"

                "<b>📚 Հիմնական հնարավորություններ</b>\n\n"

                "🔎 <b>Գտնել համար</b>\n"
                "<code>Հովհաննես 3:16</code>\n\n"

                "📖 <b>Բացել ամբողջ գլուխը</b>\n"
                "<code>Հովհաննես 3</code>\n\n"

                "📚 <b>Բացել համարների միջակայք</b>\n"
                "<code>Հովհաննես 3:16-18</code>\n\n"

                "🔍 <b>Որոնել բառերով</b>\n"
                "<code>/search սեր</code>\n"
                "<code>/search սեր հավատ</code>\n\n"

                "❤️ <b>Սիրելի համարներ</b>\n"
                "Պահպանեք Ձեզ համար կարևոր համարները "
                "և վերադարձեք դրանց ցանկացած պահի։\n\n"

                "📝 <b>Անձնական նշումներ</b>\n"
                "Կարող եք յուրաքանչյուր համարի համար "
                "պահպանել Ձեր անձնական նշումը։\n\n"

                "📅 <b>Օրվա համար</b>\n"
                "Ամեն օր կարող եք ստանալ ընտրված "
                "աստվածաշնչյան համար։\n\n"

                "📚 <b>Ընթերցման պլաններ</b>\n"
                "Ընտրեք ընթերցման պլան, հետևեք "
                "առաջընթացին և պահպանեք ընթերցման "
                "շարունակականությունը։\n\n"

                "📤 <b>Կիսվել համարով</b>\n"
                "Յուրաքանչյուր համար կարող եք հեշտությամբ "
                "կիսվել Telegram-ի միջոցով։\n\n"

                "🧭 Համար կարդալիս կարող եք անցնել "
                "նախորդ կամ հաջորդ համարին և բացել "
                "ամբողջ գլուխը։\n\n"

                "━━━━━━━━━━━━━━\n\n"

                "Ընտրեք ներքևի տարբերակներից մեկը 👇"
            ),
            parse_mode="HTML",
            reply_markup=main_menu_keyboard(),
        )

    if is_first_start:
        await send_first_start_onboarding(message, bible_service)

    if chapter_link is not None:
        book_id, chapter = map(int, chapter_link.groups())
        if not await send_chapter(message, bible_service, book_id, chapter):
            await message.answer("Գլուխը չգտա։")


async def send_first_start_onboarding(
    message: Message,
    bible_service: BibleService,
) -> None:
    if message.from_user is None:
        return

    daily_verse = bible_service.get_daily_verse()

    if daily_verse is not None:
        book_id = daily_verse["book_id"]
        book_name = daily_verse["book_name"]
        chapter = daily_verse["chapter"]
        verse = daily_verse["verse"]
        verse_text = daily_verse["text"]

        display_book_name = (
            book_name[:1].upper()
            + book_name[1:]
        )

        is_favorite = bible_service.is_favorite(
            user_id=message.from_user.id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

        has_note = bible_service.has_note(
            user_id=message.from_user.id,
            book_id=book_id,
            chapter=chapter,
            verse=verse,
        )

        share_text = (
            f"📖 {display_book_name} "
            f"{chapter}:{verse}\n\n"
            f"{verse_text}"
        )

        bot_info = await message.bot.get_me()
        bot_username = bot_info.username

        await message.answer(
            text=(
                "📅 <b>Այսօրվա համարը</b>\n\n"
                f"📖 <b>{display_book_name} "
                f"{chapter}:{verse}</b>\n\n"
                f"{verse_text}"
            ),
            reply_markup=verse_keyboard(
                book_id=book_id,
                chapter=chapter,
                verse=verse,
                is_favorite=is_favorite,
                has_note=has_note,
                share_text=share_text,
                bot_username=bot_username,
            ),
            parse_mode="HTML",
        )

    # Daily notification-ի մասին տեղեկացնում ենք
    # նույնպես միայն առաջին անգամ:
    await message.answer(
        text=(
            "🔔 <b>Օրվա համարը միացված է</b>\n\n"
            "Այսուհետ ամեն օր ժամը "
            "<b>09:00</b>-ին կստանաք "
            "Օրվա համարը։\n"
            "📍 Երևանի ժամով։\n\n"

            "⏰ Եթե ցանկանում եք փոխել ժամը, "
            "գրեք օրինակ՝\n\n"

            "<code>/daily_time 07:30</code>\n"
            "կամ\n"
            "<code>/daily_time 21:00</code>\n\n"

            "🔕 Եթե ցանկանում եք անջատել՝\n"
            "<code>/daily_off</code>"
        ),
        parse_mode="HTML",
    )


@router.callback_query(
    F.data == "menu:search"
)
async def menu_search(
    callback: CallbackQuery,
    state: FSMContext,
) -> None:
    await state.set_state(
        SearchState.waiting_for_query
    )

    if callback.message is not None:
        await callback.message.answer(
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

    await callback.answer()


@router.callback_query(
    F.data == "menu:favorites"
)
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
            text=(
                "❤️ Դեռ սիրելի համարներ չունեք։\n\n"
                "Բացեք որևէ համար և սեղմեք "
                "«❤️ Պահպանել» կոճակը։"
            )
        )

        await callback.answer()
        return

    await callback.message.answer(
        text=(
            "❤️ <b>Սիրելի համարներ</b>\n\n"
            f"Ցուցադրվում են "
            f"1–{len(favorites)}։\n\n"
            "Ընտրեք համարը՝ բացելու համար։"
        ),
        reply_markup=favorites_keyboard(
            favorites=favorites,
            offset=0,
            has_more=has_more,
        ),
        parse_mode="HTML",
    )

    await callback.answer()


@router.callback_query(
    F.data == "menu:help"
)
async def menu_help(
    callback: CallbackQuery,
) -> None:
    if callback.message is not None:
        await callback.message.answer(
            text=(
                "📖 <b>Ինչպես օգտագործել բոտը</b>\n\n"

                "<b>🔎 Մեկ համար</b>\n"
                "<code>Հովհաննես 3:16</code>\n\n"

                "<b>📚 Մի քանի համար</b>\n"
                "<code>Հովհաննես 3:16-18</code>\n\n"

                "<b>📖 Ամբողջ գլուխ</b>\n"
                "<code>Հովհաննես 3</code>\n\n"

                "<b>🔍 Բառով որոնում</b>\n"
                "<code>/search սեր</code>\n\n"

                "<b>🔍 Մի քանի բառով որոնում</b>\n"
                "<code>/search Աստված սեր</code>\n\n"

                "❤️ <b>Սիրելի համարներ</b>\n"
                "Բացեք համարը և սեղմեք "
                "<b>❤️ Պահպանել</b>։\n\n"

                "📝 <b>Անձնական նշումներ</b>\n"
                "Բացեք համարը և սեղմեք նշումների "
                "կոճակը։ Ձեր բոլոր նշումները կարող եք "
                "տեսնել նաև՝\n"
                "<code>/notes</code>\n\n"

                "📅 <b>Օրվա համար</b>\n"
                "Այսօրվա համարը տեսնելու համար՝\n"
                "<code>/daily</code>\n\n"

                "🔔 Օրվա համարի հիշեցումը միացնելու համար՝\n"
                "<code>/daily_on</code>\n\n"

                "🔕 Անջատելու համար՝\n"
                "<code>/daily_off</code>\n\n"

                "⏰ Ժամը փոխելու համար, օրինակ՝\n"
                "<code>/daily_time 21:00</code>\n\n"

                "📚 <b>Ընթերցման պլաններ</b>\n"
                "Պլանները բացելու համար՝\n"
                "<code>/plans</code>\n\n"

                "Ընթերցման պլաններում կարող եք հետևել "
                "Ձեր առաջընթացին, դադարեցնել կամ "
                "վերսկսել պլանը, տեսնել օրերի պատմությունը "
                "և միացնել հիշեցումներ։\n\n"

                "🔥 Ընթերցման շարունակականությունը "
                "նույնպես հաշվարկվում է ավտոմատ։\n\n"

                "📤 Յուրաքանչյուր համարով կարող եք "
                "կիսվել Telegram-ի միջոցով։\n\n"

                "ℹ️ Որոնման համակարգը հասկանում է նաև "
                "բառաձևերը և դասական/նոր ուղղագրության "
                "որոշ տարբերությունները։"
            ),
            parse_mode="HTML",
        )

    await callback.answer()
