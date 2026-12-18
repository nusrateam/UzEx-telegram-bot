import asyncio
import logging
import re
from datetime import datetime, timezone
from typing import List, Optional

from playwright.async_api import async_playwright, Browser, Page

from app.config import settings
from app.scrapers.base import BaseScraper, AnnouncementData
from app.database.session import AsyncSessionLocal
from app.database.repository import AnnouncementRepository
from app.utils.logger import get_logger

logger = get_logger(__name__)


class EtenderScraper(BaseScraper):
    """Scraper for etender.uzex.uz - electronic tenders and lots."""

    def __init__(self):
        super().__init__(
            source_name="etender.uzex.uz",
            base_url="https://etender.uzex.uz",
        )
        self.lots_url = "https://etender.uzex.uz/lots/1/0"

    async def scrape(self) -> List[AnnouncementData]:
        """Scrape announcements from etender.uzex.uz."""
        announcements: List[AnnouncementData] = []
        browser: Optional[Browser] = None

        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(
                    headless=True,
                    args=["--no-sandbox", "--disable-setuid-sandbox"],
                )
                page = await browser.new_page()
                page.set_default_timeout(settings.scraper_timeout_seconds * 1000)

                await page.goto(self.lots_url, wait_until="networkidle")
                await asyncio.sleep(3)

                content = await page.content()
                announcements = self._parse_angular_content(content)

                if not announcements:
                    announcements = await self._scrape_with_playwright(page)

        except Exception as e:
            logger.error(f"Error scraping etender.uzex.uz: {e}")
            await self.update_source_status(
                AsyncSessionLocal,
                is_active=True,
                last_error=str(e),
                consecutive_errors=1,
            )
            raise

        finally:
            if browser:
                await browser.close()

        return announcements

    async def _scrape_with_playwright(self, page: Page) -> List[AnnouncementData]:
        """Scrape using Playwright interaction."""
        announcements = []

        try:
            lot_cards = await page.query_selector_all(".lot-card, .tender-card, .announcement-card, [class*='lot'], [class*='tender']")

            for card in lot_cards[:50]:
                try:
                    title_el = await card.query_selector("h3, h4, .title, .lot-title, a")
                    title = await title_el.inner_text() if title_el else "Nomi belgilanmagan"

                    link_el = await card.query_selector("a")
                    href = await link_el.get_attribute("href") if link_el else None
                    source_url = f"{self.base_url}{href}" if href and href.startswith("/") else href or self.base_url

                    source_id = href.split("/")[-1] if href else str(id(card))

                    price_el = await card.query_selector(".price, .cost, [class*='price'], [class*='cost']")
                    price_text = await price_el.inner_text() if price_el else None
                    price = self.parse_price(price_text) if price_text else None

                    org_el = await card.query_selector(".organization, .org, [class*='org']")
                    organization = await org_el.inner_text() if org_el else None

                    date_el = await card.query_selector(".date, .time, [class*='date'], [class*='time']")
                    date_text = await date_el.inner_text() if date_el else None
                    published_at = self.parse_datetime(date_text) if date_text else None

                    announcements.append(AnnouncementData(
                        source_id=source_id,
                        source_name=self.source_name,
                        title=self.clean_text(title),
                        source_url=source_url,
                        price=price,
                        organization=self.clean_text(organization) if organization else None,
                        published_at=published_at,
                        status="active",
                        raw_data={"scraped_with": "playwright"},
                    ))
                except Exception as e:
                    logger.error(f"Error parsing lot card: {e}")
                    continue

        except Exception as e:
            logger.error(f"Error in Playwright scraping: {e}")

        return announcements

    def _parse_angular_content(self, html: str) -> List[AnnouncementData]:
        """Parse server-rendered or embedded Angular state."""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(html, "lxml")
        announcements = []

        scripts = soup.find_all("script")
        for script in scripts:
            if script.string and ("__NG_STATE__" in script.string or "lots" in script.string.lower()):
                text = script.string
                lot_matches = re.findall(r'"id"\s*:\s*"([^"]+)"', text)
                for lot_id in lot_matches[:20]:
                    announcements.append(AnnouncementData(
                        source_id=lot_id,
                        source_name=self.source_name,
                        title="Tender lot",
                        source_url=f"{self.base_url}/lots/{lot_id}",
                        status="active",
                        raw_data={"source": "angular_state"},
                    ))

        return announcements
