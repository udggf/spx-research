"""After-decision book recorder (owner 7 Dec: "Did you check that the orders will actually get traded"; PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md,
fill addition). RECORDS ONLY: no model, no order path. For every BTC / ETH / SOL / XRP 15-minute window about to open: both tokens' books (top 5 levels)
at 3.5, 2.5 and 1.5 s before the open, that is about 1, 2 and 3 s after the dry run's decision read (join on coin, t0 with data/newrule_paper).
  python -u newrule_after_rec.py --out ~/crypto_lab/data/newrule_after --until 2027-03-01T00:00:00"""
import argparse, asyncio, json, time
from datetime import datetime, timezone
from pathlib import Path

import httpx

VERSION = "newrule_after_rec_v1"
COINS = ("BTC", "ETH", "SOL", "XRP"); SNAPS = (-3.5, -2.5, -1.5)
GAMMA, CLOB = "https://gamma-api.polymarket.com", "https://clob.polymarket.com"
NEW_WORDING = "60-second TWAP at the beginning"


async def find_market(c, coin, t0):
    try:
        ev = (await c.get(f"{GAMMA}/events", params={"slug": f"{coin.lower()}-updown-15m-{t0}"}, timeout=6.0)).json()
        m = ev[0]["markets"][0] if ev else None
        if not m: return None
        tok = json.loads(m["clobTokenIds"]); d = " ".join((m.get("description") or "").split())
        return dict(tok_up=tok[0], tok_dn=tok[1], new_wording=NEW_WORDING in d, outcomes=json.loads(m.get("outcomes") or "[]"), market_id=str(m.get("id") or ""))
    except Exception:  # noqa: BLE001
        return None


async def read_book(c, token, t0):
    try:
        b = (await asyncio.wait_for(c.get(f"{CLOB}/book", params={"token_id": token}, timeout=2.0), 2.0)).json()
        asks = sorted((float(x["price"]), float(x["size"])) for x in b.get("asks") or [])[:5]
        bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids") or []), reverse=True)[:5]
        return dict(asks=asks, bids=bids, at=round(time.time() - t0, 2))
    except Exception as exc:  # noqa: BLE001
        return dict(asks=[], bids=[], at=round(time.time() - t0, 2), err=repr(exc)[:80])


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--until", required=True)
    a = ap.parse_args(); out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    until = datetime.fromisoformat(a.until).replace(tzinfo=timezone.utc).timestamp()
    print(f"{VERSION} started {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z (records books only)", flush=True)
    async def at(ts):
        while time.time() < ts: await asyncio.sleep(min(0.02 if ts - time.time() < 2 else 0.5, max(ts - time.time(), 0)))
    async with httpx.AsyncClient() as c:
        while time.time() < until:
            try:
                t0 = (int(time.time()) // 900 + 1) * 900      # the window about to open
                if t0 - time.time() < 65: t0 += 900             # too late for this one: take the next
                await at(t0 - 60); mk = dict(zip(COINS, await asyncio.gather(*(find_market(c, x, t0) for x in COINS))))
                toks = [(x, s, mk[x][k]) for x in COINS if mk[x] for s, k in (("Up", "tok_up"), ("Down", "tok_dn"))]
                rows = {x: dict(coin=x, t0=t0, version=VERSION, market=mk[x], snaps={}) for x in COINS}
                for sn in SNAPS:
                    await at(t0 + sn); books = await asyncio.gather(*(read_book(c, t, t0) for _, _, t in toks))
                    for (x, s, _), bk in zip(toks, books): rows[x]["snaps"].setdefault(str(sn), {})[s] = bk
                with open(out / f"books_{datetime.fromtimestamp(t0, timezone.utc):%Y%m%d}.jsonl", "a") as fh:
                    for x in COINS: fh.write(json.dumps(rows[x]) + "\n")
                b = {x: (rows[x]["snaps"].get("-2.5", {}).get("Up", {}).get("asks") or [[None]])[0][0] for x in COINS}
                print(f"{datetime.fromtimestamp(t0, timezone.utc):%m-%d %H:%M}Z recorded; Up ask 2.5 s before the open: {b}", flush=True)
            except Exception as exc:  # noqa: BLE001 - one bad window must not stop the recorder
                print(f"window error, skipped: {exc!r}", flush=True); await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())
