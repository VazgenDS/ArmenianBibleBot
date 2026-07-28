from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message


router = Router()


@router.message(CommandStart())
async def handle_start(message: Message) -> None:
    await message.answer(
        "Բարև 👋\n\n"
        "Ես հայերեն Աստվածաշնչի բոտն եմ։\n\n"
        "Գրիր Աստվածաշնչի որևէ հասցե, օրինակ՝\n"
        "Հովհաննես 3:16"
    )