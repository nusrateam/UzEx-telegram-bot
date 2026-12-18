from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import List


def get_subscriptions_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="➕ Obuna qo'shish", callback_data="manage_subscriptions")],
        [InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_subscription_categories_keyboard(categories: List) -> InlineKeyboardMarkup:
    buttons = []
    for cat in categories:
        buttons.append([
            InlineKeyboardButton(text=cat.name, callback_data=f"sub_add:{cat.id}")
        ])
    buttons.append([InlineKeyboardButton(text="◀️ Orqaga", callback_data="subscriptions")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
