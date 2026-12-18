import logging
from typing import List, Optional
from uuid import UUID

from app.database.session import AsyncSessionLocal
from app.database.repository import AnnouncementRepository, SavedAnnouncementRepository
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SavedAnnouncementService:
    async def get_user_saved(
        self,
        user_id: UUID,
        offset: int = 0,
        limit: int = 10,
    ) -> List:
        async with AsyncSessionLocal() as session:
            repo = SavedAnnouncementRepository(session)
            return await repo.get_user_saved(user_id, offset=offset, limit=limit)

    async def is_saved(self, user_id: UUID, announcement_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = SavedAnnouncementRepository(session)
            return await repo.exists(user_id, announcement_id)

    async def save_announcement(self, user_id: UUID, announcement_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = SavedAnnouncementRepository(session)
            exists = await repo.exists(user_id, announcement_id)
            if exists:
                return False
            await repo.create(user_id=user_id, announcement_id=announcement_id)
            await session.commit()
            return True

    async def unsave_announcement(self, user_id: UUID, announcement_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = SavedAnnouncementRepository(session)
            result = await repo.delete(user_id, announcement_id)
            await session.commit()
            return result
