import asyncio
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
from uuid import uuid4

from playwright.async_api import async_playwright, Browser, Page
from bs4 import BeautifulSoup
from httpx import AsyncClient
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.database.models import Announcement
from app.database.repository import AnnouncementRepository, ScraperLogRepository, SourceStatusRepository
from app.database.session import AsyncSessionLocal
from app.utils.logger import get_logger

logger = get_logger(__name__)


class AnnouncementData:
    """Standard announcement data structure."""

    def __init__(
        self,
        source_id: str,
        source_name: str,
        title: str,
        source_url: str,
        announcement_number: Optional[str] = None,
        description: Optional[str] = None,
        price: Optional[float] = None,
        currency: Optional[str] = "UZS",
        quantity: Optional[float] = None,
        unit: Optional[str] = None,
        region: Optional[str] = None,
        organization: Optional[str] = None,
        published_at: Optional[datetime] = None,
        trade_start_at: Optional[datetime] = None,
        deadline_at: Optional[datetime] = None,
        status: Optional[str] = None,
        raw_data: Optional[Dict[str, Any]] = None,
    ):
        self.source_id = source_id
        self.source_name = source_name
        self.title = title
        self.source_url = source_url
        self.announcement_number = announcement_number
        self.description = description
        self.price = price
        self.currency = currency
        self.quantity = quantity
        self.unit = unit
        self.region = region
        self.organization = organization
        self.published_at = published_at
        self.trade_start_at = trade_start_at
        self.deadline_at = deadline_at
        self.status = status
        self.raw_data = raw_data or {}


class BaseScraper(ABC):
    """Base class for all scrapers."""

    def __init__(self, source_name: str, base_url: str):
        self.source_name = source_name
        self.base_url = base_url
        self.logger = get_logger(f"{__name__}.{source_name}")

    @abstractmethod
    async def scrape(self) -> List[AnnouncementData]:
        """Scrape announcements from the source."""
        pass

    async def parse_page(self, html: str) -> BeautifulSoup:
        """Parse HTML with BeautifulSoup."""
        return BeautifulSoup(html, "lxml")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def fetch_with_httpx(self, url: str, **kwargs) -> str:
        """Fetch page content using httpx with retry."""
        async with AsyncClient(timeout=settings.scraper_timeout_seconds) as client:
            response = await client.get(url, **kwargs)
            response.raise_for_status()
            return response.text

    async def save_scraper_log(
        self,
        session: AsyncSessionLocal,
        status: str,
        announcements_found: int = 0,
        announcements_new: int = 0,
        error_message: Optional[str] = None,
    ) -> None:
        """Save scraper execution log."""
        async with session() as db:
            repo = ScraperLogRepository(db)
            await repo.create(
                source_name=self.source_name,
                status=status,
                announcements_found=announcements_found,
                announcements_new=announcements_new,
                error_message=error_message,
            )

    async def update_source_status(
        self,
        session: AsyncSessionLocal,
        is_active: bool,
        last_error: Optional[str] = None,
        consecutive_errors: int = 0,
        last_successful: Optional[datetime] = None,
    ) -> None:
        """Update source status."""
        async with session() as db:
            repo = SourceStatusRepository(db)
            await repo.create_or_update(
                source_name=self.source_name,
                is_active=is_active,
                last_error=last_error,
                consecutive_errors=consecutive_errors,
                last_successful=last_successful,
            )

    def clean_text(self, text: Optional[str]) -> Optional[str]:
        """Clean and normalize text."""
        if not text:
            return None
        return " ".join(text.split())

    def parse_price(self, value: Any) -> Optional[float]:
        """Parse price value to float."""
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            cleaned = value.replace(",", ".").replace(" ", "").replace("sum", "").replace("so‘m", "").replace("so'm", "")
            try:
                return float(cleaned)
            except ValueError:
                return None
        return None

    def parse_datetime(self, value: Any) -> Optional[datetime]:
        """Parse datetime value."""
        if not value:
            return None
        if isinstance(value, datetime):
            return value
        try:
            return datetime.fromisoformat(str(value))
        except (ValueError, TypeError):
            return None
