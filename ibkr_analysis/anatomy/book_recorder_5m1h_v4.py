"""book_recorder_5m1h v1 (8 Dec 2026, owner: "Yes" to saving a book for every 5-minute window). READ-ONLY: no order, no key, no wallet.
For every 5-minute window of BTC, ETH, SOL, XRP (and, at each full hour, the 1-hour markets of the same four coins) it reads both order books
about 4 s before the open and writes one line per coin and horizon to data/book5m1h/books_YYYYMMDD.jsonl; the settled result of each market is
added later to data/book5m1h/outcomes.jsonl (Gamma outcomePrices, once the market shows 0 / 1).
  VPS: cd ~/crypto_lab && venv/bin/python -u book_recorder_5m1h_v4.py --out data/book5m1h --until 2027-03-01T00:00:00"""
import argparse, asyncio, json, time
from datetime import datetime, timezone
from pathlib import Path
import httpx

VERSION = "book5m1h_v4"   # v4 (9 Dec, owner): also the 5-minute markets of DOGE, BNB, HYPE
# was "book5m1h_v3"   # v3 (8 Dec): one row per window (v2 wrote a window up to 13 times in its last seconds)
# was "book5m1h_v2"   # v2 (8 Dec): also the 15-minute markets of DOGE, BNB, HYPE (new coins with the same Chainlink TWAP rule)
COINS = ("BTC", "ETH", "SOL", "XRP")
EXTRA15 = ("DOGE", "BNB", "HYPE")
EXTRA5 = EXTRA15          # v4: their 5-minute markets too (readers filter by coin and horizon, so the 15 Dec reads are unchanged)
GAMMA, CLOB = "https://gamma-api.polymarket.com", "https://clob.polymarket.com"
LEAD_BOOK = 4.0          # read the books this many seconds before the open
LEAD_LOOKUP = 90.0       # find the markets this many seconds before the open


def append(p: Path, row: dict):
    with open(p, "a") as f: f.write(json.dumps(row, separators=(",", ":")) + "\n")


async def market(c, coin, horizon, t0):
    slug = f"{coin.lower()}-updown-{horizon}-{t0}"
    for _ in range(3):
        try:
            ev = (await c.get(f"{GAMMA}/events", params={"slug": slug}, timeout=6.0)).json()
            m = ev[0]["markets"][0] if ev else None
            if not m or m.get("slug") != slug: return None
            tok = json.loads(m["clobTokenIds"])
            return dict(slug=slug, market_id=str(m.get("id") or ""), tok_up=tok[0], tok_dn=tok[1], outcomes=json.loads(m.get("outcomes") or "[]"),
                        rules=" ".join((m.get("description") or "").split())[:160], source=m.get("resolutionSource"))
        except Exception:  # noqa: BLE001
            await asyncio.sleep(2)
    return None


async def book(c, tok, t0):
    try:
        b = (await asyncio.wait_for(c.get(f"{CLOB}/book", params={"token_id": tok}, timeout=2.5), 2.5)).json()
        asks = sorted((float(x["price"]), float(x["size"])) for x in b.get("asks") or [])[:8]
        bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids") or []), reverse=True)[:8]
        return dict(asks=[list(x) for x in asks], bids=[list(x) for x in bids], at=round(time.time() - t0, 2))
    except Exception as e:  # noqa: BLE001
        return dict(asks=[], bids=[], at=round(time.time() - t0, 2), err=repr(e)[:60])


async def settle(c, out: Path, done: set):
    """Results for markets whose window ended at least 5 minutes ago."""
    now = time.time()
    for f in sorted(out.glob("books_*.jsonl"))[-2:]:
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            k = (r["t0"], r["coin"], r["horizon"])
            if k in done or not r.get("market_id") or r["t0"] + r["len_s"] + 300 > now: continue
            try:
                m = (await c.get(f"{GAMMA}/markets/{r['market_id']}", timeout=6.0)).json(); op = json.loads(m.get("outcomePrices") or "[]")
                if len(op) == 2 and op[0] in ("0", "1") and r.get("outcomes") == ["Up", "Down"]:
                    append(out / "outcomes.jsonl", dict(t0=r["t0"], coin=r["coin"], horizon=r["horizon"], market_id=r["market_id"], up=int(op[0] == "1"), at=int(now)))
                    done.add(k)
            except Exception:  # noqa: BLE001
                pass


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--until", required=True); ap.add_argument("--once", action="store_true")
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    until = datetime.fromisoformat(a.until).replace(tzinfo=timezone.utc).timestamp()
    done = set()
    if (out / "outcomes.jsonl").exists():
        for line in open(out / "outcomes.jsonl"):
            try: o = json.loads(line); done.add((o["t0"], o["coin"], o["horizon"]))
            except ValueError: pass
    print(f"{VERSION} started {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z, read-only", flush=True)
    async with httpx.AsyncClient(headers={"User-Agent": "book-recorder"}) as c:
        last_t0 = 0
        while time.time() < until:
            t0 = max(int(time.time() // 300 + 1) * 300, last_t0 + 300)   # v3: never the same window twice (v1 / v2 repeated it in its last seconds)
            last_t0 = t0
            await asyncio.sleep(max(0.0, t0 - LEAD_LOOKUP - time.time()))
            jobs = [(x, "5m", 300) for x in COINS + EXTRA5] + ([(x, "1h", 3600) for x in COINS] if t0 % 3600 == 0 else []) + ([(x, "15m", 900) for x in EXTRA15] if t0 % 900 == 0 else [])
            mk = await asyncio.gather(*(market(c, x, h, t0) for x, h, _ in jobs))
            await asyncio.sleep(max(0.0, t0 - LEAD_BOOK - time.time()))
            toks = [(i, s, m["tok_up" if s == "up" else "tok_dn"]) for i, m in enumerate(mk) if m for s in ("up", "dn")]
            bks = await asyncio.gather(*(book(c, t, t0) for _, _, t in toks))
            rows = {i: dict(t0=t0, coin=jobs[i][0], horizon=jobs[i][1], len_s=jobs[i][2], version=VERSION, **(mk[i] or {}), books={}) for i in range(len(jobs))}
            for (i, s, _), b in zip(toks, bks): rows[i]["books"][s] = b
            for r in rows.values():
                r.pop("tok_up", None); r.pop("tok_dn", None)
                append(out / f"books_{datetime.fromtimestamp(t0, timezone.utc):%Y%m%d}.jsonl", r)
            print(f"{datetime.fromtimestamp(t0, timezone.utc):%m-%d %H:%M}Z {len(rows)} markets, {sum(bool(m) for m in mk)} found", flush=True)
            if a.once: break
            await settle(c, out, done)


if __name__ == "__main__":
    asyncio.run(main())
