from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart, Command
from app.database.session import AsyncSessionLocal
from app.database.repository import UserRepository
from app.keyboards.main import get_main_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    async with AsyncSessionLocal() as session:
        repo = UserRepository(session)
        user = await repo.get_by_telegram_id(message.from_user.id)

        if not user:
            user = await repo.create(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
            )
            await session.commit()

    text = (
        "Assalomu alaykum!\n\n"
        "UZEX Tender Assistant botiga xush kelibsiz.\n\n"
        "Bu bot orqali O'zbekiston elektron tenderlari va birja savdolaridagi yangi e'lonlarni kuzatishingiz mumkin."
    )
    await message.answer(text, reply_markup=get_main_keyboard())


@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        "🤖 <b>Bot buyruqlari:</b>\n"
        "/start - Botni ishga tushirish\n"
        "/categories - Kategoriyalar\n"
        "/search - Qidiruv\n"
        "/subscriptions - Obunalar\n"
        "/saved - Saqlangan e'lonlar\n"
        "/settings - Sozlamalar\n"
    )
    await message.answer(text)


@router.callback_query(F.data == "main_menu")
async def cb_main_menu(callback: CallbackQuery):
    await callback.message.edit_text(
        "Asosiy menyu:",
        reply_markup=get_main_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "about")
async def cb_about(callback: CallbackQuery):
    text = (
        "ℹ️ <b>Bot haqida</b>\n\n"
        "UZEX Tender Assistant - O'zbekiston elektron tenderlari va birja savdolaridagi e'lonlarni kuzatuvchi bot.\n\n"
        "Manbalar:\n"
        "• etender.uzex.uz\n"
        "• uzex.uz\n\n"
        "Versiya: 1.0.0"
    )
    await callback.message.edit_text(text, reply_markup=get_main_keyboard())
    await callback.answer()
