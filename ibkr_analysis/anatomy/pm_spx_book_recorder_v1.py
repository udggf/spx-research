"""Forward recorder of the Polymarket 'S&P 500 Up or Down' daily market's order book (owner 9 Dec 2026: "1" = forward only).
PREREG_2026-12-09_polymarket-spx-favourite-forward_v1.md. Public endpoints, no key, no orders. Run from cron each minute on US weekdays;
it reads the book twice (0 s and 30 s) and only between 09:25 and 16:05 New York time. Appends to data/spx_updown/books_<YYYYMMDD>.jsonl."""
import json
import os
import time
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
OUT = os.path.expanduser("~/crypto_lab/data/spx_updown")
H = {"User-Agent": "Mozilla/5.0"}


def get(url, params=None):
    if params: url += "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=15) as r: return json.load(r)


def side(book):
    return {"bids": [[float(x["price"]), float(x["size"])] for x in sorted(book.get("bids", []), key=lambda x: -float(x["price"]))[:5]],
            "asks": [[float(x["price"]), float(x["size"])] for x in sorted(book.get("asks", []), key=lambda x: float(x["price"]))[:5]]}


def once(tokens, slug, day):
    try:
        up, dn = get("https://clob.polymarket.com/book", {"token_id": tokens[0]}), get("https://clob.polymarket.com/book", {"token_id": tokens[1]})
        rec = {"ts": round(time.time(), 1), "slug": slug, "up": side(up), "dn": side(dn)}
    except Exception as e:  # noqa: BLE001
        rec = {"ts": round(time.time(), 1), "slug": slug, "error": type(e).__name__}
    with open(f"{OUT}/books_{day}.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")


def main():
    now = datetime.now(NY)
    mins = now.hour * 60 + now.minute
    if now.weekday() >= 5 or not (565 <= mins <= 965): return
    os.makedirs(OUT, exist_ok=True)
    slug = f"spx-up-or-down-on-{now:%B}-{now.day}-{now.year}".lower()
    day = now.strftime("%Y%m%d"); cache = f"{OUT}/market_{day}.json"
    if os.path.exists(cache):
        m = json.load(open(cache))
    else:
        ev = get("https://gamma-api.polymarket.com/events", {"slug": slug})
        if not ev: return                                                  # holiday or not listed
        mk = ev[0]["markets"][0]
        m = {"slug": slug, "condition": mk["conditionId"], "tokens": json.loads(mk["clobTokenIds"]), "outcomes": json.loads(mk["outcomes"])}
        assert m["outcomes"] == ["Up", "Down"], m["outcomes"]
        json.dump(m, open(cache, "w"))
    t0 = time.time()
    once(m["tokens"], slug, day)
    time.sleep(max(0.0, 30 - (time.time() - t0)))
    once(m["tokens"], slug, day)


if __name__ == "__main__":
    main()
