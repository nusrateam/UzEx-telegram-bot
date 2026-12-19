from aiogram import Router, F
from aiogram.types import CallbackQuery
from app.database.session import AsyncSessionLocal
from app.database.repository import UserRepository
from app.services.saved_announcement_service import SavedAnnouncementService
from app.keyboards.saved import get_saved_keyboard, get_saved_list_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


@router.callback_query(F.data == "saved")
async def cb_saved(callback: CallbackQuery):
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if not user:
            await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
            return

        service = SavedAnnouncementService()
        saved = await service.get_user_saved(user.id, offset=0, limit=5)

    if saved:
        text = "⭐ <b>Saqlangan e'lonlar</b>\n\n"
        for item in saved:
            ann = item.announcement
            text += f"• {ann.title[:60]}\n"
    else:
        text = "⭐ Saqlangan e'lonlar yo'q."

    await callback.message.edit_text(
        text,
        reply_markup=get_saved_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "view_saved")
async def cb_view_saved(callback: CallbackQuery):
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if not user:
            await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
            return

        service = SavedAnnouncementService()
        saved = await service.get_user_saved(user.id, offset=0, limit=5)

    if saved:
        text = "⭐ <b>Saqlangan e'lonlar</b>\n\n"
        for item in saved:
            ann = item.announcement
            text += f"• {ann.title[:70]}\n"
        await callback.message.edit_text(
            text,
            reply_markup=get_saved_list_keyboard(saved, page=0, total=len(saved)),
        )
    else:
        await callback.answer("Saqlangan e'lonlar yo'q", show_alert=True)

    await callback.answer()
