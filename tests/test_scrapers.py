import pytest
from unittest.mock import AsyncMock, MagicMock, patch


@pytest.mark.asyncio
async def test_uzex_scraper_parse_row():
    from app.scrapers.uzex_scraper import UzexScraper
    from bs4 import BeautifulSoup

    scraper = UzexScraper()

    html = """
    <tr>
        <td>552</td>
        <td><a href="/trade/offer/552" title="Сера техническая, ООО Шуртан ГХК (250300900)">Сера техническая (250300900)</a></td>
        <td><div class='fixpercent'><i class='icon icon-arrow-long-up'></i></div></td>
        <td>1</td>
        <td>tonna</td>
        <td>2050000,0000</td>
        <td>10</td>
        <td>Qashqadaryo oblast</td>
        <td><p>09:11:55-17-12-2026</p></td>
    </tr>
    """
    soup = BeautifulSoup(html, "lxml")
    row = soup.find("tr")
    cells = row.find_all("td")

    result = scraper._parse_row(cells)
    assert result is not None
    assert result.source_id == "552"
    assert result.source_name == "uzex.uz"
    assert result.price == 2050000.0
    assert result.quantity == 10.0


@pytest.mark.asyncio
async def test_announcement_service_save():
    from app.services.announcement_service import AnnouncementService

    service = AnnouncementService()
    # This would normally hit the database, so we mock
    with patch("app.services.announcement_service.AsyncSessionLocal") as mock_session:
        mock_db = AsyncMock()
        mock_session.return_value.__aenter__.return_value = mock_db

        from app.database.repository import AnnouncementRepository
        with patch.object(AnnouncementRepository, "get_by_source", return_value=None):
            with patch.object(AnnouncementRepository, "create") as mock_create:
                mock_create.return_value = MagicMock(id="test-id")
                result = await service.save_announcements([
                    {
                        "source_id": "1",
                        "source_name": "uzex.uz",
                        "title": "Test",
                        "source_url": "https://uzex.uz/test",
                    }
                ])
                assert result[0] >= 1  # found count


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
