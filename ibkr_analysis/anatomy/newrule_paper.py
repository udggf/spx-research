"""newrule_paper v1 (7 Dec 2026, owner: "straight to pilot if you deem it good enough"): DRY-RUN book for the frozen new-rule model
(frozen_newrule_v1, PREREG_2026-12-07_crypto-newrule-model-dev_v1.md; forward rule PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md).
v1.2 (owner 7 Dec 2026: "can we put on pilot starting now"): the frozen rule's buys go to live_exec (pkg_nr1 copy), DRY RUN by default (the book is
re-read at send time and the fill it would get is recorded in data/newrule_live_dryrun/intents.csv). REAL orders only when the OWNER sets
CRYPTO_LIVE_ENABLED=true AND names "newrule" in CRYPTO_LIVE_STRATEGIES AND the explicit stake / stop settings and the vault preflight pass; then ledger
data/newrule_live/ with its own daily and total loss stops, code ceiling $25 an order, HALT file. Nothing here turns money on by itself.
v1.15 (9 Dec 2026): M3 v2 (newrule_m3v2.py, model_newrule/m3_v2_v1.json) is RECORDED ONLY (p5 / side5), worked out after the orders; it never votes.
It records, for every BTC / ETH 15-minute window:
the model's inputs and p at t0-5 s, the frozen rule's decision, and the REAL order books of both tokens read right after the decision.
Outcomes are added from the settled market. Report: newrule_paper_report.py.
  ../venv/bin/python -u newrule_paper.py --model-dir ~/crypto_lab/model_newrule --out ~/crypto_lab/data/newrule_paper --until 2027-03-01T00:00:00"""
import argparse, asyncio, hashlib, json, math, os, time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import numpy as np
import pandas as pd
import websockets
import xgboost as xgb

from newrule_feats import features, FEATS
from newrule_m2 import M2
from newrule_m3 import M3 as M3Model, features as m3_features   # v1.14: chart-structure model (PREREG_2026-12-08_crypto-m3-chart-structure_v1.md)
import newrule_m3v2   # v1.15: M3 v2 (PREREG_2026-12-08_crypto-m3-v2_v1.md), RECORDED ONLY: computed after the orders, never part of the order decision
import live_exec   # pkg_nr1 copy of the pilot order path: dry run unless the owner switches "newrule" on
M3_MODE = os.getenv("CRYPTO_NEWRULE_M3", "log").strip().lower()      # owner's switch: "vote" = M3 is a third vote; anything else = recorded only

