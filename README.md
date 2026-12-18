# UZEX Tender Assistant

Professional Telegram bot for monitoring Uzbekistan electronic tenders and commodity exchange offers.

## Overview

UZEX Tender Assistant collects announcements from:
- **etender.uzex.uz** - Electronic tenders and lots
- **uzex.uz** - Commodity exchange offers (birja savdolari)

The bot categorizes announcements, provides search and filtering, and sends automatic notifications to subscribed users via Telegram.

## Features

- **Announcement Collection**: Automatic scraping from both sources with pagination support
- **Categorization**: 18+ categories with dynamic management and AI-powered classification
- **Smart Search**: Search by title, keyword, category, region, organization, price range, date
- **Subscriptions**: Subscribe to categories with automatic notifications
- **Saved Announcements**: Bookmark favorite announcements
- **Admin Panel**: Statistics, user management, scraper control, broadcast messages
- **Multi-language**: Uzbek and Russian
- **Docker Ready**: Production-ready deployment with Docker Compose

## Technology Stack

- **Python 3.12+**
- **aiogram 3.x** - Telegram Bot framework
- **FastAPI** - Web framework
- **SQLAlchemy 2.x** - ORM
- **PostgreSQL** - Database
- **Alembic** - Database migrations
- **Playwright** - Web scraping (etender.uzex.uz)
- **BeautifulSoup4 + httpx** - HTML scraping (uzex.uz)
- **APScheduler** - Background tasks
- **Redis** - Caching and task queue
- **Docker & Docker Compose** - Deployment

## Project Structure

```
uzex_tender_bot/
├── app/
│   ├── main.py              # Bot entry point
│   ├── config.py            # Configuration (pydantic-settings)
│   ├── bot.py               # Bot setup
│   ├── handlers/            # Telegram handlers
│   │   ├── start.py
│   │   ├── categories.py
│   │   ├── search.py
│   │   ├── announcements.py
│   │   ├── subscriptions.py
│   │   ├── saved.py
│   │   ├── settings.py
│   │   └── admin.py
│   ├── keyboards/           # Inline keyboards
│   │   ├── main.py
│   │   ├── categories.py
│   │   ├── search.py
│   │   ├── announcements.py
│   │   ├── subscriptions.py
│   │   ├── saved.py
│   │   ├── settings.py
│   │   └── admin.py
│   ├── database/            # Database layer
│   │   ├── models.py        # SQLAlchemy models
│   │   ├── repository.py    # Data access layer
│   │   ├── session.py       # Database session
│   │   └── migrations/      # Alembic migrations
│   ├── scrapers/            # Web scrapers
│   │   ├── base.py          # Base scraper class
│   │   ├── uzex_scraper.py  # uzex.uz scraper
│   │   └── etender_scraper.py  # etender.uzex.uz scraper
│   ├── services/            # Business logic
│   │   ├── announcement_service.py
│   │   ├── category_service.py
│   │   ├── notification_service.py
│   │   ├── search_service.py
│   │   ├── subscription_service.py
│   │   ├── saved_announcement_service.py
│   │   └── ai_classifier.py
│   ├── scheduler/           # Background tasks
│   │   └── worker.py
│   ├── middlewares/         # Middlewares
│   │   └── logging.py
│   └── utils/               # Utilities
│       ├── logger.py
│       └── helpers.py
├── tests/                   # Tests
├── logs/                    # Log files
├── .env.example             # Environment variables template
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── alembic.ini
└── README.md
```

## Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd uzex_tender_bot
   ```

2. **Install Python 3.12+**

3. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\activate  # Windows
   source venv/bin/activate  # Linux/Mac
   ```

4. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

5. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your values
   ```

   Required settings:
   - `BOT_TOKEN` - Telegram bot token from @BotFather
   - `ADMIN_IDS` - List of admin Telegram user IDs (JSON format: `[123456789]`)
   - `DATABASE_URL` - PostgreSQL connection string

6. **Setup PostgreSQL**
   ```bash
   createdb uzex_tender_db
   ```

7. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

8. **Run the bot**
   ```bash
   python app/main.py
   ```

### Docker Deployment

1. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your production values
   ```

2. **Start all services**
   ```bash
   docker-compose up -d
   ```

3. **View logs**
   ```bash
   docker-compose logs -f bot
   docker-compose logs -f worker
   ```

### VPS Deployment (Ubuntu)

1. **Update system**
   ```bash
   sudo apt update && sudo apt upgrade -y
   ```

2. **Install Docker and Docker Compose**
   ```bash
   curl -fsSL https://get.docker.com -o get-docker.sh
   sudo sh get-docker.sh
   sudo apt install -y docker-compose-plugin
   ```

3. **Clone and deploy**
   ```bash
   git clone <repository-url>
   cd uzex_tender_bot
   cp .env.example .env
   nano .env  # Configure your settings
   docker-compose up -d
   ```

4. **Set up Nginx (for webhook mode, optional)**
   ```bash
   sudo apt install -y nginx
   # Configure Nginx to proxy to the bot webhook
   ```

## Configuration

### Environment Variables (.env)

