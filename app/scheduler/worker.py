import asyncio
import logging
from datetime import datetime, timezone

from aiogram import Bot
from app.config import settings
from app.scrapers.uzex_scraper import UzexScraper
from app.scrapers.etender_scraper import EtenderScraper
from app.services.announcement_service import AnnouncementService
from app.services.category_service import CategoryService
from app.services.notification_service import NotificationService
from app.database.session import AsyncSessionLocal
from app.database.repository import ScraperLogRepository, SourceStatusRepository
from app.utils.logger import get_logger

logger = get_logger(__name__)


class SchedulerWorker:
    def __init__(self, bot: Bot):
        self.bot = bot
        self.running = False
        self.interval_minutes = settings.scraper_interval_minutes

    async def start(self):
        self.running = True
        logger.info(f"Scheduler started with {self.interval_minutes} minute interval")

        while self.running:
            try:
                await self.run_scrapers()
                await self.send_notifications()
            except Exception as e:
                logger.error(f"Scheduler error: {e}")

            await asyncio.sleep(self.interval_minutes * 60)

    async def stop(self):
        self.running = False

    async def run_scrapers(self):
        scrapers = [UzexScraper(), EtenderScraper()]
        announcement_service = AnnouncementService()

        for scraper in scrapers:
            try:
                logger.info(f"Running scraper: {scraper.source_name}")
                announcements_data = await scraper.scrape()

                data_list = []
                for ann in announcements_data:
                    data_list.append({
                        "source_id": ann.source_id,
                        "source_name": ann.source_name,
                        "title": ann.title,
                        "source_url": ann.source_url,
                        "announcement_number": ann.announcement_number,
                        "description": ann.description,
                        "price": ann.price,
                        "currency": ann.currency,
                        "quantity": ann.quantity,
                        "unit": ann.unit,
                        "region": ann.region,
                        "organization": ann.organization,
                        "published_at": ann.published_at,
                        "trade_start_at": ann.trade_start_at,
                        "deadline_at": ann.deadline_at,
                        "status": ann.status,
                        "raw_data": ann.raw_data,
                    })

                found, new_count = await announcement_service.save_announcements(data_list)

                async with AsyncSessionLocal() as session:
                    log_repo = ScraperLogRepository(session)
                    status_repo = SourceStatusRepository(session)

                    await log_repo.create(
                        source_name=scraper.source_name,
                        status="success",
                        announcements_found=found,
                        announcements_new=new_count,
                    )
                    await status_repo.create_or_update(
                        source_name=scraper.source_name,
                        is_active=True,
                        last_successful=datetime.now(timezone.utc),
                        consecutive_errors=0,
                    )
                    await session.commit()

                logger.info(
                    f"Scraper {scraper.source_name}: found={found}, new={new_count}"
                )

            except Exception as e:
                logger.error(f"Scraper {scraper.source_name} failed: {e}")
                async with AsyncSessionLocal() as session:
                    log_repo = ScraperLogRepository(session)
                    status_repo = SourceStatusRepository(session)

                    await log_repo.create(
                        source_name=scraper.source_name,
                        status="error",
                        error_message=str(e),
                    )
                    existing = await status_repo.get_by_source(scraper.source_name)
                    consecutive = (existing.consecutive_errors + 1) if existing else 1
                    await status_repo.create_or_update(
                        source_name=scraper.source_name,
                        is_active=consecutive < 5,
                        last_error=str(e),
                        consecutive_errors=consecutive,
                    )
                    await session.commit()

    async def send_notifications(self):
        notification_service = NotificationService()
        category_service = CategoryService()
        announcement_service = AnnouncementService()

        recent_announcements = await announcement_service.get_recent_announcements(hours=1)

        for announcement in recent_announcements:
            if not announcement.category_id:
                continue

            subscribers = await notification_service.get_active_subscribers(
                announcement.category_id
            )

            for sub in subscribers:
                try:
                    already_sent = await notification_service.was_notification_sent(
                        sub.user_id, announcement.id
                    )
                    if already_sent:
                        continue

                    await self._send_announcement_notification(
                        sub.user, announcement
                    )

                    await notification_service.log_notification(
                        sub.user_id, announcement.id, "sent"
                    )

                except Exception as e:
                    logger.error(
                        f"Failed to notify user {sub.user_id}: {e}"
                    )
                    await notification_service.log_notification(
                        sub.user_id, announcement.id, "failed", str(e)
                    )
                    if "blocked" in str(e).lower() or "deactivated" in str(e).lower():
                        await notification_service.block_user(sub.user_id)

    async def _send_announcement_notification(self, user, announcement):
        from app.keyboards.announcements import get_announcement_keyboard

        text = (
            f"📢 <b>YANGI E'LON</b>\n\n"
            f"📌 <b>Nomi:</b> {announcement.title}\n"
        )

        if announcement.category_id:
            cat_service = CategoryService()
            category = await cat_service.get_category_by_id(announcement.category_id)
            if category:
                text += f"📂 <b>Kategoriya:</b> {category.name}\n"

        if announcement.organization:
            text += f"🏢 <b>Tashkilot:</b> {announcement.organization}\n"

        if announcement.price is not None:
            text += f"💰 <b>Boshlang'ich narx:</b> {announcement.price} {announcement.currency or 'UZS'}\n"

        if announcement.quantity is not None:
            text += f"📦 <b>Miqdor:</b> {announcement.quantity} {announcement.unit or ''}\n"

        if announcement.region:
            text += f"📍 <b>Hudud:</b> {announcement.region}\n"

        if announcement.published_at:
            text += f"📅 <b>E'lon sanasi:</b> {announcement.published_at.strftime('%d.%m.%Y')}\n"

        if announcement.deadline_at:
            text += f"⏳ <b>Yakunlanish muddati:</b> {announcement.deadline_at.strftime('%d.%m.%Y')}\n"

        text += f"🌐 <b>Manba:</b> {announcement.source_name}\n"
        text += f"🔗 <b>Batafsil ma'lumot:</b> {announcement.source_url}\n"

        keyboard = get_announcement_keyboard(announcement.id)

        await self.bot.send_message(
            chat_id=user.telegram_id,
            text=text,
            reply_markup=keyboard,
            disable_web_page_preview=True,
        )