VERSION = "newrule_paper_v1.15"   # v1.15 (9 Dec, owner 8 Dec: "Yes. Go ahead"; independent review 8 Dec: recorded-only yes, vote no): M3 v2 (m3_v2_v1.json: v1's structure + volume, wicks, stall, 60-minute frame, the other coin) is computed AFTER the window's orders, off the event loop, and recorded as p5 / side5 beside M3 v1's p4; it never enters the order decision, CRYPTO_NEWRULE_M3=vote included (that vote stays M3 v1's p4); minute candles keep volume, back-fill 260 minutes, hold 400; any v2 failure leaves the order path and the rest of the row as v1.14 and records m3v2_skip
# was "newrule_paper_v1.14"   # v1.14 (8 Dec, owner: "recommend building it now as a third vote"): M3 (chart structure) is computed every window from minute candles of the live 1-second mids (back-filled from the public 1-second klines at start and every 20 min) and recorded; it is a third vote only when the owner sets CRYPTO_NEWRULE_M3=vote
# was "newrule_paper_v1.13"   # v1.13 (8 Dec, owner: "I agree switch to alarm"): live_exec blocks orders by the edge-loss alarm (CUSUM 2.0, latches HALT) instead of the daily stop; the order rule is unchanged
# was "newrule_paper_v1.12"   # v1.12 (8 Dec, owner: "sounds good" to a stricter rules check): a market is traded only if its whole rules text, resolution source and outcomes equal the copy saved on 8 Dec in data/health/rules_ref.json (missing file = no trade); the order rule is unchanged
# was "newrule_paper_v1.11"   # v1.11 (7 Dec, owner: "yes do the faster one"): the official result is also read from the order-book service, which named the winner 29-65 s after the close against 61-321 s for the listing service (one window measured); results are due 20 s after the close, not 120 s
# was "newrule_paper_v1.10"   # v1.10 (7 Dec, owner: "the ledger should update the second it resolves"): results are booked every 5 s between windows (settle_soon), not once per 15-minute pass; the order rule is unchanged
# was "newrule_paper_v1.9"   # v1.9 (7 Dec, owner: "go all approved"): the order limit is the cap itself, not best ask + 1c
# was "newrule_paper_v1.8"   # v1.8 (7 Dec, owner: "the only key is that it makes more profit"): order if EITHER model clears (S1-base or M2), PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md
# was "newrule_paper_v1.7"   # v1.7 (7 Dec): the order rule uses the M2 scorecard blend snapshot (PREREG_2026-12-07_crypto-realask-variants-solxrp_v1.md, PASS); S1-base stays logged
# was "newrule_paper_v1.6"   # v1.6 (7 Dec): review fixes - no order later than 2.5 s before the open, lookups retried together,
# slug checked, ETH no longer needed for SOL / XRP, price ceiling 0.60 (a $3 stake buys the 5-share minimum), preflight covers four orders
# was "newrule_paper_v1.5"   # v1.5 (7 Dec): SOL and XRP added (PREREG_2026-12-07_crypto-realask-sol-xrp_v1.md, REPLICATES)
# was "newrule_paper_v1.4"   # v1.4 (owner 7 Dec "do those now"): orders by the REAL-ASK rule (S1-base forward snapshot, 3c over ask + fee)
# was "newrule_paper_v1.3"   # v1.2: order path (dry run by default; owner's switch for real); v1.3: review fixes (window guard, cap rounded down, outcome order check)
# v1.1   # v1.1 (7 Dec 2026): also records both books at t0-20 s (stage-2 price inputs, Carbon review #2)
COINS = ("BTC", "ETH", "SOL", "XRP")
BN = ("https://api.binance.com/api/v3/klines", "https://data-api.binance.vision/api/v3/klines")
GAMMA, CLOB = "https://gamma-api.polymarket.com", "https://clob.polymarket.com"
WS = "wss://stream.binance.com:9443/stream?streams=btcusdt@kline_1s/ethusdt@kline_1s/solusdt@kline_1s/xrpusdt@kline_1s"
NEW_WORDING = "60-second TWAP at the beginning"
RULES_REF = Path(__file__).resolve().parent.parent / "data" / "health" / "rules_ref.json"   # v1.12: the rules text each coin's market must match word for word


def rules_text(m):
    """The market's rules text, resolution source and outcomes, as check_pilot_hourly.py saves and compares them."""
    return " ".join((m.get("description") or "").split()) + " | " + str(m.get("resolutionSource")) + " | " + str(m.get("outcomes"))


def rules_match(coin, m):
    try: return json.load(open(RULES_REF)).get(coin) == rules_text(m)
    except Exception: return False   # noqa: BLE001  (no saved copy, or unreadable: do not trade)
LAST_BAR, H_WAIT = 6, 4.65             # newest 1 s bar opens at t0-6; wait for it until 4.65 s before the open (as the head-start pilot)
STAKE, SLIP, PMAX = 50.0, 0.01, 0.97   # paper stake per trade; walk the asks to best + 1c
fee = lambda p: 0.07 * p * (1 - p)    # noqa: E731
LIVE_STRATEGY = "newrule"
EDGE_KEEP, CAP_MAX, LATEST = 0.03, 0.60, 2.5        # pilot orders: cap = min(floor(order model p_side - largest fee 1.75c - 0.03), 0.60); limit = the cap from v1.9 (was min(best ask + 1c, cap)); no order later than 2.5 s before the open; no order if the best ask is above that
# (PREREG_2026-12-07_crypto-newrule-realask-rule_v1.md, addition of 7 Dec: the order rule is the real-ask rule, not the fitted-price rule)


