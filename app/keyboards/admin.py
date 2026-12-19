from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton


def get_admin_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(text="📊 Statistika", callback_data="admin_stats")],
        [InlineKeyboardButton(text="👥 Foydalanuvchilar", callback_data="admin_users")],
        [InlineKeyboardButton(text="📦 E'lonlar", callback_data="admin_announcements")],
        [InlineKeyboardButton(text="📂 Kategoriyalar", callback_data="admin_categories")],
        [InlineKeyboardButton(text="🔧 Scraper holati", callback_data="admin_scraper")],
        [InlineKeyboardButton(text="📋 Xatolar journals", callback_data="admin_logs")],
        [InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)
