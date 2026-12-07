"""How often does a provisional result from Binance 1-second prices (60 s average before the end against 60 s average before the start)
agree with the exchange's official new-rule result? Read-only, public data. Windows from 5 Dec 2026 00:00Z to 30 minutes ago, four coins."""
import asyncio, json, math, sys, time
import httpx
G = "https://gamma-api.polymarket.com"; BN = ("https://api.binance.com/api/v3/klines", "https://data-api.binance.vision/api/v3/klines")
COINS = ("BTC", "ETH", "SOL", "XRP"); NEW = "60-second TWAP at the beginning"


async def avg60(c, coin, end_s):
    for _ in range(3):
        for url in BN:
            try:
                js = (await c.get(url, params={"symbol": f"{coin}USDT", "interval": "1s", "startTime": (end_s - 60) * 1000, "endTime": end_s * 1000 - 1, "limit": 60}, timeout=6.0)).json()
                if isinstance(js, list) and len(js) >= 55: return sum(float(k[4]) for k in js) / len(js)
            except Exception: pass
        await asyncio.sleep(0.5)
    return None


async def one(c, sem, coin, t0, out):
    async with sem:
        try:
            ev = (await c.get(f"{G}/events", params={"slug": f"{coin.lower()}-updown-15m-{t0}"}, timeout=8.0)).json()
            m = ev[0]["markets"][0]; op = json.loads(m.get("outcomePrices") or "[]")
            if not (m.get("closed") and len(op) == 2 and op[0] in ("0", "1")) or NEW not in (m.get("description") or ""): return
            a, b = await avg60(c, coin, t0), await avg60(c, coin, t0 + 900)
            if a is None or b is None: out.append(dict(coin=coin, t0=t0, up=int(op[0] == "1"), d=None)); return
            out.append(dict(coin=coin, t0=t0, up=int(op[0] == "1"), d=math.log(b / a)))
        except Exception: pass


async def main():
    lo = 1796428800 if len(sys.argv) < 2 else int(sys.argv[1])       # 5 Dec 2026 00:00Z
    hi = (int(time.time()) - 1800) // 900 * 900 - 900
    out = []; sem = asyncio.Semaphore(5)
    async with httpx.AsyncClient() as c:
        await asyncio.gather(*(one(c, sem, x, t0, out) for t0 in range(lo, hi + 1, 900) for x in COINS))
    json.dump(out, open("/tmp/prov_validate.json", "w"))
    ok = [r for r in out if r["d"] is not None]; print("markets with an official new-rule result:", len(out), "| with prices:", len(ok))
    agree = [r for r in ok if (r["d"] >= 0) == (r["up"] == 1)]; print(f"agree {len(agree)} of {len(ok)} = {len(agree) / max(len(ok), 1):.1%}")
    for lo_bp, hi_bp in ((0, 0.5), (0.5, 1), (1, 2), (2, 3), (3, 5), (5, 1e9)):
        g = [r for r in ok if lo_bp <= abs(r["d"]) * 1e4 < hi_bp]; a = sum((r["d"] >= 0) == (r["up"] == 1) for r in g)
        print(f"  gap {lo_bp}-{hi_bp if hi_bp < 1e8 else 'up'} bp: {len(g)} markets, agree {a} = {a / max(len(g), 1):.1%}")
    for x in COINS:
        g = [r for r in ok if r["coin"] == x]; a = sum((r["d"] >= 0) == (r["up"] == 1) for r in g); print(f"  {x}: {a} of {len(g)} = {a / max(len(g), 1):.1%}")
asyncio.run(main())
