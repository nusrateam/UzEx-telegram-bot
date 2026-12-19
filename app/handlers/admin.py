from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from app.config import settings
from app.keyboards.admin import get_admin_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


def is_admin(user_id: int) -> bool:
    return user_id in settings.admin_ids


@router.callback_query(F.data == "admin")
async def cb_admin(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz", show_alert=True)
        return
    await callback.message.edit_text(
        "👑 <b>Admin panel</b>\n\nBo'limni tanlang:",
        reply_markup=get_admin_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "admin_stats")
async def cb_admin_stats(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz", show_alert=True)
        return
    text = (
        "📊 <b>Statistika</b>\n\n"
        "Foydalanuvchilar: -\n"
        "Bugungi e'lonlar: -\n"
        "Jami e'lonlar: -\n"
    )
    await callback.message.edit_text(text, reply_markup=get_admin_keyboard())
    await callback.answer()


@router.callback_query(F.data == "admin_users")
async def cb_admin_users(callback: CallbackQuery):
    if not is_admin(callback.from_user.id):
        await callback.answer("Siz admin emassiz", show_alert=True)
        return
    await callback.message.edit_text(
        "👥 Foydalanuvchilar bo'limi",
        reply_markup=get_admin_keyboard(),
    )
    await callback.answer()
