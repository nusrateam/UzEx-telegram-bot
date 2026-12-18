import asyncio
import logging
import signal
import sys
from aiogram import Bot, Dispatcher
from app.config import settings
from app.handlers import start, categories, search, announcements, subscriptions, saved, admin
from app.handlers.settings import router as settings_router
from app.database.session import init_db
from app.middlewares.logging import LoggingMiddleware
from app.scheduler.worker import SchedulerWorker
from app.utils.logger import setup_logging

logger = logging.getLogger(__name__)


async def on_startup(bot: Bot):
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized")

    logger.info("Setting bot commands...")
    await bot.set_my_commands([
        {"command": "start", "description": "Botni ishga tushirish"},
        {"command": "help", "description": "Yordam"},
        {"command": "categories", "description": "Kategoriyalar"},
        {"command": "search", "description": "Qidiruv"},
        {"command": "subscriptions", "description": "Obunalar"},
        {"command": "saved", "description": "Saqlanganlar"},
        {"command": "settings", "description": "Sozlamalar"},
    ])
    logger.info("Bot started successfully")


async def on_shutdown(bot: Bot):
    logger.info("Bot shutting down...")
    await bot.session.close()
    logger.info("Bot stopped")


async def main():
    setup_logging()
    logger = logging.getLogger(__name__)

    bot = Bot(
        token=settings.bot_token,
        parse_mode="HTML",
    )
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(categories.router)
    dp.include_router(search.router)
    dp.include_router(announcements.router)
    dp.include_router(subscriptions.router)
    dp.include_router(saved.router)
    dp.include_router(settings_router)
    dp.include_router(admin.router)

    dp.message.middleware(LoggingMiddleware())
    dp.callback_query.middleware(LoggingMiddleware())

    scheduler = SchedulerWorker(bot)
    asyncio.create_task(scheduler.start())

    try:
        await dp.start_polling(bot, on_startup=on_startup, on_shutdown=on_shutdown)
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except SystemExit:
        pass
