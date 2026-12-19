import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.ai_classifier import AIClassifier
from app.scrapers.base import AnnouncementData, BaseScraper
from app.utils.helpers import clean_text, format_price, format_date


class TestAIClassifier:
    def test_classify_with_keywords_construction(self):
        classifier = AIClassifier()
        # Override client to None to force keyword fallback
        classifier._client = None

        result = asyncio.run(classifier.classify(
            title="Beton yetkazish",
            description="Qurilish uchun beton",
        ))
        assert result is not None

    def test_classify_with_keywords_food(self):
        classifier = AIClassifier()
        classifier._client = None

        result = asyncio.run(classifier.classify(
            title="Oziq-ovqat mahsulotlari",
            description="Non va mayda yetkazish",
        ))
        assert result is not None

    def test_classify_no_match(self):
        classifier = AIClassifier()
        classifier._client = None

        result = asyncio.run(classifier.classify(
            title="Noma'lum narsa",
            description="Hech narsa",
        ))
        # Should return "boshqa-mahsulot-va-xizmatlar" or None
        assert result is None or result == "boshqa-mahsulot-va-xizmatlar"


class TestHelpers:
    def test_clean_text(self):
        assert clean_text("  hello   world  ") == "hello world"
        assert clean_text(None) is None
        assert clean_text("") is None

    def test_format_price(self):
        assert format_price(1000.50, "UZS") == "1,000.50 UZS"
        assert format_price(None) == "Nomalum"

    def test_format_date(self):
        from datetime import datetime
        dt = datetime(2026, 12, 17, 10, 30, 0)
        assert format_date(dt) == "17.12.2026 10:30"
        assert format_date(None) == "Nomalum"


class TestAnnouncementData:
    def test_creation(self):
        ann = AnnouncementData(
            source_id="123",
            source_name="uzex.uz",
            title="Test announcement",
            source_url="https://uzex.uz/trade/offer/123",
        )
        assert ann.source_id == "123"
        assert ann.title == "Test announcement"
        assert ann.price is None


class TestBaseScraper:
    def test_clean_text(self):
        class TestScraper(BaseScraper):
            async def scrape(self):
                return []

        scraper = TestScraper("test", "https://example.com")
        assert scraper.clean_text("  spaced  text  ") == "spaced text"

    def test_parse_price(self):
        class TestScraper(BaseScraper):
            async def scrape(self):
                return []

        scraper = TestScraper("test", "https://example.com")
        assert scraper.parse_price("1000,50") == 1000.5
        assert scraper.parse_price("1 000") == 1000.0
        assert scraper.parse_price(None) is None
        assert scraper.parse_price("invalid") is None
