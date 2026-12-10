"""Fable review of the real-ask check (7 Dec 2026). VPS: python crypto_oldrule_books_rich_v1.py OUT.json
Old pilot's recorded t0-5 s books (data/headstart_paper/decisions_*.jsonl, BTC / ETH, old-rule windows) with depth, plus the market's ACTUAL settlement."""
import asyncio, glob, json, sys
import httpx

GAMMA = "https://gamma-api.polymarket.com"
COINS = tuple(sys.argv[2:]) or ("BTC", "ETH")   # python crypto_oldrule_books_rich_v1.py OUT.json [COIN ...]


def walk(asks, usd):
    """Average price paid for `usd` dollars walking the asks; None if the book cannot fill it."""
    left, sh = usd, 0.0
    for p, s in asks:
        take = min(left, p * s); sh += take / p; left -= take
        if left <= 1e-9: return round(usd / sh, 5)
    return None


async def main():
    rows = {}
    for f in sorted(glob.glob("/home/weatherbot/crypto_lab/data/headstart_paper/decisions_*.jsonl")):
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            if r.get("coin") not in COINS or "upD" not in r or "dnD" not in r: continue
            d = dict(coin=r["coin"], t0=r["t0"], market_id=str(r.get("market_id", "")), t_book=r.get("t_book"), rules=r.get("rules"), fee_rate=r.get("fee_rate"), fee_type=r.get("fee_type"))
            for s, k in (("up", "upD"), ("dn", "dnD")):
                a = sorted(map(tuple, r[k].get("asks") or [])); b = sorted(map(tuple, r[k].get("bids") or []), reverse=True)
                d.update({f"ask_{s}": a[0][0] if a else None, f"asz_{s}": a[0][1] if a else None, f"bid_{s}": b[0][0] if b else None,
                          f"w10_{s}": walk(a, 10), f"w50_{s}": walk(a, 50), f"w100_{s}": walk(a, 100)})
            rows[(d["coin"], d["t0"])] = d
    sem = asyncio.Semaphore(6)
    async with httpx.AsyncClient() as c:
        async def one(d):
            async with sem:
                for _ in range(3):
                    try:
                        m = (await c.get(f"{GAMMA}/markets/{d['market_id']}", timeout=10.0)).json()
                        px = [float(x) for x in json.loads(m["outcomePrices"])]; oc = json.loads(m["outcomes"])
                        if sorted(px) == [0.0, 1.0] and oc == ["Up", "Down"]: d["up_actual"] = int(px[0] == 1.0)
                        return
                    except Exception:  # noqa: BLE001
                        await asyncio.sleep(1.0)
        await asyncio.gather(*(one(d) for d in rows.values()))
    out = list(rows.values()); json.dump(out, open(sys.argv[1], "w"))
    print(len(out), "windows;", sum("up_actual" in d for d in out), "with the actual settlement;", {str(k): sum(d.get("fee_rate") == k for d in out) for k in {d.get("fee_rate") for d in out}})


asyncio.run(main())