class Bars:
    """Closed 1-second Binance bars from the public websocket: {coin: {open second: (log mid, log high, log low)}}."""
    def __init__(self):
        self.b = {c: {} for c in COINS}; self.t_msg = 0.0
        self.agg = {c: {} for c in COINS}   # v1.14: {minute id = (second + 5) // 60: [open, high, low, close, seconds seen, volume (v1.15)]} of 1-second MIDS, for M3

    def add_mid(self, coin: str, sec: int, mid: float, vol: float):
        a = self.agg[coin]; i = (sec + 5) // 60; v = a.get(i)
        if v is None: a[i] = [mid, mid, mid, mid, 1, vol]            # 5th = seconds seen; M3 uses a minute only when all 60 are in (or it was back-filled)
        else: v[1] = max(v[1], mid); v[2] = min(v[2], mid); v[3] = mid; v[4] += 1; v[5] += vol
        if len(a) > 460:                                              # v1.15: hold 400 minutes (M3 v2 needs 240); was > 300 -> 240
            for old in sorted(a)[:-400]: del a[old]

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
                            self.add_mid(k["s"][:-4], int(k["t"]) // 1000, (h + l) / 2, float(k["v"]))
                        except (KeyError, ValueError, TypeError):
                            continue
                        if len(d) > 900:
                            for old in sorted(d)[:-400]: del d[old]
            except Exception as exc:  # noqa: BLE001
                print(f"price stream: {exc!r}; reconnecting", flush=True)
            await asyncio.sleep(1.0)


async def backfill_agg(c, bars: "Bars", minutes: int = 260):   # v1.15: 260 minutes (M3 v2 needs 240), was 150
    """v1.14: fill bars.agg with minutes the stream has not (fully) seen, from the public 1-second klines (mid = (high + low) / 2, as in development).
    Only minutes whose 60 seconds are ALL inside the fetched klines are written (minute i = seconds i*60 - 5 .. i*60 + 54); they replace whatever
    the stream built (a minute the stream joined half-way has a wrong open). The minute still forming is left to the stream. Fixed 8 Dec after
    the first dry run: the earlier version left the minute before the stream's start empty, which blanked rv60 (and so M3) for an hour."""
    now = int(time.time()); start = now - minutes * 60
    for coin in COINS:
        t = start; got = {}; last = 0
        while t < now:
            js = None
            for url in BN:
                try:
                    js = (await c.get(url, params={"symbol": f"{coin}USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000}, timeout=8.0)).json()
                    if isinstance(js, list): break
                except Exception:  # noqa: BLE001
                    js = None
            if not js: break
            for k in js:
                s = int(k[0]) // 1000; mid = (float(k[2]) + float(k[3])) / 2; i = (s + 5) // 60; last = s; vol = float(k[5])
                v = got.get(i)
                if v is None: got[i] = [mid, mid, mid, mid, vol]
                else: v[1] = max(v[1], mid); v[2] = min(v[2], mid); v[3] = mid; v[4] += vol
            t = last + 1
            if len(js) < 1000: break
        for i, v in got.items():
            if i * 60 - 5 >= start and i * 60 + 54 <= last - 1: bars.agg[coin][i] = v[:4] + [60, v[4]]    # whole minute fetched, and its last second is closed
    return sum(len(v) for v in bars.agg.values())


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
        if not m or m.get("slug") != f"{coin.lower()}-updown-15m-{t0}": return None      # only the market that was asked for
        tok = json.loads(m["clobTokenIds"]); d = " ".join((m.get("description") or "").split())
        return dict(tok_up=tok[0], tok_dn=tok[1], new_wording=NEW_WORDING in d and rules_match(coin, m), outcomes=json.loads(m.get("outcomes") or "[]"), slug=m.get("slug"),
                    market_id=str(m.get("id") or ""))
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
        self.F2 = json.load(open(d / "frozen_newrule_s1base_fwd_v1.json")); assert self.F2["feats"] == FEATS    # S1-base forward snapshot (order rule to v1.6; logged from v1.7)
        self.b2 = xgb.Booster(); self.b2.load_model(str(d / "frozen_newrule_s1base_fwd_v1.xgb"))
        assert hashlib.sha256(open(d / "frozen_newrule_s1base_fwd_v1.xgb", "rb").read()).hexdigest() == self.F2["model_sha256"]
        self.m2 = M2(d, FEATS)    # M2 scorecard blend forward snapshot: the order rule from v1.7 (files and sha256 checked in newrule_m2.M2)

    def decide(self, f: dict) -> dict:
        df = pd.DataFrame([{k: f[k] for k in FEATS}]); X = xgb.DMatrix(df); p = float(self.b.predict(X)[0]); p2 = float(self.b2.predict(X)[0]); p3 = float(self.m2.p(df)[0])
        side = 1 if p >= 0.5 else -1; ps = max(p, 1 - p); al = f["H60"] * side
        lab = self.labels[int(np.clip(np.searchsorted(self.edges, al, side="right") - 1, 0, len(self.labels) - 1))]
        tab = self.T["table"][lab]["price"]; a, b, c = (self.F["price_fit_decision_time"][k] for k in "abc")
        fitp = a + b * tab + c * (ps - 0.5); hurdle = fitp + fee(fitp)
        return dict(p=p, side="Up" if side > 0 else "Down", p_side=ps, bin=lab, table_price=tab, fitted_price=fitp,
                    take_m05=ps >= hurdle + 0.05, take_m03=ps >= hurdle + 0.03,
                    p2=p2, side2="Up" if p2 >= 0.5 else "Down", p2_side=max(p2, 1 - p2),
                    p3=p3, side3="Up" if p3 >= 0.5 else "Down", p3_side=max(p3, 1 - p3))


def pick_order(r: dict):
    """v1.8 order rule (PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md): each model clears if the best ask of ITS side is at or below ITS cap
    (cap rounded down with the largest fee: never under 3c kept). Order if at least one clears; no order if the two clear opposite sides.
    Returns (side or None, cap or None, per-model detail, reason for no order)."""
    c = {}
    for name, sk, pk in (("S1-base", "side2", "p2_side"), ("M2", "side3", "p3_side")) + ((("M3", "side4", "p4_side"),) if "side4" in r else ()):
        asks = r["books"][r[sk]]["asks"]; cap = min(math.floor((r[pk] - fee(0.5) - EDGE_KEEP) * 100 + 1e-9) / 100, CAP_MAX)
        c[name] = dict(side=r[sk], cap=cap, best=asks[0][0] if asks else None, ok=bool(asks) and asks[0][0] <= cap + 1e-9)
    if "M3" in c: c["M3"]["vote"] = M3_MODE == "vote"                # v1.14: M3 always recorded; it decides only when the owner sets CRYPTO_NEWRULE_M3=vote
    ok = [n for n in c if c[n]["ok"] and c[n].get("vote", True)]
    if not ok: return None, None, c, "best ask above both caps"
    if len({c[n]["side"] for n in ok}) > 1: return None, None, c, "the two models clear opposite sides"
    return c[ok[0]]["side"], max(c[n]["cap"] for n in ok), c, None


async def market_outcome(c, market_id: str):
    """1 if Up won, 0 if Down won, None while unresolved or unreadable. The listing service is asked first (as headstart_paper.market_outcome);
    v1.11: if it has no result yet, the order-book service is asked by the market's conditionId. It counts only when that market is closed,
    has exactly the two tokens Up and Down and names exactly one of them the winner."""
    try:
        m = (await c.get(f"{GAMMA}/markets/{market_id}", timeout=3.0)).json(); op = json.loads(m.get("outcomePrices") or "[]")
        if m.get("closed") and len(op) == 2 and op[0] in ("0", "1"): return int(op[0] == "1")
        if m.get("conditionId"):
            j = (await c.get(f"{CLOB}/markets/{m['conditionId']}", timeout=3.0)).json(); tk = j.get("tokens") or []
            win = [t.get("outcome") for t in tk if t.get("winner") is True]
            if j.get("closed") is True and sorted(t.get("outcome") for t in tk) == ["Down", "Up"] and len(win) == 1: return int(win[0] == "Up")
    except Exception:  # noqa: BLE001
        pass
    return None


def build_executor(out: Path, rb):
    """Dry run unless the owner's switch is fully on (as headstart_paper.maybe_build_live_pilot)."""
    dry = live_exec.DryRunExecutor(out.parent / "newrule_live_dryrun", rb)
    if os.getenv("CRYPTO_LIVE_ENABLED", "false").strip().lower() != "true": return dry, "dry run (CRYPTO_LIVE_ENABLED is not true)"
    if not live_exec.strategy_live(LIVE_STRATEGY): return dry, f"dry run ('{LIVE_STRATEGY}' not named in {live_exec.LIVE_STRATEGIES_ENV})"
    miss = live_exec.missing_pilot_env()
    if miss: return dry, f"dry run (missing {', '.join(miss)})"
    if live_exec.PILOT_STAKE + 1e-9 < live_exec.MIN_SHARES * CAP_MAX: return dry, f"dry run (stake ${live_exec.PILOT_STAKE:.2f} below 5 shares at {CAP_MAX})"
    try:
        vc = live_exec.VaultClient(token=os.getenv("SAFE_PASSAGE_IPC_TOKEN", ""))
        ok, detail = live_exec.check_live_preflight(vc, min_usdc=len(COINS) * max(live_exec.PILOT_STAKE, live_exec.MIN_SHARES * CAP_MAX))
        if not ok: return dry, f"dry run (preflight: {detail})"
        ex = live_exec.SignerExecutor(out.parent / "newrule_live", rb, client=vc, strategy=LIVE_STRATEGY)
        return ex, (f"LIVE: stake ${live_exec.PILOT_STAKE:.2f} (ceiling ${live_exec.PILOT_MAX_STAKE:.0f}), daily stop $0, "   # v1.13: no daily stop
                    f"budget ${live_exec.TOTAL_LOSS_STOP:.0f}, edge-loss alarm at CUSUM {live_exec.EDGE_ALARM_AT:.1f} in place of the daily stop, "
                    f"ledger {out.parent / 'newrule_live'} [{detail}]")
    except Exception as exc:  # noqa: BLE001 - never trade blind
        return dry, f"dry run (live requested but not started: {exc!r})"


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
    try: M3m = M3Model(Path(a.model_dir).expanduser())
    except Exception as exc:  # noqa: BLE001  (review, 8 Dec: a missing or changed M3 file must never stop the pilot)
        M3m = None; print(f"M3 not loaded ({exc!r}): M3 is off, the two models decide as before", flush=True)
    try: M5m, m5_why = newrule_m3v2.M3v2(Path(a.model_dir).expanduser()), None      # v1.15: M3 v2, recorded only; a missing or changed file never stops the pilot
    except Exception as exc:  # noqa: BLE001
        M5m, m5_why = None, f"M3 v2 model not loaded ({exc!r})"[:120]
    done = set()
    if (out / "outcomes.jsonl").exists():
        for line in open(out / "outcomes.jsonl"):
            try: r = json.loads(line); done.add((r["coin"], r["t0"]))
            except ValueError: pass
    print(f"{VERSION} started {datetime.now(timezone.utc):%Y-%m-%d %H:%M:%S}Z, model sha {M.F['model_sha256'][:12]}, order model M2 sha {M.m2.J['sha256']['m1'][:12]}, M3 {'off (file not loaded)' if M3m is None else 'VOTES' if M3_MODE == 'vote' else 'recorded only (no vote)'}", flush=True)
    print(f"M3 v2: {'recorded only (never a vote), sha ' + newrule_m3v2.SHA if M5m is not None else m5_why + ': rows record m3v2_skip'}", flush=True)
    bars = Bars(); asyncio.create_task(bars.run()); keep = set()
    def m3v2_all(snap, t0_):                                                         # v1.15: M3 v2 for every coin from a snapshot of complete minutes (runs in a thread)
        own = {x: newrule_m3v2.own(snap[x], t0_) for x in COINS}; res = {}
        for x in COINS:
            f5 = newrule_m3v2.features(own, x)
            if f5 is None: res[x] = dict(m3v2_skip="inputs missing (minute candles incomplete)")
            else: p5 = M5m.p(f5); res[x] = dict(p5=p5, side5="Up" if p5 >= 0.5 else "Down", p5_side=max(p5, 1 - p5), m3v2_feats=f5)
        return res
    def add_m3(r, x, t0_):                                                           # v1.14: M3's chance into the row; anything missing or failing -> no M3 entry
        if M3m is None or "side3" not in r or "p4" in r: return
        try:
            f3 = m3_features({i: v[:4] for i, v in bars.agg[x].items() if v[4] >= 60}, t0_)   # complete minutes only
            if f3 is not None:
                p4 = M3m.p(f3); r.update(p4=p4, side4="Up" if p4 >= 0.5 else "Down", p4_side=max(p4, 1 - p4), m3_feats=f3)
            else: r["m3_missing"] = True
        except Exception as exc: r["m3_error"] = repr(exc)[:80]  # noqa: BLE001
    async def at(ts):
        while time.time() < ts: await asyncio.sleep(min(0.02 if ts - time.time() < 2 else 0.5, max(ts - time.time(), 0)))
    async with httpx.AsyncClient() as c:
        async def keep_agg():                                                        # v1.14: back-fill M3's minute candles at start, again 90 s later (the minute
            n = 0                                                                    # the stream joined half-way is closed by then), then every 20 minutes;
            while True:                                                              # never in the busy seconds around an open
                if 60 <= time.time() % 900 <= 780:
                    try: print(f"M3 minute candles back-filled: {await backfill_agg(c, bars)} minutes held", flush=True)
                    except Exception as exc: print(f"M3 back-fill error: {exc!r}", flush=True)  # noqa: BLE001
                    n += 1; await asyncio.sleep(90 if n == 1 else 1200)
                else: await asyncio.sleep(20)
        keep.add(asyncio.create_task(keep_agg()))
        async def rb(tok, t0_):
            b = await read_book(c, tok, t0_); return {"asks": b["asks"], "bids": b["bids"]}, b.get("err", ""), b["at"]
        EX, how = await asyncio.to_thread(build_executor, out, rb); print(f"order path: {how}", flush=True)
        if isinstance(EX, live_exec.SignerExecutor): keep.add(asyncio.create_task(EX.recover_when_stale()))
        async def settle_soon():                                                     # v1.10: book a real order's result within seconds of the market resolving.
            while True:                                                              # No network call unless a filled order is waiting for its result (EX.settle reads the
                await asyncio.sleep(5)                                               # ledger first); quiet from 100 s before each open to 5 s after it (the order seconds).
                if not 5 <= time.time() % 900 <= 800: continue
                try:
                    n = await EX.settle(lambda mid: market_outcome(c, mid))
                    if n: print(f"LIVE settled {n} order(s)", flush=True)
                except Exception as exc:  # noqa: BLE001
                    print(f"LIVE settle error: {exc!r}", flush=True)
        if isinstance(EX, live_exec.SignerExecutor): keep.add(asyncio.create_task(settle_soon()))
        def submit_done(task):                                                       # an order task that failed must show in the log
            keep.discard(task)
            if not task.cancelled() and task.exception() is not None: print(f"order task error: {task.exception()!r}", flush=True)
        while time.time() < until:
            try:
                t0 = (int(time.time()) // 900 + 1) * 900
                if t0 - time.time() < 100: t0 += 900
                await at(t0 - 95); mk = dict(zip(COINS, await asyncio.gather(*(find_market(c, x, t0) for x in COINS))))
                await at(t0 - 55); m1 = dict(zip(COINS, await asyncio.gather(*(m1_candles(c, x, t0) for x in COINS))))
                toks20 = [(x, s, mk[x][k]) for x in COINS if mk[x] for s, k in (("Up", "tok_up"), ("Down", "tok_dn"))]
                await at(t0 - 20); books20 = await asyncio.gather(*(read_book(c, t, t0) for _, _, t in toks20))
                miss = [x for x in COINS if not mk[x]]                               # retried together: a slow lookup cannot push the decision late
                for x, m_ in zip(miss, await asyncio.gather(*(find_market(c, x, t0) for x in miss))): mk[x] = m_
                want = t0 - LAST_BAR
                while any(want not in bars.b[x] for x in COINS) and time.time() < t0 - H_WAIT: await asyncio.sleep(0.02)
                t_feat = round(time.time() - t0, 2); rows = {}
                have = [x for x in COINS if m1[x] is not None]; rows = {x: dict(coin=x, t0=t0, version=VERSION, t_feat=t_feat, skip="1-minute candles missing") for x in COINS}
                if "BTC" in have:                                                    # BTC is needed (other-coin inputs of ETH / SOL / XRP); the rest are each optional
                    sec = {x: {s: v for s, v in bars.b[x].items() if s <= want} for x in have}
                    F = features(sec, {x: m1[x] for x in have}, t0)
                    for x in have:
                        f = F[x]
                        rows[x] = dict(coin=x, t0=t0, version=VERSION, t_feat=t_feat, bar_last=max(sec[x]) - t0 if sec[x] else None,
                                       feats={k: (None if not np.isfinite(f[k]) else f[k]) for k in FEATS},
                                       **(M.decide(f) if np.isfinite(f["H60"]) and np.isfinite(f["rv60"]) else dict(skip="no head start or no 60-minute volatility (bars missing)")))
                        if M3_MODE == "vote": add_m3(rows[x], x, t0)                    # v1.14: when M3 votes it is needed before the order; recorded-only M3 is computed after the orders
                toks = [(x, s, mk[x][k]) for x in COINS if mk[x] for s, k in (("Up", "tok_up"), ("Down", "tok_dn"))]; sent_now = []
                books = await asyncio.gather(*(read_book(c, t, t0) for _, _, t in toks))
                for (x, s, _), bk in zip(toks, books): rows[x].setdefault("books", {})[s] = bk
                for (x, s, _), bk in zip(toks20, books20): rows[x].setdefault("books_t20", {})[s] = bk
                for x in COINS:
                    r = rows[x]; r["market"] = mk[x]
                    if mk[x] and not mk[x]["new_wording"]: r["skip"] = "rule wording is not the new rule (or differs from the copy saved 8 Dec)"
                    if "side" in r and "books" in r:
                        asks = r["books"][r["side"]]["asks"]; sh, usd, fe = walk(asks)
                        r.update(best_ask=asks[0][0] if asks else None, fill_shares=sh, fill_usd=usd, fill_fee=fe,
                                 take_ask_m05=bool(asks) and r["p_side"] >= asks[0][0] + fee(asks[0][0]) + 0.05)
                    if "side3" in r and "skip" not in r and "books" in r:              # real-ask rule, either model (v1.8): buy if the ask leaves 3c after the fee by S1-base or by M2
                        oside, cap, per, why = pick_order(r); r["best_ask2"] = per["S1-base"]["best"]; r["best_ask3"] = per["M2"]["best"]
                        tok_ok = mk[x].get("outcomes") == ["Up", "Down"] and bool(mk[x].get("market_id"))   # token order and a market to settle against
                        late = time.time() > t0 - LATEST                             # the tested rule decides about 5 s before the open; never send a late order
                        it = None if (oside is None or not tok_ok or late) else live_exec.make_intent(t0, x, oside.upper(), mk[x]["tok_up" if oside == "Up" else "tok_dn"], r["books"][oside]["asks"],
                                                                                             cap=cap, market_id=mk[x]["market_id"], slip=None)   # v1.9: limit = the cap (fills if the ask ticks up, still 3c kept)
                        r["order"] = dict(rule="real-ask 3c, either model" + (" or M3" if M3_MODE == "vote" else ""), side=oside, cap=cap, models=per, sent=it is not None, mode=EX.mode, why=None if it is not None else (
                            why or ("market outcomes are not [Up, Down] or no market id" if not tok_ok else f"too late ({time.time() - t0:+.1f} s)" if late else "no intent")))
                        if it is not None:
                            task = asyncio.create_task(EX.submit(it)); keep.add(task); task.add_done_callback(submit_done); sent_now.append(task)
                for x in COINS:                                                      # v1.14 (review, 8 Dec): recorded-only M3 is worked out AFTER the orders are on their way
                    r = rows[x]
                    if M3_MODE != "vote":
                        add_m3(r, x, t0)
                        if "side4" in r and "books" in r and "order" in r:
                            asks = r["books"][r["side4"]]["asks"]; cap4 = min(math.floor((r["p4_side"] - fee(0.5) - EDGE_KEEP) * 100 + 1e-9) / 100, CAP_MAX)
                            r["order"]["models"]["M3"] = dict(side=r["side4"], cap=cap4, best=asks[0][0] if asks else None, ok=bool(asks) and asks[0][0] <= cap4 + 1e-9, vote=False)
                v2 = {}                                                              # v1.15: M3 v2 only once this window's orders are placed (their tasks done,
                if any("side3" in rows[x] for x in COINS):                           # at most 8 s), worked out in a thread; any failure -> m3v2_skip, nothing else changes
                    try:
                        if sent_now: await asyncio.wait(sent_now, timeout=8.0)
                        if M5m is None: v2 = {x: dict(m3v2_skip=m5_why) for x in COINS}
                        else:
                            snap = {x: {i: v[:4] + [v[5]] for i, v in bars.agg[x].items() if v[4] >= 60} for x in COINS}   # complete minutes only
                            v2 = await asyncio.to_thread(m3v2_all, snap, t0)
                    except Exception as exc:  # noqa: BLE001
                        v2 = {x: dict(m3v2_skip=f"error {exc!r}"[:120]) for x in COINS}
                for x in COINS:
                    r = rows[x]
                    if "side3" in r: r.update(v2.get(x, {}))
                    append(out / f"decisions_{datetime.fromtimestamp(t0, timezone.utc):%Y%m%d}.jsonl", r)
                msg = " | ".join(f"{x} {r.get('side', '-')} p {r.get('p_side', 0):.3f} fit {r.get('fitted_price', 0):.3f} ask {r.get('best_ask')} "
                                 f"| S1b {r.get('side2', '-')} p {r.get('p2_side', 0):.3f} ask {r.get('best_ask2')} | M2 {r.get('side3', '-')} p {r.get('p3_side', 0):.3f} ask {r.get('best_ask3')} | M3 {r.get('side4', '-')} p {r.get('p4_side', 0):.3f} {'INTENT' if (r.get('order') or {}).get('sent') else 'pass'}"
                                 f"{' ' + r['skip'] if 'skip' in r else ''}" for x, r in rows.items())
                print(f"{datetime.fromtimestamp(t0, timezone.utc):%m-%d %H:%M}Z feat {t_feat}s  {msg}", flush=True)
                await settle(c, out, done)
                if isinstance(EX, live_exec.SignerExecutor):
                    try:
                        n = await EX.settle(lambda mid: market_outcome(c, mid))
                        if n: print(f"LIVE settled {n} order(s)", flush=True)
                    except Exception as exc:  # noqa: BLE001
                        print(f"LIVE settle error: {exc!r}", flush=True)
            except Exception as exc:  # noqa: BLE001 - one bad window must not stop the book (Restart=no); in-flight orders finish on their own
                print(f"window error, skipped: {exc!r}", flush=True); await asyncio.sleep(5)


if __name__ == "__main__":
    asyncio.run(main())
