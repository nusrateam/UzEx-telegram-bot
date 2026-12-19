"""Baza, kategoriyalash va obuna mantig'i."""
import re, sqlite3

TR = str.maketrans({**dict(zip("абвгдезийклмнопрстуфхэ", "abvgdeziyklmnoprstufxe")),
    "ё":"yo","ж":"j","ц":"s","ч":"ch","ш":"sh","щ":"sh","ю":"yu","я":"ya","ы":"i",
    "ь":"","ъ":"","ў":"o","қ":"q","ғ":"g","ҳ":"h","'":"","‘":"","’":"","ʻ":"","`":""})

def norm(s):
    return (s or "").lower().translate(TR)

CATEGORIES = {
    "Qurilish va ta'mirlash": "qurilish tamirlash sement armatura beton gisht stroitel remont kirpich",
    "Oziq-ovqat": "oziq-ovqat gosht un shakar sut produkti pitani myaso",
    "Tibbiyot": "tibbiy dori farmatsevt meditsin lekarstv",
    "Kompyuter va IT": "kompyuter noutbuk server dasturiy printer programm",
    "Mebel": "mebel stol stul shkaf",
    "Transport": "transport avtomobil mototsikl logistika avtobus",
    "Boshqa": "",
}

def categorize(title):
    t = norm(title)
    found = [c for c, words in CATEGORIES.items()
             if any(re.search(r"\b" + re.escape(norm(w)) + (r"\b" if len(w) < 4 else ""), t)
                    for w in words.split())]
    return found or ["Boshqa"]

class DB:
    def __init__(self, path="bot.db"):
        self.c = sqlite3.connect(path)
        self.c.executescript("""
        CREATE TABLE IF NOT EXISTS lots(id TEXT PRIMARY KEY, title TEXT, customer TEXT, cost TEXT, deadline TEXT);
        CREATE TABLE IF NOT EXISTS subs(user INTEGER, kind TEXT, value TEXT, UNIQUE(user,kind,value));
        CREATE TABLE IF NOT EXISTS outbox(user INTEGER, lot TEXT, sent INTEGER DEFAULT 0, UNIQUE(user,lot));
        """)

    def toggle(self, user, kind, value):
        with self.c:
            cur = self.c.execute("DELETE FROM subs WHERE user=? AND kind=? AND value=?", (user, kind, value))
            if cur.rowcount:
                return False
            self.c.execute("INSERT INTO subs VALUES(?,?,?)", (user, kind, value))
            return True

    def subs(self, user):
        return self.c.execute("SELECT kind,value FROM subs WHERE user=?", (user,)).fetchall()

    def drop_user(self, user):
        with self.c:
            self.c.execute("DELETE FROM subs WHERE user=?", (user,))
            self.c.execute("DELETE FROM outbox WHERE user=?", (user,))

    def add_lots(self, lots):
        """Yangilarini saqlaydi va navbatga qo'yadi. Birinchi yuklashda xabar yubormaydi."""
        first = not self.c.execute("SELECT 1 FROM lots LIMIT 1").fetchone()
        subs = self.c.execute("SELECT user,kind,value FROM subs").fetchall()
        with self.c:
            for l in lots:
                new = not self.c.execute("SELECT 1 FROM lots WHERE id=?", (l["id"],)).fetchone()
                self.c.execute("INSERT OR REPLACE INTO lots VALUES(:id,:title,:customer,:cost,:deadline)", l)
                if not new or first:
                    continue
                cats = categorize(l["title"])
                for user, kind, value in subs:
                    if (kind == "cat" and value in cats) or (kind == "word" and norm(value) in norm(l["title"])):
                        self.c.execute("INSERT OR IGNORE INTO outbox(user,lot) VALUES(?,?)", (user, l["id"]))

    def pending(self):
        return self.c.execute("""SELECT o.user,l.* FROM outbox o JOIN lots l ON l.id=o.lot
                                 WHERE o.sent=0 LIMIT 100""").fetchall()

    def mark(self, user, lot):
        with self.c:
            self.c.execute("UPDATE outbox SET sent=1 WHERE user=? AND lot=?", (user, lot))

    def search(self, query):
        q = norm(query)
        rows = self.c.execute("SELECT * FROM lots ORDER BY rowid DESC").fetchall()
        return [r for r in rows if q in norm(r[1])][:5]
