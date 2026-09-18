from aiogram import Dispatcher

from bot.handlers.callbacks import router as callbacks_router
from bot.handlers.start import router as start_router
from bot.handlers.verse import router as verse_router
from bot.handlers.search import router as search_router
from bot.handlers.favorites import router as favorites_router
from bot.handlers.notes import router as notes_router
from bot.handlers.daily import router as daily_router
from bot.handlers.daily_subscription import (
    router as daily_subscription_router,
)


def register_handlers(
    dispatcher: Dispatcher,
) -> None:
    dispatcher.include_router(start_router)
    dispatcher.include_router(callbacks_router)
    dispatcher.include_router(search_router)
    dispatcher.include_router(favorites_router)
    dispatcher.include_router(notes_router)
    dispatcher.include_router(daily_router)
    dispatcher.include_router(
        daily_subscription_router
    )

    # Սա միշտ վերջում
    dispatcher.include_router(verse_router)