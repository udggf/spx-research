"""newrule_paper v1 (7 Dec 2026, owner: "straight to pilot if you deem it good enough"): DRY-RUN book for the frozen new-rule model
(frozen_newrule_v1, PREREG_2026-12-07_crypto-newrule-model-dev_v1.md; forward rule PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md).
NO ORDER PATH: this file sends nothing to any exchange and imports no executor. It records, for every BTC / ETH 15-minute window:
the model's inputs and p at t0-5 s, the frozen rule's decision, and the REAL order books of both tokens read right after the decision.
Outcomes are added from the settled market. Report: newrule_paper_report.py.
  ../venv/bin/python -u newrule_paper.py --model-dir ~/crypto_lab/model_newrule --out ~/crypto_lab/data/newrule_paper --until 2027-03-01T00:00:00"""
import argparse, asyncio, json, math, time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import websockets
import xgboost as xgb

from newrule_feats import features, FEATS

VERSION = "newrule_paper_v1.1"   # v1.1 (7 Dec 2026): also records both books at t0-20 s (stage-2 price inputs, Carbon review #2)
COINS = ("BTC", "ETH")
BN = ("https://api.binance.com/api/v3/klines", "https://data-api.binance.vision/api/v3/klines")
GAMMA, CLOB = "https://gamma-api.polymarket.com", "https://clob.polymarket.com"
WS = "wss://stream.binance.com:9443/stream?streams=btcusdt@kline_1s/ethusdt@kline_1s"
NEW_WORDING = "60-second TWAP at the beginning"
LAST_BAR, H_WAIT = 6, 4.65             # newest 1 s bar opens at t0-6; wait for it until 4.65 s before the open (as the head-start pilot)
STAKE, SLIP, PMAX = 50.0, 0.01, 0.97   # paper stake per trade; walk the asks to best + 1c
fee = lambda p: 0.07 * p * (1 - p)    # noqa: E731


