from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List


def get_saved_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📋 Saqlanganlarni ko'rish", callback_data="view_saved")],
        [InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_saved_list_keyboard(saved: List, page: int, total: int) -> InlineKeyboardMarkup:
    buttons = []
    for item in saved:
        buttons.append([
            InlineKeyboardButton(text=f"❌ O'chirish", callback_data=f"unsave_ann:{item.announcement_id}")
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
