"""chainlink_rec v1 (8 Dec 2026, owner: "Ok live chainlink"). READ-ONLY recorder of Chainlink prices through Polymarket's PolyBolt feed
(docs.polymarket.com/api-reference/live-data/overview.md, read 8 Dec): spot (`price.crypto`) and the 60-second TWAP (`price.crypto.twap`) for BTC, ETH,
SOL, XRP - the prices the Up/Down markets settle on. Writes the same CSV rows as the old recorder (data/rtds): unix_s,kind,pair,value with kind
px / twap60 and pair btc/usd ..., one gzip file a UTC day, so the 8 Dec analyses run on it unchanged.

Credentials: PolyBolt needs the account's CLOB API credentials AND a Chainlink Data Streams key. The OWNER puts them in a file this recorder
reads (it never prints them):  ~/crypto_lab/chainlink.env  (chmod 600) with lines
    POLY_API_KEY=...   POLY_API_SECRET=...   POLY_API_PASSPHRASE=...   CHAINLINK_API_KEY=...
No order is ever sent; the connection only subscribes to price channels.
    VPS: cd ~/crypto_lab && venv/bin/python -u chainlink_rec_v1.py --out data/chainlink --env chainlink.env --until 2027-03-01T00:00:00"""
import argparse, asyncio, gzip, json, os, time
from datetime import datetime, timezone
from pathlib import Path
import websockets

URL = "wss://ws-live-v2.polymarket.com/ws"
COINS = ("btc", "eth", "sol", "xrp")


def load_env(p: Path) -> dict:
    assert (p.stat().st_mode & 0o077) == 0, f"{p} must be readable by its owner only (chmod 600)"
    out = {}
    for line in p.read_text().splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1); out[k.strip()] = v.strip()
    need = ("POLY_API_KEY", "POLY_API_SECRET", "POLY_API_PASSPHRASE", "CHAINLINK_API_KEY")
    missing = [k for k in need if not out.get(k)]
    assert not missing, f"missing in {p}: {', '.join(missing)}"
    return out


def rows_of(msg: dict):
    """(unix_s, kind, pair, value) from a PolyBolt price frame (snapshot or update)."""
    ch = msg.get("channel") or ""; kind = "twap60" if ch.endswith(".twap") else "px" if ch == "price.crypto" else None
    if kind is None: return []
    pl = msg.get("payload") or {}
    items = pl.get("data") if isinstance(pl.get("data"), list) else [pl]
    out = []
    for it in items:
        sym = str(it.get("symbol") or pl.get("symbol") or "").lower()
        v = it.get("full_accuracy_value") or it.get("value"); ts = it.get("timestamp")
        if not sym.endswith("usd") or v is None or ts is None: continue
        ts = float(ts); ts = ts / 1000 if ts > 1e11 else ts
        out.append((int(ts), kind, f"{sym[:-3]}/usd", str(v)))
    return out


async def run(a):
    env = load_env(Path(a.env)); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    until = datetime.fromisoformat(a.until).replace(tzinfo=timezone.utc).timestamp(); seen = set(); fails = 0
    subs = [{"channel": "price.crypto", "filter": {"symbol": f"{c}usd", "provider": "chainlink"}} for c in COINS] + \
           [{"channel": "price.crypto.twap", "filter": {"symbol": f"{c}usd", "window_seconds": 60, "provider": "chainlink"}} for c in COINS]
    while time.time() < until:
        try:
            async with websockets.connect(URL, open_timeout=15, ping_interval=20, ping_timeout=20, max_size=2 ** 20) as ws:
                await ws.send(json.dumps({"op": "auth", "auth": {"apiKey": env["POLY_API_KEY"], "secret": env["POLY_API_SECRET"],
                                                                 "passphrase": env["POLY_API_PASSPHRASE"]}, "chainlink_api_key": env["CHAINLINK_API_KEY"]}))
                await ws.send(json.dumps({"op": "subscribe", "subscriptions": subs}))
                print(f"{datetime.now(timezone.utc):%m-%d %H:%M:%S}Z connected, {len(subs)} subscriptions sent", flush=True); n = 0
                async for raw in ws:
                    try: msg = json.loads(raw)
                    except ValueError: continue
                    if msg.get("error") or msg.get("op") == "error" or msg.get("type") == "error":
                        print(f"{datetime.now(timezone.utc):%m-%d %H:%M:%S}Z feed error: {str(msg)[:200]}", flush=True); continue
                    new = [r for r in rows_of(msg) if r[:3] not in seen]
                    if not new: continue
                    for r in new: seen.add(r[:3])
                    day = datetime.fromtimestamp(new[0][0], timezone.utc).strftime("%Y%m%d")
                    with gzip.open(out / f"chainlink_{day}.csv.gz", "at") as f:
                        for r in new: f.write(",".join(map(str, r)) + "\n")
                    n += len(new); fails = 0
                    if n % 20000 < len(new): print(f"{datetime.now(timezone.utc):%m-%d %H:%M:%S}Z {n} rows this connection", flush=True)
                    if len(seen) > 400000: seen = {r for r in seen if r[0] > time.time() - 600}
        except Exception as e:  # noqa: BLE001
            fails += 1; print(f"{datetime.now(timezone.utc):%m-%d %H:%M:%S}Z connection ended: {type(e).__name__} {str(e)[:120]} ({fails} in a row)", flush=True)
        await asyncio.sleep(min(60, 3 * fails))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--env", required=True); ap.add_argument("--until", required=True)
    asyncio.run(run(ap.parse_args()))
