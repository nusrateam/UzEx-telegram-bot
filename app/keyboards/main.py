from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_main_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📂 Kategoriyalar", callback_data="categories")],
        [InlineKeyboardButton(text="🔎 E'lonlarni qidirish", callback_data="search")],
        [InlineKeyboardButton(text="🆕 Yangi e'lonlar", callback_data="new_announcements")],
        [InlineKeyboardButton(text="⭐ Saqlangan e'lonlar", callback_data="saved")],
        [InlineKeyboardButton(text="🔔 Mening obunalarim", callback_data="subscriptions")],
        [InlineKeyboardButton(text="⚙️ Sozlamalar", callback_data="settings")],
        [InlineKeyboardButton(text="ℹ️ Bot haqida", callback_data="about")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_back_to_main_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
