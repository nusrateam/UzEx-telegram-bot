from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from uuid import UUID


def get_announcement_keyboard(announcement_id: UUID) -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(text="⭐ Saqlash", callback_data=f"save_ann:{announcement_id}"),
            InlineKeyboardButton(text="🔗 Ochish", callback_data=f"open_ann:{announcement_id}"),
        ],
        [InlineKeyboardButton(text="◀️ Orqaga", callback_data="main_menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)


def get_pagination_keyboard(page: int, total: int, limit: int, prefix: str, **kwargs) -> InlineKeyboardMarkup:
    total_pages = (total + limit - 1) // limit
    buttons = []

    nav_buttons = []
    if page > 0:
        nav_buttons.append(InlineKeyboardButton(text="◀️ Oldingi", callback_data=f"{prefix}:{page - 1}"))
    if page < total_pages - 1:
        nav_buttons.append(InlineKeyboardButton(text="▶️ Keyingi", callback_data=f"{prefix}:{page + 1}"))

    if nav_buttons:
        buttons.append(nav_buttons)

    extra = ""
    if "cat_id" in kwargs:
        extra = f":{kwargs['cat_id']}"
    elif "query" in kwargs:
        extra = f":{kwargs['query']}"

    buttons.append([InlineKeyboardButton(text="◀️ Asosiy menyu", callback_data="main_menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)
