import logging
from typing import List, Optional
from uuid import UUID

from app.database.session import AsyncSessionLocal
from app.database.repository import CategoryRepository, SubscriptionRepository
from app.database.models import Category
from app.utils.logger import get_logger

logger = get_logger(__name__)


class CategoryService:
    async def get_all_categories(self) -> List[Category]:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            return await repo.get_all()

    async def get_category_by_id(self, category_id: UUID) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            return await repo.get_by_id(category_id)

    async def get_category_by_slug(self, slug: str) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            return await repo.get_by_slug(slug)

    async def create_category(
        self,
        name: str,
        slug: str,
        name_ru: Optional[str] = None,
        keywords: Optional[List[str]] = None,
        parent_id: Optional[UUID] = None,
    ) -> Category:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            category = await repo.create(
                name=name, slug=slug, name_ru=name_ru,
                keywords=keywords, parent_id=parent_id,
            )
            await session.commit()
            return category

    async def update_category(
        self,
        category_id: UUID,
        **kwargs,
    ) -> Optional[Category]:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            category = await repo.update(category_id, **kwargs)
            await session.commit()
            return category

    async def delete_category(self, category_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = CategoryRepository(session)
            result = await repo.delete(category_id)
            await session.commit()
            return result

    async def get_user_subscriptions(self, user_id: UUID) -> List:
        async with AsyncSessionLocal() as session:
            repo = SubscriptionRepository(session)
            return await repo.get_user_subscriptions(user_id)

    async def subscribe_user(self, user_id: UUID, category_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = SubscriptionRepository(session)
            exists = await repo.exists(user_id, category_id)
            if exists:
                return False
            await repo.create(user_id=user_id, category_id=category_id)
            await session.commit()
            return True

    async def unsubscribe_user(self, user_id: UUID, category_id: UUID) -> bool:
        async with AsyncSessionLocal() as session:
            repo = SubscriptionRepository(session)
            result = await repo.delete(user_id, category_id)
            await session.commit()
            return result

    async def get_subscribers_by_category(self, category_id: UUID) -> List:
        async with AsyncSessionLocal() as session:
            repo = SubscriptionRepository(session)
            return await repo.get_subscribers_by_category(category_id)
