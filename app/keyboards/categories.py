from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List


def get_categories_keyboard(categories: List) -> InlineKeyboardMarkup:
    buttons = []
    for cat in categories:
        buttons.append([
            InlineKeyboardButton(text=cat.name, callback_data=f"cat:{cat.id}")
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Orqaga", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def get_category_detail_keyboard(category_id, has_more: bool = False) -> InlineKeyboardMarkup:
    buttons = []
    if has_more:
        buttons.append([
            InlineKeyboardButton(text="📋 Barcha e'lonlarni ko'rish", callback_data=f"view_cat:{category_id}")
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Kategoriyalarga", callback_data="categories")])
    buttons.append([InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
