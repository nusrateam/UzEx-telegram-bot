from aiogram import Router, F
from aiogram.types import CallbackQuery
from app.database.session import AsyncSessionLocal
from app.services.announcement_service import AnnouncementService
from app.keyboards.announcements import get_announcement_keyboard, get_pagination_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


@router.callback_query(F.data == "new_announcements")
async def cb_new_announcements(callback: CallbackQuery):
    await show_announcements(callback, offset=0)
    await callback.answer()


async def show_category_announcements(callback: CallbackQuery, category_id: str):
    from uuid import UUID
    service = AnnouncementService()
    announcements, total = await service.get_announcements(
        category_id=UUID(category_id),
        offset=0,
        limit=5,
    )

    text = f"📢 E'lonlar\nJami: {total}\n\n"
    for ann in announcements:
        text += f"• {ann.title[:70]}\n"

    await callback.message.edit_text(
        text,
        reply_markup=get_pagination_keyboard(0, total, 5, prefix="cat_ann", cat_id=category_id),
    )


@router.callback_query(F.data.startswith("cat_ann:"))
async def cb_category_ann_pagination(callback: CallbackQuery):
    parts = callback.data.split(":")
    page = int(parts[1])
    cat_id = parts[2] if len(parts) > 2 else None

    service = AnnouncementService()
    from uuid import UUID
    announcements, total = await service.get_announcements(
        category_id=UUID(cat_id),
        offset=page * 5,
        limit=5,
    )

    text = f"📢 E'lonlar\nJami: {total}\n\n"
    for ann in announcements:
        text += f"• {ann.title[:70]}\n"

    await callback.message.edit_text(
        text,
        reply_markup=get_pagination_keyboard(page, total, 5, prefix="cat_ann", cat_id=cat_id),
    )
    await callback.answer()


async def show_announcements(callback: CallbackQuery, offset: int = 0):
    service = AnnouncementService()
    announcements, total = await service.get_announcements(
        offset=offset,
        limit=5,
    )

    text = f"🆕 Yangi e'lonlar\nJami: {total}\n\n"
    for ann in announcements:
        text += f"• {ann.title[:70]}\n"

    await callback.message.edit_text(
        text,
        reply_markup=get_pagination_keyboard(offset // 5, total, 5, prefix="new_ann"),
    )


@router.callback_query(F.data.startswith("new_ann:"))
async def cb_new_ann_pagination(callback: CallbackQuery):
    page = int(callback.data.split(":")[1])
    await show_announcements(callback, offset=page * 5)
    await callback.answer()


@router.callback_query(F.data.startswith("view_ann:"))
async def cb_view_announcement(callback: CallbackQuery):
    from uuid import UUID
    announcement_id = callback.data.split(":", 1)[1]

    async with AsyncSessionLocal() as session:
        from app.database.repository import AnnouncementRepository
        repo = AnnouncementRepository(session)
        announcement = await repo.get_by_id(UUID(announcement_id))

    if not announcement:
        await callback.answer("E'lon topilmadi", show_alert=True)
        return

    text = (
        f"📢 <b>{announcement.title}</b>\n\n"
        f"📂 Manba: {announcement.source_name}\n"
    )
    if announcement.organization:
        text += f"🏢 Tashkilot: {announcement.organization}\n"
    if announcement.price is not None:
        text += f"💰 Narx: {announcement.price} {announcement.currency or 'UZS'}\n"
    if announcement.quantity is not None:
        text += f"📦 Miqdor: {announcement.quantity} {announcement.unit or ''}\n"
    if announcement.region:
        text += f"📍 Hudud: {announcement.region}\n"
    if announcement.published_at:
        text += f"📅 Sana: {announcement.published_at.strftime('%d.%m.%Y')}\n"
    if announcement.deadline_at:
        text += f"⏳ Muddat: {announcement.deadline_at.strftime('%d.%m.%Y')}\n"
    text += f"\n🔗 {announcement.source_url}"

    await callback.message.edit_text(
        text,
        reply_markup=get_announcement_keyboard(UUID(announcement_id)),
    )
    await callback.answer()
