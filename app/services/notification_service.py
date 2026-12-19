import logging
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timedelta

from app.database.session import AsyncSessionLocal
from app.database.repository import (
    NotificationLogRepository, SubscriptionRepository, UserRepository,
    AnnouncementRepository,
)
from app.utils.logger import get_logger

logger = get_logger(__name__)


class NotificationService:
    async def was_notification_sent(self, user_id: UUID, announcement_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = NotificationLogRepository(session)
            return await repo.was_sent(user_id, announcement_id)

    async def log_notification(
        self,
        user_id: UUID,
        announcement_id: UUID,
        status: str,
        error_message: Optional[str] = None,
    ) -> None:
        async with AsyncSessionLocal() as session:
            repo = NotificationLogRepository(session)
            await repo.create(
                user_id=user_id,
                announcement_id=announcement_id,
                status=status,
                error_message=error_message,
            )
            await session.commit()

    async def get_active_subscribers(self, category_id: UUID) -> List:
        async with AsyncSessionLocal() as session:
            repo = SubscriptionRepository(session)
            subscriptions = await repo.get_subscribers_by_category(category_id)
            return [sub for sub in subscriptions if not sub.user.is_blocked and sub.user.notification_enabled]

    async def get_all_users(self) -> List:
        async with AsyncSessionLocal() as session:
            repo = UserRepository(session)
            return await repo.get_all()

    async def block_user(self, user_id: UUID) -> None:
        async with AsyncSessionLocal() as session:
            repo = UserRepository(session)
            await repo.block_user(user_id)
            await session.commit()
