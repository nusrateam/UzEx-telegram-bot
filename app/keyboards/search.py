from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_search_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_search_filters_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📂 Kategoriya bo'yicha", callback_data="search_filter_cat")],
        [InlineKeyboardButton(text="💰 Narx bo'yicha", callback_data="search_filter_price")],
        [InlineKeyboardButton(text="📍 Hudud bo'yicha", callback_data="search_filter_region")],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
