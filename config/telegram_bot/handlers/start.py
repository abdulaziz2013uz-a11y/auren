from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

router = Router()


@router.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        "Assalomu alaykum! 👋\n"
        "AUREN botiga xush kelibsiz!"
    )


@router.message(Command("chatid"))
async def chat_id_handler(message: Message):
    await message.answer(f"Sizning Telegram chat ID: `{message.chat.id}`")