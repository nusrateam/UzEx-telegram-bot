import logging
from typing import List, Optional, Tuple
from uuid import UUID

from app.database.session import AsyncSessionLocal
from app.database.repository import SearchHistoryRepository
from app.services.announcement_service import AnnouncementService
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SearchService:
    async def search_announcements(
        self,
        query: Optional[str] = None,
        category_id: Optional[UUID] = None,
        region: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        source_name: Optional[str] = None,
        status: Optional[str] = None,
        offset: int = 0,
        limit: int = 10,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Tuple[List, int]:
        service = AnnouncementService()
        return await service.get_announcements(
            category_id=category_id,
            query=query,
            region=region,
            min_price=min_price,
            max_price=max_price,
            source_name=source_name,
            status=status,
            offset=offset,
            limit=limit,
            sort_by=sort_by,
            sort_order=sort_order,
        )

    async def save_search_history(self, user_id: UUID, query: str, results_count: int) -> None:
        async with AsyncSessionLocal() as session:
            repo = SearchHistoryRepository(session)
            await repo.create(user_id=user_id, query=query, results_count=results_count)
            await session.commit()
