from aiogram import Router, F, types
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from app.database.session import AsyncSessionLocal
from app.services.announcement_service import AnnouncementService
from app.services.search_service import SearchService
from app.keyboards.announcements import get_announcement_keyboard, get_pagination_keyboard
from app.keyboards.search import get_search_keyboard
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = Router()


class SearchStates(StatesGroup):
    waiting_for_query = State()


@router.callback_query(F.data == "search")
async def cb_search(callback: CallbackQuery, state: FSMContext):
    await state.set_state(SearchStates.waiting_for_query)
    await callback.message.edit_text(
        "🔎 <b>E'lonlarni qidirish</b>\n\nQidiruv so'zini kiriting:",
        reply_markup=get_search_keyboard(),
    )
    await callback.answer()


@router.message(SearchStates.waiting_for_query)
async def process_search_query(message: Message, state: FSMContext):
    query = message.text.strip()
    await state.clear()

    service = SearchService()
    announcements, total = await service.search_announcements(
        query=query,
        offset=0,
        limit=5,
    )

    await service.save_search_history(
        user_id=message.from_user.id,
        query=query,
        results_count=total,
    ) if hasattr(message.from_user, 'id') else None

    if announcements:
        text = f"🔍 Qidiruv natijalari: '{query}'\nJami: {total} e'lon\n\n"
        for ann in announcements:
            text += f"• {ann.title[:60]}\n"

        await message.answer(
            text,
            reply_markup=get_pagination_keyboard(0, total, 5, prefix="search"),
        )
    else:
        await message.answer(
            f"🔍 '{query}' bo'yicha e'lonlar topilmadi.",
            reply_markup=get_search_keyboard(),
        )


@router.callback_query(F.data.startswith("search:"))
async def cb_search_pagination(callback: CallbackQuery):
    parts = callback.data.split(":")
    page = int(parts[1])
    query = parts[2] if len(parts) > 2 else None

    service = SearchService()
    announcements, total = await service.search_announcements(
        query=query,
        offset=page * 5,
        limit=5,
    )

    text = f"🔍 Qidiruv: '{query or ''}'\nJami: {total}\n\n"
    for ann in announcements:
        text += f"• {ann.title[:60]}\n"

    await callback.message.edit_text(
        text,
        reply_markup=get_pagination_keyboard(page, total, 5, prefix="search", query=query),
    )
    await callback.answer()


@router.callback_query(F.data == "back_search")
async def cb_back_search(callback: CallbackQuery):
    await callback.message.edit_text(
        "🔎 <b>Qidiruv menyusi</b>",
        reply_markup=get_search_keyboard(),
    )
    await callback.answer()
