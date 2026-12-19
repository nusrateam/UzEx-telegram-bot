"""etender manbasi. request.json va map.json brauzerdan olinadi (README)."""
import asyncio, json, sys
from urllib.robotparser import RobotFileParser
import httpx

URL = "https://apietender.uzex.uz/api/common/TradeList"
AGENT = "UzexTenderAssistant/0.1"

def find_rows(data):
    if isinstance(data, list):
        return data
    for v in data.values() if isinstance(data, dict) else []:
        rows = find_rows(v)
        if rows:
            return rows
    return []

async def raw_rows():
    body = json.load(open("request.json", encoding="utf-8"))
    async with httpx.AsyncClient(timeout=30, headers={"User-Agent": AGENT}) as h:
        r = await h.get("https://apietender.uzex.uz/robots.txt")
        if r.status_code in (401, 403) or r.status_code >= 500:
            raise RuntimeError(f"robots.txt: {r.status_code}")
        rp = RobotFileParser()
        rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        if not rp.can_fetch(AGENT, URL):
            raise RuntimeError("robots.txt ruxsat bermaydi")
        for attempt in range(3):
            try:
                r = await h.post(URL, json=body)
                r.raise_for_status()
                return find_rows(r.json())
            except httpx.HTTPError:
                if attempt == 2:
                    raise
                await asyncio.sleep(5 * 2 ** attempt)

async def fetch():
    m = json.load(open("map.json", encoding="utf-8"))
    rows = await raw_rows()
    if not rows:
        raise RuntimeError("Javobda lotlar topilmadi")
    return [{k: str(row[m[k]]) if row.get(m[k]) is not None else None
             for k in ("id", "title", "customer", "cost", "deadline")} for row in rows]

if __name__ == "__main__":  # python source.py: bitta xom yozuvni ko'rsatadi
    rows = asyncio.run(raw_rows())
    json.dump(rows[:1], sys.stdout, ensure_ascii=False, indent=2)
