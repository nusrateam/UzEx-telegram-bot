from typing import List
from uuid import UUID

from app.database.session import AsyncSessionLocal
from app.database.repository import SubscriptionRepository
from app.database.models import Subscription


class SubscriptionService:
    async def get_user_subscriptions(self, user_id: UUID) -> List[Subscription]:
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
