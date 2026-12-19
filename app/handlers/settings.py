from aiogram import Router, F, types
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from app.database.session import AsyncSessionLocal
from app.database.repository import UserRepository
from app.services.category_service import CategoryService
from app.keyboards.settings import get_settings_keyboard, get_language_keyboard, get_frequency_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


class SettingsStates(StatesGroup):
    waiting_for_language = State()
    waiting_for_frequency = State()


@router.callback_query(F.data == "settings")
async def cb_settings(callback: CallbackQuery):
    await callback.message.edit_text(
        "⚙️ <b>Sozlamalar</b>\n\nQaysi sozlamani o'zgartirmoqchisiz?",
        reply_markup=get_settings_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data == "set_language")
async def cb_set_language(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SettingsStates.waiting_for_language)
    await callback.message.edit_text(
        "🇺🇿 <b>Tilni tanlang</b>\n\nTilni tanlang:",
        reply_markup=get_language_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("lang:"))
async def cb_set_language_choice(callback: CallbackQuery, state: FSMContext):
    lang = callback.data.split(":", 1)[1]
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if user:
            await user_repo.update_settings(user.id, language=lang)
            await session.commit()

    await state.clear()
    await callback.answer(f"Til o'zgartirildi: {lang}")
    await cb_settings(callback)


@router.callback_query(F.data == "set_frequency")
async def cb_set_frequency(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SettingsStates.waiting_for_frequency)
    await callback.message.edit_text(
        "⏰ <b>Bildirishnoma chastotasi</b>\n\nChastotani tanlang:",
        reply_markup=get_frequency_keyboard(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("freq:"))
async def cb_set_frequency_choice(callback: CallbackQuery, state: FSMContext):
    freq = callback.data.split(":", 1)[1]
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if user:
            await user_repo.update_settings(user.id, notification_frequency=freq)
            await session.commit()

    await state.clear()
    await callback.answer(f"Chastota o'zgartirildi: {freq}")
    await cb_settings(callback)


@router.callback_query(F.data == "toggle_notifications")
async def cb_toggle_notifications(callback: CallbackQuery):
    from uuid import UUID
    from app.database.repository import UserRepository

    async with AsyncSessionLocal() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)
        if user:
            new_val = not user.notification_enabled
            await user_repo.update_settings(user.id, notification_enabled=new_val)
            await session.commit()

    status_text = "yoqildi" if user.notification_enabled else "o'chirildi"
    await callback.answer(f"Bildirishnomalar: {status_text}")
    await cb_settings(callback)
