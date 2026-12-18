import asyncio
import logging
import re
from datetime import datetime, timezone
from typing import List, Optional
from uuid import uuid4

from bs4 import BeautifulSoup
from httpx import AsyncClient
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config import settings
from app.scrapers.base import BaseScraper, AnnouncementData
from app.database.session import AsyncSessionLocal
from app.database.repository import AnnouncementRepository
from app.utils.logger import get_logger

logger = get_logger(__name__)


class UzexScraper(BaseScraper):
    """Scraper for uzex.uz birja savdolari."""

    def __init__(self):
        super().__init__(
            source_name="uzex.uz",
            base_url="https://uzex.uz",
        )
        self.offers_url = "https://uzex.uz/Trade/OffersSumNew"

    async def scrape(self) -> List[AnnouncementData]:
        """Scrape announcements from uzex.uz."""
        announcements: List[AnnouncementData] = []
        page = 1
        max_pages = 50

        while page <= max_pages:
            try:
                page_announcements, has_next = await self._scrape_page(page)
                announcements.extend(page_announcements)

                if not has_next or not page_announcements:
                    break

                page += 1
                await asyncio.sleep(1)

            except Exception as e:
                logger.error(f"Error scraping page {page}: {e}")
                break

        return announcements

    async def _scrape_page(self, page: int) -> tuple[List[AnnouncementData], bool]:
        """Scrape a single page of offers."""
        params = {"page": page, "status": "1", "length": "10"}
        html = await self.fetch_with_httpx(self.offers_url, params=params)
        soup = await self.parse_page(html)

        table = soup.find("table")
        if not table:
            return [], False

        rows = table.find_all("tr")[1:]  # Skip header
        if not rows:
            return [], False

        announcements = []
        for row in rows:
            cells = row.find_all("td")
            if len(cells) < 8:
                continue

            try:
                announcement = self._parse_row(cells)
                if announcement:
                    announcements.append(announcement)
            except Exception as e:
                logger.error(f"Error parsing row: {e}")
                continue

        pagination = soup.find("div", class_="pagination")
        has_next = False
        if pagination:
            next_link = pagination.find("a", string=re.compile(r"\d+|»|next", re.IGNORECASE))
            if next_link and "active" not in next_link.get("class", []):
                has_next = True

        return announcements, has_next

    def _parse_row(self, cells) -> Optional[AnnouncementData]:
        """Parse a table row into AnnouncementData."""
        try:
            id_cell = cells[0].get_text(strip=True)
            source_id = id_cell

            link_cell = cells[1]
            link_tag = link_cell.find("a")
            title = self.clean_text(link_tag.get_text(strip=True)) if link_tag else self.clean_text(link_cell.get_text(strip=True))
            source_url = f"{self.base_url}{link_tag.get('href')}" if link_tag and link_tag.get("href") else f"{self.base_url}/trade/offer/{source_id}"

            quantity_text = cells[4].get_text(strip=True) if len(cells) > 4 else ""
            unit = cells[5].get_text(strip=True) if len(cells) > 5 else None
            price_text = cells[6].get_text(strip=True) if len(cells) > 6 else "0"
            quantity_val_text = cells[7].get_text(strip=True) if len(cells) > 7 else None
            region_text = cells[8].get_text(strip=True) if len(cells) > 8 else None
            date_cell = cells[9] if len(cells) > 9 else None

            price = self.parse_price(price_text)
            quantity = self.parse_price(quantity_val_text) if quantity_val_text else None

            published_at = None
            trade_start_at = None
            if date_cell:
                date_text = self.clean_text(date_cell.get_text(" ", strip=True))
                published_at = self._parse_uz_date(date_text)

            organization = None
            if link_tag:
                title_attr = link_tag.get("title", "")
                if "(" in title_attr:
                    parts = title_attr.split("(")
                    if len(parts) > 1:
                        org_part = parts[1].rstrip(")")
                        organization = org_part.strip()

            return AnnouncementData(
                source_id=source_id,
                source_name=self.source_name,
                title=title or "Nomi belgilanmagan",
                source_url=source_url,
                quantity=quantity,
                unit=unit,
                price=price,
                region=region_text,
                organization=organization,
                published_at=published_at,
                trade_start_at=trade_start_at,
                status="active",
                raw_data={
                    "id_cell": id_cell,
                    "quantity_text": quantity_text,
                    "date_text": date_text if date_cell else None,
                },
            )
        except Exception as e:
            logger.error(f"Error parsing row: {e}")
            return None

    def _parse_uz_date(self, date_text: str) -> Optional[datetime]:
        """Parse Uzbek date format like 09:11:55-17-12-2026."""
        try:
            match = re.search(r"(\d{2})-(\d{2})-(\d{4})", date_text)
            if match:
                day, month, year = match.groups()
                return datetime(int(year), int(month), int(day), tzinfo=timezone.utc)
        except (ValueError, TypeError):
            pass
        return None
