from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    settings.database_url,
    echo=settings.debug,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_session() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session


async def init_db() -> None:
    from app.database.models import User, Category, Announcement, AnnouncementCategory
    from app.database.models import Subscription, SavedAnnouncement, NotificationLog
    from app.database.models import ScraperLog, SearchHistory, Keyword, SourceStatus

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
