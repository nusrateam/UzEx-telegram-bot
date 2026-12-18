import logging
from aiogram.types import Message, CallbackQuery
from app.utils.logger import get_logger

logger = get_logger(__name__)


class LoggingMiddleware:
    async def __call__(self, handler, event, data):
        if isinstance(event, Message):
            user = event.from_user
            logger.info(
                f"Message from {user.id} ({user.username or 'no_username'}): {event.text[:100] if event.text else 'no text'}"
            )
        elif isinstance(event, CallbackQuery):
            user = event.from_user
            logger.info(
                f"Callback from {user.id}: {event.data[:100] if event.data else 'no data'}"
            )
        return await handler(event, data)