class Bars:
    """Closed 1-second Binance bars from the public websocket: {coin: {open second: (log mid, log high, log low)}}."""
    def __init__(self):
        self.b = {c: {} for c in COINS}; self.t_msg = 0.0

    async def run(self):
        while True:
            try:
                async with websockets.connect(WS, open_timeout=10, ping_interval=20, ping_timeout=20) as ws:
                    async for m in ws:
                        try:
                            k = json.loads(m)["data"]["k"]
                            if not k["x"]: continue
                            h, l = float(k["h"]), float(k["l"]); d = self.b[k["s"][:-4]]
                            d[int(k["t"]) // 1000] = (math.log((h + l) / 2), math.log(h), math.log(l)); self.t_msg = time.time()
                        except (KeyError, ValueError, TypeError):
                            continue
                        if len(d) > 900:
                            for old in sorted(d)[:-400]: del d[old]
            except Exception as exc:  # noqa: BLE001
                print(f"price stream: {exc!r}; reconnecting", flush=True)
            await asyncio.sleep(1.0)


async def m1_candles(c, coin, t0):
    """The 1000 one-minute candles up to the one opening at t0-120 (closed at t0-60), or None."""
    p = {"symbol": f"{coin}USDT", "interval": "1m", "endTime": (t0 - 120) * 1000, "limit": 1000}
    for _ in range(3):
        for url in BN:
            try:
                js = (await c.get(url, params=p, timeout=5.0)).json()
                if js and int(js[-1][0]) // 1000 == t0 - 120:
                    return pd.DataFrame(dict(ts=[int(r[0]) // 1000 for r in js], close=[float(r[4]) for r in js],
                                             volume=[float(r[5]) for r in js], taker_base=[float(r[9]) for r in js]))
            except Exception:  # noqa: BLE001
                continue
        await asyncio.sleep(2)
    return None


async def find_market(c, coin, t0):
    try:
        ev = (await c.get(f"{GAMMA}/events", params={"slug": f"{coin.lower()}-updown-15m-{t0}"}, timeout=6.0)).json()
        m = ev[0]["markets"][0] if ev else None
        if not m: return None
        tok = json.loads(m["clobTokenIds"]); d = " ".join((m.get("description") or "").split())
        return dict(tok_up=tok[0], tok_dn=tok[1], new_wording=NEW_WORDING in d, outcomes=json.loads(m.get("outcomes") or "[]"), slug=m.get("slug"))
    except Exception:  # noqa: BLE001
        return None


async def read_book(c, token, t0):
    try:
        r = await asyncio.wait_for(c.get(f"{CLOB}/book", params={"token_id": token}, timeout=2.0), 2.0)
        b = r.json()
        asks = sorted((float(x["price"]), float(x["size"])) for x in b.get("asks") or [])
        bids = sorted(((float(x["price"]), float(x["size"])) for x in b.get("bids") or []), reverse=True)
        return dict(asks=[list(x) for x in asks[:8]], bids=[list(x) for x in bids[:8]], at=round(time.time() - t0, 2))
    except Exception as exc:  # noqa: BLE001
        return dict(asks=[], bids=[], at=round(time.time() - t0, 2), err=repr(exc)[:60])


def walk(asks, stake=STAKE):
    """(shares, dollars, fee) buying up to `stake` at no worse than best ask + 1c and below PMAX."""
    if not asks: return 0.0, 0.0, 0.0
    best = asks[0][0]; sh = usd = fe = 0.0
    for p, s in asks:
        if p > best + SLIP + 1e-9 or p >= PMAX: break
        take = min(s, (stake - usd) / p)
        if take <= 0: break
        sh += take; usd += take * p; fe += take * fee(p)
        if usd >= stake - 1e-9: break
    return sh, usd, fe


class Model:
    def __init__(self, d: Path):
        self.F = json.load(open(d / "frozen_newrule_v1.json")); self.T = json.load(open(d / "price_table_newrule_v1.json"))
        self.b = xgb.Booster(); self.b.load_model(str(d / "frozen_newrule_v1.xgb")); assert self.F["feats"] == FEATS
        self.edges = np.array(self.T["edges"]); self.labels = self.T["labels"]

    def decide(self, f: dict) -> dict:
        p = float(self.b.predict(xgb.DMatrix(pd.DataFrame([{k: f[k] for k in FEATS}])))[0])
        side = 1 if p >= 0.5 else -1; ps = max(p, 1 - p); al = f["H60"] * side
        lab = self.labels[int(np.clip(np.searchsorted(self.edges, al, side="right") - 1, 0, len(self.labels) - 1))]
        tab = self.T["table"][lab]["price"]; a, b, c = (self.F["price_fit_decision_time"][k] for k in "abc")
        fitp = a + b * tab + c * (ps - 0.5); hurdle = fitp + fee(fitp)
        return dict(p=p, side="Up" if side > 0 else "Down", p_side=ps, bin=lab, table_price=tab, fitted_price=fitp,
                    take_m05=ps >= hurdle + 0.05, take_m03=ps >= hurdle + 0.03)


def append(path: Path, row: dict):
    with open(path, "a") as fh: fh.write(json.dumps(row, default=float) + "\n")


async def settle(c, out: Path, done: set):
    """Add settled outcomes for decided windows that ended >= 3 minutes ago."""
    now = time.time()
    for f in sorted(out.glob("decisions_*.jsonl"))[-3:]:
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            k = (r["coin"], r["t0"])
            if k in done or r["t0"] + 1080 > now or not r.get("market"): continue
            try:
                js = (await c.get(f"{GAMMA}/markets", params={"slug": f"{r['coin'].lower()}-updown-15m-{r['t0']}", "closed": "true"}, timeout=6.0)).json()
                if not js: continue
                px = [float(x) for x in json.loads(js[0]["outcomePrices"])]
                if sorted(px) != [0.0, 1.0]: continue
            except Exception:  # noqa: BLE001
                continue
            append(out / "outcomes.jsonl", dict(coin=r["coin"], t0=r["t0"], up=int(px[0] == 1.0), at=int(now))); done.add(k)


async def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model-dir", required=True); ap.add_argument("--out", required=True); ap.add_argument("--until", required=True)
    a = ap.parse_args(); out = Path(a.out).expanduser(); out.mkdir(parents=True, exist_ok=True)
    until = datetime.fromisoformat(a.until).replace(tzinfo=timezone.utc).timestamp(); M = Model(Path(a.model_dir).expanduser())
    done = set()
    if (out / "outcomes.jsonl").exists():
        for line in open(out / "outcomes.jsonl"):
            try: r = json.loads(line); done.add((r["coin"], r["t0"]))
            except ValueError: pass
    print(f"{VERSION} DRY RUN (no order path) started {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z, model sha {M.F['model_sha256'][:12]}", flush=True)
    bars = Bars(); asyncio.create_task(bars.run())
    async def at(ts):
        while time.time() < ts: await asyncio.sleep(min(0.02 if ts - time.time() < 2 else 0.5, max(ts - time.time(), 0)))
    async with httpx.AsyncClient() as c:
        while time.time() < until:
            t0 = (int(time.time()) // 900 + 1) * 900
            if t0 - time.time() < 100: t0 += 900
            await at(t0 - 95); mk = dict(zip(COINS, await asyncio.gather(*(find_market(c, x, t0) for x in COINS))))
            await at(t0 - 55); m1 = dict(zip(COINS, await asyncio.gather(*(m1_candles(c, x, t0) for x in COINS))))
            toks20 = [(x, s, mk[x][k]) for x in COINS if mk[x] for s, k in (("Up", "tok_up"), ("Down", "tok_dn"))]
            await at(t0 - 20); books20 = await asyncio.gather(*(read_book(c, t, t0) for _, _, t in toks20))
            for x in COINS:
                if not mk[x]: mk[x] = await find_market(c, x, t0)
            want = t0 - LAST_BAR
            while any(want not in bars.b[x] for x in COINS) and time.time() < t0 - H_WAIT: await asyncio.sleep(0.02)
            t_feat = round(time.time() - t0, 2); rows = {}
            if all(m1[x] is not None for x in COINS):
                sec = {x: {s: v for s, v in bars.b[x].items() if s <= want} for x in COINS}
                F = features(sec, m1, t0)
                for x in COINS:
                    f = F[x]
                    rows[x] = dict(coin=x, t0=t0, version=VERSION, t_feat=t_feat, bar_last=max(sec[x]) - t0 if sec[x] else None,
                                   feats={k: (None if not np.isfinite(f[k]) else f[k]) for k in FEATS},
                                   **(M.decide(f) if np.isfinite(f["H60"]) else dict(skip="no head start (1 s bars missing)")))
            else:
                rows = {x: dict(coin=x, t0=t0, version=VERSION, t_feat=t_feat, skip="1-minute candles missing") for x in COINS}
            toks = [(x, s, mk[x][k]) for x in COINS if mk[x] for s, k in (("Up", "tok_up"), ("Down", "tok_dn"))]
            books = await asyncio.gather(*(read_book(c, t, t0) for _, _, t in toks))
            for (x, s, _), bk in zip(toks, books): rows[x].setdefault("books", {})[s] = bk
            for (x, s, _), bk in zip(toks20, books20): rows[x].setdefault("books_t20", {})[s] = bk
            for x in COINS:
                r = rows[x]; r["market"] = mk[x]
                if mk[x] and not mk[x]["new_wording"]: r["skip"] = "rule wording is not the new rule"
                if "side" in r and "books" in r:
                    asks = r["books"][r["side"]]["asks"]; sh, usd, fe = walk(asks)
                    r.update(best_ask=asks[0][0] if asks else None, fill_shares=sh, fill_usd=usd, fill_fee=fe,
                             take_ask_m05=bool(asks) and r["p_side"] >= asks[0][0] + fee(asks[0][0]) + 0.05)
                append(out / f"decisions_{datetime.fromtimestamp(t0, timezone.utc):%Y%m%d}.jsonl", r)
            msg = " | ".join(f"{x} {r.get('side', '-')} p {r.get('p_side', 0):.3f} fit {r.get('fitted_price', 0):.3f} ask {r.get('best_ask')} "
                             f"{'TAKE' if r.get('take_m05') else 'pass'}{' ' + r['skip'] if 'skip' in r else ''}" for x, r in rows.items())
            print(f"{datetime.fromtimestamp(t0, timezone.utc):%m-%d %H:%M}Z feat {t_feat}s  {msg}", flush=True)
            await settle(c, out, done)


if __name__ == "__main__":
    asyncio.run(main())
