import logging
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta

from app.database.session import AsyncSessionLocal
from app.database.repository import (
    AnnouncementRepository, CategoryRepository, SubscriptionRepository,
    SavedAnnouncementRepository, SearchHistoryRepository,
)
from app.database.models import Announcement, Category
from app.services.ai_classifier import AIClassifier
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnnouncementService:
    def __init__(self):
        self.ai_classifier = AIClassifier()

    async def save_announcements(self, announcements_data: List[dict]) -> Tuple[int, int]:
        """Save announcements to database. Returns (found, new_count)."""
        found = 0
        new_count = 0

        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            category_repo = CategoryRepository(session)

            categories = await category_repo.get_all()
            categories_map = {c.slug: c for c in categories}

            for data in announcements_data:
                found += 1
                existing = await repo.get_by_source(
                    data["source_id"], data["source_name"]
                )

                if existing:
                    await repo.update(
                        existing.id,
                        price=data.get("price"),
                        status=data.get("status"),
                        deadline_at=data.get("deadline_at"),
                        updated_at=datetime.utcnow(),
                    )
                    continue

                category_slug = data.get("category_slug") or "boshqa-mahsulot-va-xizmatlar"
                category = categories_map.get(category_slug)

                announcement = await repo.create(
                    source_id=data["source_id"],
                    source_name=data["source_name"],
                    title=data["title"],
                    announcement_number=data.get("announcement_number"),
                    description=data.get("description"),
                    category_id=category.id if category else None,
                    price=data.get("price"),
                    currency=data.get("currency", "UZS"),
                    quantity=data.get("quantity"),
                    unit=data.get("unit"),
                    region=data.get("region"),
                    organization=data.get("organization"),
                    published_at=data.get("published_at"),
                    trade_start_at=data.get("trade_start_at"),
                    deadline_at=data.get("deadline_at"),
                    status=data.get("status", "active"),
                    source_url=data["source_url"],
                    raw_data=data.get("raw_data", {}),
                )
                new_count += 1

                if category:
                    from app.database.models import AnnouncementCategory
                    session.add(AnnouncementCategory(
                        announcement_id=announcement.id,
                        category_id=category.id,
                    ))

            await session.commit()

        return found, new_count

    async def get_announcements(
        self,
        category_id: Optional[UUID] = None,
        query: Optional[str] = None,
        region: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        source_name: Optional[str] = None,
        status: Optional[str] = None,
        offset: int = 0,
        limit: int = 10,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Tuple[List[Announcement], int]:
        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            return await repo.get_list(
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

    async def get_announcement_by_id(self, announcement_id: UUID) -> Optional[Announcement]:
        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            return await repo.get_by_id(announcement_id)

    async def get_recent_announcements(self, hours: int = 24) -> List[Announcement]:
        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            return await repo.get_recent(hours=hours)

    async def count_today(self) -> int:
        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            return await repo.count_today()

    async def count_by_source(self) -> List[Dict[str, Any]]:
        async with AsyncSessionLocal() as session:
            repo = AnnouncementRepository(session)
            return await repo.count_by_source()

    async def save_search_history(self, user_id: UUID, query: str, results_count: int) -> None:
        async with AsyncSessionLocal() as session:
            repo = SearchHistoryRepository(session)
            await repo.create(user_id=user_id, query=query, results_count=results_count)
            await session.commit()
