import asyncio, logging, os
from aiogram import Bot, Dispatcher, F
from aiogram.exceptions import TelegramForbiddenError, TelegramRetryAfter
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message, InlineKeyboardButton as B, InlineKeyboardMarkup
from dotenv import load_dotenv
from core import DB, CATEGORIES
from source import fetch

load_dotenv()
db, dp = DB(), Dispatcher()
names = list(CATEGORIES)

def menu(user):
    mine = {v for k, v in db.subs(user) if k == "cat"}
    return InlineKeyboardMarkup(inline_keyboard=[
        [B(text=("✅ " if n in mine else "▫️ ") + n, callback_data=f"c{i}")] for i, n in enumerate(names)])

def card(r):
    lid, title, customer, cost, deadline = r
    lines = [f"📢 {title[:500]}", customer and f"🏢 {customer}", cost and f"💰 {cost}",
             deadline and f"⏳ {deadline}", f"🔗 https://etender.uzex.uz/lot/{lid}"]
    return "\n".join(x for x in lines if x)

@dp.message(Command("start"))
async def start(m: Message):
    await m.answer("Kategoriyalarni tanlang.\n/soz sement — kalit so'zga obuna (qayta yuborsangiz o'chadi)\n"
                   "/qidir sement — qidiruv\n/obunalar — ro'yxat", reply_markup=menu(m.from_user.id))

@dp.callback_query(F.data.startswith("c"))
async def pick(q: CallbackQuery):
    db.toggle(q.from_user.id, "cat", names[int(q.data[1:])])
    await q.message.edit_reply_markup(reply_markup=menu(q.from_user.id))
    await q.answer("Saqlandi")

@dp.message(Command("soz"))
async def word(m: Message, command: CommandObject):
    w = (command.args or "").strip().lower()
    if not 2 <= len(w) <= 50:
        return await m.answer("Misol: /soz sement")
    await m.answer("Obuna qo'shildi" if db.toggle(m.from_user.id, "word", w) else "Obuna o'chirildi")

@dp.message(Command("obunalar"))
async def mine(m: Message):
    await m.answer("\n".join(v for _, v in db.subs(m.from_user.id)) or "Obuna yo'q")

@dp.message(Command("qidir"))
async def search(m: Message, command: CommandObject):
    w = (command.args or "").strip()
    found = db.search(w) if w else []
    if not found:
        await m.answer("Hech narsa topilmadi. Misol: /qidir sement")
    for r in found:
        await m.answer(card(r))

async def worker(bot):
    while True:
        try:
            db.add_lots(await fetch())
        except Exception as e:
            logging.exception("Yig'ishda xato")
            for admin in filter(None, os.getenv("ADMIN_IDS", "").split(",")):
                try:
                    await bot.send_message(int(admin), f"Scraper xatosi: {type(e).__name__}")
                except Exception:
                    logging.exception("Adminga yuborilmadi")
        for user, *r in db.pending():
            try:
                await bot.send_message(user, card(r))
                db.mark(user, r[0])
            except TelegramForbiddenError:
                db.drop_user(user)
            except TelegramRetryAfter as e:
                await asyncio.sleep(e.retry_after)
            except Exception:
                logging.exception("Yuborishda xato")
            await asyncio.sleep(0.1)
        await asyncio.sleep(int(os.getenv("INTERVAL", "600")))

async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(os.environ["BOT_TOKEN"])
    task = asyncio.create_task(worker(bot))
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
