from app.handlers.start import router as start_router
from app.handlers.categories import router as categories_router
from app.handlers.search import router as search_router
from app.handlers.announcements import router as announcements_router
from app.handlers.subscriptions import router as subscriptions_router
from app.handlers.saved import router as saved_router
from app.handlers.settings import router as settings_router
from app.handlers.admin import router as admin_router

__all__ = [
    "start_router",
    "categories_router",
    "search_router",
    "announcements_router",
    "subscriptions_router",
    "saved_router",
    "settings_router",
    "admin_router",
]
