# UZEX Tender Assistant (MVP)

1. `python -m venv .venv`, faollashtiring, `pip install -r requirements.txt`
2. `.env.example` ni `.env` ga nusxalab, @BotFather bergan BOT_TOKEN ni yozing.
3. etender.uzex.uz/lots/1/0 ni oching → F12 → Network → `TradeList` → Payload.
   Undagi JSON ni `request.json` fayliga saqlang.
4. `python source.py` bitta yozuvni chiqaradi. Maydon nomlarini `map.json` ga yozing.
5. `python bot.py`

Test: `pytest`

Cheklovlar: faqat bitta so'rovdagi lotlar olinadi (sahifalash yo'q); uzex.uz qo'shilmagan.
Ishga tushirishdan oldin UZEX foydalanish shartlarini tekshiring.
