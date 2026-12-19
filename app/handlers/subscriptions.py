from aiogram import Router, F
from aiogram.types import CallbackQuery
from app.database.session import AsyncSessionLocal
from app.services.category_service import CategoryService
from app.services.subscription_service import SubscriptionService
from app.keyboards.subscriptions import get_subscriptions_keyboard, get_subscription_categories_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


@router.callback_query(F.data == "subscriptions")
async def cb_subscriptions(callback: CallbackQuery):
    service = SubscriptionService()
    from uuid import UUID
    user_id = callback.from_user.id
    # We need to get the user's UUID from telegram_id
    from app.database.repository import UserRepository
    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(user_id)
        if not user:
            await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
            return
        subs = await service.get_user_subscriptions(user.id)

    if subs:
        text = "🔔 <b>Mening obunalarim</b>\n\n"
        for sub in subs:
            cat_name = sub.category.name if sub.category else "Noma'lum"
            text += f"• {cat_name}\n"
    else:
        text = "🔔 Siz hech qaysi kategoriyaga obuna bo'lmagansiz."

    await callback.message.edit_text(
        text,
        reply_markup=get_subscriptions_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "manage_subscriptions")
async def cb_manage_subscriptions(callback: CallbackQuery):
    service = CategoryService()
    categories = await service.get_all_categories()
    await callback.message.edit_text(
        "📂 Kategoriyalardan biriga obuna bo'ling:",
        reply_markup=get_subscription_categories_keyboard(categories),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("sub_add:"))
async def cb_sub_add(callback: CallbackQuery):
    category_id = callback.data.split(":", 1)[1]
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if not user:
            await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
            return

        sub_service = SubscriptionService()
        success = await sub_service.subscribe_user(user.id, UUID(category_id))

    if success:
        await callback.answer("Obuna qo'shildi ✅", show_alert=True)
    else:
        await callback.answer("Artıq obuna bo'lgansiz", show_alert=True)


@router.callback_query(F.data.startswith("sub_remove:"))
async def cb_sub_remove(callback: CallbackQuery):
    category_id = callback.data.split(":", 1)[1]
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if not user:
            await callback.answer("Foydalanuvchi topilmadi", show_alert=True)
            return

        sub_service = SubscriptionService()
        success = await sub_service.unsubscribe_user(user.id, UUID(category_id))

    if success:
        await callback.answer("Obuna o'chirildi ✅", show_alert=True)
    else:
        await callback.answer("Xatolik yuz berdi", show_alert=True)