| Variable | Description | Default |
|----------|-------------|---------|
| `BOT_TOKEN` | Telegram bot token | Required |
| `ADMIN_IDS` | Admin user IDs (JSON array) | `[]` |
| `DATABASE_URL` | PostgreSQL connection string | Local PostgreSQL |
| `REDIS_URL` | Redis connection string | Local Redis |
| `AI_PROVIDER` | AI provider (openai, etc.) | `openai` |
| `AI_API_KEY` | AI API key | None |
| `AI_MODEL` | AI model name | `gpt-4o-mini` |
| `SCRAPER_INTERVAL_MINUTES` | Scraper run interval | 30 |
| `SCRAPER_TIMEOUT_SECONDS` | Scraper timeout | 30 |
| `SCRAPER_MAX_RETRIES` | Max scraper retries | 3 |
| `NOTIFICATION_RATE_LIMIT` | Messages per second | 30 |
| `LOG_LEVEL` | Logging level | INFO |
| `ENVIRONMENT` | Environment (development/production) | development |
| `DEBUG` | Debug mode | true |

## Usage

### Bot Commands

- `/start` - Start the bot and show main menu
- `/categories` - Browse categories
- `/search` - Search announcements
- `/subscriptions` - Manage subscriptions
- `/saved` - View saved announcements
- `/settings` - User settings
- `/help` - Show help

### Main Menu Options

1. **📂 Kategoriyalar** - Browse announcements by category
2. **🔎 E'lonlarni qidirish** - Search announcements with filters
3. **🆕 Yangi e'lonlar** - View latest announcements
4. **⭐ Saqlangan e'lonlar** - View saved bookmarks
5. **🔔 Mening obunalarim** - Manage category subscriptions
6. **⚙️ Sozlamalar** - Language, notifications, frequency
7. **ℹ️ Bot haqida** - Bot information

### Categories

1. Qurilish va qurilish materiallari
2. Tamirlash va montaj ishleri
3. Oziq-ovqat mahsulotlari
4. Tibbiyot va farmatsevtika
5. Kompyuter va IT texnologiyalar
6. Ofis texnikalari
7. Mebel va interyer
8. Kiyim-kechak va tekstil
9. Transport va avtomobil
10. Yoqilg'i va energetika
11. Metall va metall mahsulotlari
12. Kimyo mahsulotlari
13. Qishloq xo'jaligi
14. Sanoat uskunalari
15. Xizmat ko'rsatish
16. Ta'lim xizmatlari
17. Logistika va transport xizmatlari
18. Boshqa mahsulot va xizmatlar

### Notification Frequencies

- **Darhol** - Instant notifications
- **Har 30 daqiqada** - Every 30 minutes
- **Har 1 soatda** - Every hour
- **Kunlik jamlanma** - Daily digest

## Admin Panel

Admin panel is accessible via the main menu for users listed in `ADMIN_IDS`.

Admin features:
1. Overall statistics
2. User count
3. Today's new announcements
4. Total announcements
5. Source statistics
6. Category management
7. Keyword management
8. Scraper status check
9. Manual scraper run
10. User management
11. Announcement search
12. Broadcast messages
13. Error logs
14. Data export

## Scrapers

### Uzex Scraper (`uzex_scraper.py`)

Scrapes from `https://uzex.uz/Trade/OffersSumNew` using httpx and BeautifulSoup. Supports pagination.

Data extracted:
- Announcement ID and number
- Product name
- Price, currency, quantity, unit
- Region, organization
- Publication date
- Source URL

### Etender Scraper (`etender_scraper.py`)

Scrapes from `https://etender.uzex.uz/lots/1/0` using Playwright (Chromium headless).

Data extracted:
- Lot ID and title
- Organization
- Price
- Publication date
- Source URL

## AI Classification

The bot uses AI for categorizing announcements when possible, with a keyword-based fallback:

1. AI provider (OpenAI) classifies based on title, description, organization
2. If AI is unavailable, keyword-based classification is used
3. Unclassified announcements go to "Boshqa" category

Configure AI in `.env`:
```
AI_PROVIDER=openai
AI_API_KEY=your-api-key
AI_MODEL=gpt-4o-mini
```

## Testing

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_basic.py -v

# Run with coverage
pytest --cov=app
```

## Database

### Tables

- `users` - Telegram users
- `categories` - Announcement categories
- `announcements` - Collected announcements
- `announcement_categories` - Announcement-category links
- `subscriptions` - User category subscriptions
- `saved_announcements` - User saved announcements
- `notification_logs` - Notification delivery logs
- `scraper_logs` - Scraper execution logs
- `search_history` - User search history
- `keywords` - Classification keywords
- `source_status` - Scraper source health status

### Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Logging

Logs are written to:
- Console (stdout)
- `logs/bot.log` (rotating, 10MB per file, 5 backups)

## Security

- Bot token stored in `.env` (not in code)
- Database credentials in `.env`
- Admin access restricted by `ADMIN_IDS`
- SQL injection prevented via SQLAlchemy ORM
- Input validation on all user inputs
- No secrets in logs
- Rate limiting for notifications

## Rate Limiting

- Telegram API rate limits respected (30 messages/second)
- Failed notifications retried with exponential backoff
- Blocked users detected and managed
- Scraper requests throttled with configurable intervals

## License

MIT

## Support

For issues and feature requests, please create an issue in the repository.
