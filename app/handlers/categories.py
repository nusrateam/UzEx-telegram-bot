from aiogram import Router, F
from aiogram.types import CallbackQuery
from app.database.session import AsyncSessionLocal
from app.services.category_service import CategoryService
from app.keyboards.categories import get_categories_keyboard, get_category_detail_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


@router.callback_query(F.data == "categories")
async def cb_categories(callback: CallbackQuery):
    service = CategoryService()
    categories = await service.get_all_categories()
    await callback.message.edit_text(
        "📂 <b>Kategoriyalar</b>\n\nQiziqsiz bo'lgan kategoriyani tanlang:",
        reply_markup=get_categories_keyboard(categories),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("cat:"))
async def cb_category_detail(callback: CallbackQuery):
    category_id = callback.data.split(":", 1)[1]
    service = CategoryService()
    category = await service.get_category_by_id(category_id)

    if not category:
        await callback.answer("Kategoriya topilmadi", show_alert=True)
        return

    from app.services.announcement_service import AnnouncementService
    ann_service = AnnouncementService()
    announcements, total = await ann_service.get_announcements(
        category_id=category.id,
        offset=0,
        limit=5,
    )

    text = f"📂 <b>{category.name}</b>\n\n"
    if announcements:
        for ann in announcements:
            text += f"• {ann.title[:60]}\n"
        text += f"\nJami: {total} e'lon"
    else:
        text += "Hozircha e'lonlar yo'q."

    await callback.message.edit_text(
        text,
        reply_markup=get_category_detail_keyboard(category.id, total > 5),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("view_cat:"))
async def cb_view_category_announcements(callback: CallbackQuery):
    category_id = callback.data.split(":", 1)[1]
    from app.handlers.announcements import show_category_announcements
    await show_category_announcements(callback, category_id)
    await callback.answer()
