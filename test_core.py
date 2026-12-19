from core import DB, categorize

def lot(i, title):
    return dict(id=i, title=title, customer=None, cost=None, deadline=None)

def test_category():
    assert "Qurilish va ta'mirlash" in categorize("Цемент ва арматура")
    assert categorize("Noma'lum narsa") == ["Boshqa"]

def test_notify_once():
    db = DB(":memory:")
    db.toggle(1, "word", "sement")
    db.add_lots([lot("1", "Sement eski")])
    assert not db.pending()
    db.add_lots([lot("2", "Семент М400")])
    db.add_lots([lot("2", "Семент М400")])
    assert len(db.pending()) == 1
    db.mark(1, "2")
    assert not db.pending()
