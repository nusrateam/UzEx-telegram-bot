from sqlalchemy import select, func, and_, or_, desc, asc, update, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import List, Optional, Tuple, Dict, Any
from uuid import UUID
from datetime import datetime, timedelta

from app.database.models import (
    User, Category, Announcement, AnnouncementCategory,
    Subscription, SavedAnnouncement, NotificationLog,
    ScraperLog, SearchHistory, Keyword, SourceStatus,
)


class UserRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def create(self, telegram_id: int, username: Optional[str] = None,
                     first_name: Optional[str] = None, last_name: Optional[str] = None,
                     language: str = "uz") -> User:
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
            language=language,
        )
        self.session.add(user)
        await self.session.flush()
        return user

    async def update_settings(self, user_id: UUID, **kwargs) -> Optional[User]:
        await self.session.execute(
            update(User).where(User.id == user_id).values(**kwargs)
        )
        await self.session.flush()
        return await self.get_by_id(user_id)

    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_all(self) -> List[User]:
        result = await self.session.execute(select(User))
        return list(result.scalars().all())

    async def get_admins(self) -> List[User]:
        result = await self.session.execute(
            select(User).where(User.is_admin == True)
        )
        return list(result.scalars().all())

    async def count(self) -> int:
        result = await self.session.execute(select(func.count(User.id)))
        return result.scalar() or 0

    async def block_user(self, user_id: UUID) -> None:
        await self.session.execute(
            update(User).where(User.id == user_id).values(is_blocked=True)
        )
        await self.session.flush()

    async def unblock_user(self, user_id: UUID) -> None:
        await self.session.execute(
            update(User).where(User.id == user_id).values(is_blocked=False)
        )
        await self.session.flush()


class CategoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all(self, active_only: bool = True) -> List[Category]:
        query = select(Category)
        if active_only:
            query = query.where(Category.is_active == True)
        result = await self.session.execute(query)
        return list(result.scalars().all())

    async def get_by_id(self, category_id: UUID) -> Optional[Category]:
        result = await self.session.execute(
            select(Category).where(Category.id == category_id)
        )
        return result.scalar_one_or_none()

    async def get_by_slug(self, slug: str) -> Optional[Category]:
        result = await self.session.execute(
            select(Category).where(Category.slug == slug)
        )
        return result.scalar_one_or_none()

    async def create(self, name: str, slug: str, name_ru: Optional[str] = None,
                     keywords: Optional[List[str]] = None,
                     parent_id: Optional[UUID] = None) -> Category:
        category = Category(
            name=name,
            name_ru=name_ru,
            slug=slug,
            keywords=keywords,
            parent_id=parent_id,
        )
        self.session.add(category)
        await self.session.flush()
        return category

    async def update(self, category_id: UUID, **kwargs) -> Optional[Category]:
        await self.session.execute(
            update(Category).where(Category.id == category_id).values(**kwargs)
        )
        await self.session.flush()
        return await self.get_by_id(category_id)

    async def delete(self, category_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Category).where(Category.id == category_id)
        )
        await self.session.flush()
        return result.rowcount > 0


class AnnouncementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_source(self, source_id: str, source_name: str) -> Optional[Announcement]:
        result = await self.session.execute(
            select(Announcement).where(
                Announcement.source_id == source_id,
                Announcement.source_name == source_name,
            )
        )
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> Announcement:
        announcement = Announcement(**kwargs)
        self.session.add(announcement)
        await self.session.flush()
        return announcement

    async def update(self, announcement_id: UUID, **kwargs) -> Optional[Announcement]:
        await self.session.execute(
            update(Announcement).where(Announcement.id == announcement_id).values(**kwargs)
        )
        await self.session.flush()
        return await self.get_by_id(announcement_id)

    async def get_by_id(self, announcement_id: UUID) -> Optional[Announcement]:
        result = await self.session.execute(
            select(Announcement).where(Announcement.id == announcement_id)
        )
        return result.scalar_one_or_none()

    async def get_list(
        self,
        category_id: Optional[UUID] = None,
        query: Optional[str] = None,
        region: Optional[str] = None,
        min_price: Optional[float] = None,
        max_price: Optional[float] = None,
        source_name: Optional[str] = None,
        status: Optional[str] = None,
        date_from: Optional[datetime] = None,
        date_to: Optional[datetime] = None,
        offset: int = 0,
        limit: int = 10,
        sort_by: str = "created_at",
        sort_order: str = "desc",
    ) -> Tuple[List[Announcement], int]:
        stmt = select(Announcement)
        count_stmt = select(func.count(Announcement.id))

        conditions = []

        if category_id:
            stmt = stmt.join(AnnouncementCategory).where(
                AnnouncementCategory.category_id == category_id
            )
            count_stmt = count_stmt.join(AnnouncementCategory).where(
                AnnouncementCategory.category_id == category_id
            )

        if query:
            search = f"%{query}%"
            conditions.append(
                or_(
                    Announcement.title.ilike(search),
                    Announcement.description.ilike(search),
                    Announcement.organization.ilike(search),
                )
            )

        if region:
            conditions.append(Announcement.region.ilike(f"%{region}%"))

        if min_price is not None:
            conditions.append(Announcement.price >= min_price)

        if max_price is not None:
            conditions.append(Announcement.price <= max_price)

        if source_name:
            conditions.append(Announcement.source_name == source_name)

        if status:
            conditions.append(Announcement.status == status)

        if date_from:
            conditions.append(Announcement.published_at >= date_from)

        if date_to:
            conditions.append(Announcement.published_at <= date_to)

        if conditions:
            for condition in conditions:
                stmt = stmt.where(condition)
                count_stmt = count_stmt.where(condition)

        sort_column = getattr(Announcement, sort_by, Announcement.created_at)
        if sort_order == "asc":
            stmt = stmt.order_by(asc(sort_column))
        else:
            stmt = stmt.order_by(desc(sort_column))

        stmt = stmt.offset(offset).limit(limit)

        result = await self.session.execute(stmt)
        announcements = list(result.scalars().all())

        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar() or 0

        return announcements, total

    async def get_recent(self, hours: int = 24, limit: int = 100) -> List[Announcement]:
        since = datetime.utcnow() - timedelta(hours=hours)
        result = await self.session.execute(
            select(Announcement)
            .where(Announcement.created_at >= since)
            .order_by(desc(Announcement.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def count_today(self) -> int:
        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        result = await self.session.execute(
            select(func.count(Announcement.id)).where(Announcement.created_at >= today)
        )
        return result.scalar() or 0

    async def count_by_source(self) -> List[Dict[str, Any]]:
        result = await self.session.execute(
            select(
                Announcement.source_name,
                func.count(Announcement.id).label("count"),
            )
            .group_by(Announcement.source_name)
        )
        return [{"source_name": row[0], "count": row[1]} for row in result.all()]


class SubscriptionRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_subscriptions(self, user_id: UUID) -> List[Subscription]:
        result = await self.session.execute(
            select(Subscription)
            .options(selectinload(Subscription.category))
            .where(Subscription.user_id == user_id)
        )
        return list(result.scalars().all())

    async def get_subscribers_by_category(self, category_id: UUID) -> List[Subscription]:
        result = await self.session.execute(
            select(Subscription)
            .options(selectinload(Subscription.user))
            .where(Subscription.category_id == category_id)
        )
        return list(result.scalars().all())

    async def exists(self, user_id: UUID, category_id: UUID) -> bool:
        result = await self.session.execute(
            select(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.category_id == category_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def create(self, user_id: UUID, category_id: UUID) -> Subscription:
        subscription = Subscription(user_id=user_id, category_id=category_id)
        self.session.add(subscription)
        await self.session.flush()
        return subscription

    async def delete(self, user_id: UUID, category_id: UUID) -> bool:
        result = await self.session.execute(
            delete(Subscription).where(
                Subscription.user_id == user_id,
                Subscription.category_id == category_id,
            )
        )
        await self.session.flush()
        return result.rowcount > 0


class SavedAnnouncementRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_saved(self, user_id: UUID, offset: int = 0, limit: int = 10) -> List[SavedAnnouncement]:
        result = await self.session.execute(
            select(SavedAnnouncement)
            .options(selectinload(SavedAnnouncement.announcement))
            .where(SavedAnnouncement.user_id == user_id)
            .order_by(desc(SavedAnnouncement.created_at))
            .offset(offset)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def exists(self, user_id: UUID, announcement_id: UUID) -> bool:
        result = await self.session.execute(
            select(SavedAnnouncement).where(
                SavedAnnouncement.user_id == user_id,
                SavedAnnouncement.announcement_id == announcement_id,
            )
        )
        return result.scalar_one_or_none() is not None

    async def create(self, user_id: UUID, announcement_id: UUID) -> SavedAnnouncement:
        saved = SavedAnnouncement(user_id=user_id, announcement_id=announcement_id)
        self.session.add(saved)
        await self.session.flush()
        return saved

    async def delete(self, user_id: UUID, announcement_id: UUID) -> bool:
        result = await self.session.execute(
            delete(SavedAnnouncement).where(
                SavedAnnouncement.user_id == user_id,
                SavedAnnouncement.announcement_id == announcement_id,
            )
        )
        await self.session.flush()
        return result.rowcount > 0


class NotificationLogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: UUID, announcement_id: UUID,
                     status: str, error_message: Optional[str] = None) -> NotificationLog:
        log = NotificationLog(
            user_id=user_id,
            announcement_id=announcement_id,
            status=status,
            error_message=error_message,
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def was_sent(self, user_id: UUID, announcement_id: UUID) -> bool:
        result = await self.session.execute(
            select(NotificationLog).where(
                NotificationLog.user_id == user_id,
                NotificationLog.announcement_id == announcement_id,
            )
        )
        return result.scalar_one_or_none() is not None


class ScraperLogRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, source_name: str, status: str,
                     announcements_found: int = 0, announcements_new: int = 0,
                     error_message: Optional[str] = None) -> ScraperLog:
        log = ScraperLog(
            source_name=source_name,
            status=status,
            announcements_found=announcements_found,
            announcements_new=announcements_new,
            error_message=error_message,
        )
        self.session.add(log)
        await self.session.flush()
        return log

    async def update_finished(self, log_id: UUID, finished_at: datetime) -> None:
        await self.session.execute(
            update(ScraperLog).where(ScraperLog.id == log_id).values(finished_at=finished_at)
        )
        await self.session.flush()


class SearchHistoryRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user_id: UUID, query: str, results_count: int) -> SearchHistory:
        history = SearchHistory(
            user_id=user_id,
            query=query,
            results_count=results_count,
        )
        self.session.add(history)
        await self.session.flush()
        return history


class KeywordRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_all_active(self) -> List[Keyword]:
        result = await self.session.execute(
            select(Keyword).where(Keyword.is_active == True)
        )
        return list(result.scalars().all())

    async def get_by_keyword(self, keyword: str) -> Optional[Keyword]:
        result = await self.session.execute(
            select(Keyword).where(Keyword.keyword == keyword)
        )
        return result.scalar_one_or_none()


class SourceStatusRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_source(self, source_name: str) -> Optional[SourceStatus]:
        result = await self.session.execute(
            select(SourceStatus).where(SourceStatus.source_name == source_name)
        )
        return result.scalar_one_or_none()

    async def update_status(self, source_name: str, is_active: bool,
                            last_error: Optional[str] = None,
                            consecutive_errors: int = 0,
                            last_successful: Optional[datetime] = None) -> None:
        values = {
            "is_active": is_active,
            "updated_at": datetime.utcnow(),
        }
        if last_error is not None:
            values["last_error"] = last_error
        if consecutive_errors > 0:
            values["consecutive_errors"] = consecutive_errors
        if last_successful is not None:
            values["last_successful_scrape"] = last_successful

        await self.session.execute(
            update(SourceStatus).where(SourceStatus.source_name == source_name).values(**values)
        )
        await self.session.flush()

    async def create_or_update(self, source_name: str, is_active: bool,
                               last_error: Optional[str] = None,
                               consecutive_errors: int = 0,
                               last_successful: Optional[datetime] = None) -> None:
        existing = await self.get_by_source(source_name)
        if existing:
            await self.update_status(
                source_name, is_active, last_error, consecutive_errors, last_successful
            )
        else:
            status = SourceStatus(
                source_name=source_name,
                is_active=is_active,
                last_error=last_error,
                consecutive_errors=consecutive_errors,
                last_successful_scrape=last_successful,
            )
            self.session.add(status)
            await self.session.flush()
