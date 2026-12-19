from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_settings_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="🇺🇿 Tilni o'zgartirish", callback_data="set_language")],
        [InlineKeyboardButton(text="⏰ Bildirishnoma chastotasi", callback_data="set_frequency")],
        [InlineKeyboardButton(text="🔔 Bildirishnomalar", callback_data="toggle_notifications")],
        [InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_language_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="O'zbekcha", callback_data="lang:uz")],
        [InlineKeyboardButton(text="Русский", callback_data="lang:ru")],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="settings")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_frequency_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="🚀 Darhol", callback_data="freq:instant")],
        [InlineKeyboardButton(text="⏱ Har 30 daqiqada", callback_data="freq:30min")],
        [InlineKeyboardButton(text="🕐 Har 1 soatda", callback_data="freq:1hour")],
        [InlineKeyboardButton(text="📅 Kunlik jamlanma", callback_data="freq:daily")],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="settings")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
