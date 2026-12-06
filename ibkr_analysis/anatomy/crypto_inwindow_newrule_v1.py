"""PREREG_2026-12-07_crypto-inwindow-newrule_v1.md: buy the side that is ahead part-way through a 15-minute Up/Down window, priced at the highest BUY
print in the 30 s after the decision. Public data only (Gamma, data API v2 trades, Binance 1-second klines); reads the in-window recorder's files for the
price-proxy check. Run on the VPS:  nice -n 10 ~/crypto_lab/venv/bin/python crypto_inwindow_newrule_v1.py   (writes ~/inwindow_newrule_v1/)"""
import json, math, os, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import httpx

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "inwindow_newrule_v1"); os.makedirs(OUT, exist_ok=True)
IW = os.path.join(HOME, "crypto_lab", "data", "inwindow")
GAMMA, TRADES, KL = "https://gamma-api.polymarket.com/markets", "https://data-api.polymarket.com/v2/trades", "https://api.binance.com/api/v3/klines"
ts = lambda *a: int(datetime(*a, tzinfo=timezone.utc).timestamp())             # noqa: E731
NEW0, OLD0, OLD1 = ts(2026, 12, 4, 16, 45), ts(2026, 12, 1), ts(2026, 12, 4, 16, 30)
COINS = ("BTC", "ETH", "SOL", "XRP"); MINS, THR = (5, 10, 13), (5.0, 10.0, 20.0); PMAX = 0.97
fee = lambda p: 0.07 * p * (1 - p)                                               # noqa: E731


def get(cl, url, params):
    for k in range(4):
        try:
            r = cl.get(url, params=params, timeout=25)
            if r.status_code == 200: return r.json()
            if r.status_code in (429, 500, 502, 503, 504): time.sleep(2 + 3 * k); continue
            return None
        except httpx.HTTPError:
            time.sleep(2 + 3 * k)
    return None


def window(coin, t0):
    """everything one window needs: settled outcome, token ids, Binance 1 s closes, BUY prints t0+300 .. t0+810"""
    with httpx.Client() as cl:
        js = get(cl, GAMMA, {"slug": f"{coin.lower()}-updown-15m-{t0}", "closed": "true"}) or get(cl, GAMMA, {"slug": f"{coin.lower()}-updown-15m-{t0}"})
        if not js: return dict(coin=coin, t0=t0, err="no market")
        m = js[0]; d = " ".join((m.get("description") or "").split())
        wording = "new" if "60-second TWAP at the beginning" in d else "old" if "greater than or equal to the price at the beginning" in d else "other"
        try:
            oc, px, tok = json.loads(m["outcomes"]), [float(x) for x in json.loads(m["outcomePrices"])], json.loads(m["clobTokenIds"])
        except (KeyError, ValueError, TypeError):
            return dict(coin=coin, t0=t0, err="bad market fields")
        if oc != ["Up", "Down"] or not m.get("closed") or sorted(px) != [0.0, 1.0]: return dict(coin=coin, t0=t0, err="not settled")
        kl = get(cl, KL, {"symbol": f"{coin}USDT", "interval": "1s", "startTime": (t0 - 60) * 1000, "limit": 1000}) or []
        closes = {int(r[0]) // 1000: math.log(float(r[4])) for r in kl}
        buys, cur = [], None                                                     # fix after a zero-trade first run: v2 pages by cursor only
        while True:
            tr = get(cl, TRADES, {"condition": m["conditionId"], "limit": 1000, **({"cursor": cur} if cur else {})})
            if tr is None: return dict(coin=coin, t0=t0, err="trades request failed")
            buys += [(int(x["timestamp"]), x["token_id"], float(x["price"])) for x in tr.get("data", []) if x.get("side") == "BUY"]
            cur = (tr.get("pagination") or {}).get("next_cursor")
            if not (tr.get("pagination") or {}).get("has_more") or not cur: break
        return dict(coin=coin, t0=t0, up=int(px[0] == 1.0), wording=wording, tok_up=tok[0], tok_dn=tok[1], closes=closes, buys=buys, n_kl=len(kl))


def trade(w, m, thr):
    """(result per $1, price, win) or a reason string"""
    sec = [s for s in range(w["t0"] - 60, w["t0"]) if s in w["closes"]]
    if len(sec) < 50: return "no start bars"
    s0 = sum(w["closes"][s] for s in sec) / len(sec); t = w["t0"] + 60 * m
    if t - 1 not in w["closes"]: return "no decision bar"
    L = (w["closes"][t - 1] - s0) * 1e4
    if abs(L) < thr: return "small lead"
    up = L > 0; tok = w["tok_up"] if up else w["tok_dn"]
    p = [pr for (ti, tk, pr) in w["buys"] if tk == tok and t <= ti < t + 30]
    if not p: return "no print"
    p = max(p)
    if p >= PMAX: return "price >= 0.97"
    win = int(w["up"] == int(up)); return ((1 / (p + fee(p)) - 1) if win else -1.0, p, win, L)


def line(R):
    n = len(R)
    if not n: return dict(n=0)
    x = [r[0] for r in R]; mu = sum(x) / n; sd = math.sqrt(sum((v - mu) ** 2 for v in x) / (n - 1)) if n > 1 else float("nan")
    return dict(n=n, mean_per_dollar=round(mu, 4), t=round(mu / sd * math.sqrt(n), 2) if n > 1 and sd > 0 else None,
                win_rate=round(sum(r[2] for r in R) / n, 3), avg_price=round(sum(r[1] for r in R) / n, 3))


def proxy_check(W):
    """old period, minute 5: the in-window recorder's real best ask on the side that was ahead, against the highest BUY print in the next 30 s"""
    above = below = 0; diffs = []
    for day in range(1, 5):
        f = os.path.join(IW, f"inwindow_202612{day:02d}.jsonl")
        if not os.path.exists(f): continue
        for line_ in open(f):
            r = json.loads(line_); c = (r.get("checks") or {}).get("5") or (r.get("checks") or {}).get(5)
            w = W.get((r["coin"], int(r["t0"])))
            if not c or not w or "err" in w or not (OLD0 <= int(r["t0"]) <= OLD1): continue
            try:
                lead = float(c["c_bp"]); books = c["books"] if isinstance(c["books"], dict) else None
                side = "up" if lead > 0 else "down"; ask = books["D"][side]["asks"][0][0]
            except (KeyError, TypeError, ValueError, IndexError):
                continue
            tok = w["tok_up"] if side == "up" else w["tok_dn"]; t = int(r["t0"]) + 300
            p = [pr for (ti, tk, pr) in w["buys"] if tk == tok and t <= ti < t + 30]
            if not p: continue
            d = max(p) - float(ask); diffs.append(d); above += d >= -1e-9; below += d < -1e-9
    diffs.sort()
    return dict(n=len(diffs), print_at_or_above_ask=above, print_below_ask=below, median_print_minus_ask=round(diffs[len(diffs) // 2], 4) if diffs else None)


def main():
    now = time.time(); jobs = []
    for t0 in range(OLD0, int(now) - 900 - 600, 900):
        if OLD1 < t0 < NEW0: continue
        jobs += [(c, t0) for c in COINS]
    cf = os.path.join(OUT, "windows.json"); W = {}
    if os.path.exists(cf): W = {(w["coin"], w["t0"]): w for w in json.load(open(cf))}
    todo = [j for j in jobs if j not in W]
    print(f"{len(jobs)} windows, {len(todo)} to fetch", flush=True)
    with ThreadPoolExecutor(6) as ex:
        for i, w in enumerate(ex.map(lambda j: window(*j), todo)):
            W[(w["coin"], w["t0"])] = w
            if i % 200 == 0: print(f"{i}/{len(todo)}", flush=True)
    json.dump([{**w, "closes": {str(k): v for k, v in w.get("closes", {}).items()}} for w in W.values()], open(cf, "w"))
    for w in W.values():
        if "closes" in w: w["closes"] = {int(k): v for k, v in w["closes"].items()}
    res = dict(prereg="PREREG_2026-12-07_crypto-inwindow-newrule_v1.md", errors={}, wording_check={})
    for w in W.values():
        if "err" in w: res["errors"][w["err"]] = res["errors"].get(w["err"], 0) + 1
        else:
            k = ("new" if w["t0"] >= NEW0 else "old") + "_period:" + w["wording"]; res["wording_check"][k] = res["wording_check"].get(k, 0) + 1
    for per, new in (("NEW rule", True), ("old rule (context)", False)):
        P = [w for w in W.values() if "err" not in w and (w["t0"] >= NEW0) == new]; out = {}
        for m in MINS:
            for thr in THR:
                cell = {}; why = {}
                for c in COINS:
                    R = []
                    for w in (x for x in P if x["coin"] == c):
                        r = trade(w, m, thr)
                        if isinstance(r, str): why[r] = why.get(r, 0) + 1
                        else: R.append(r)
                    cell[c] = R
                out[f"m{m}_L{int(thr)}"] = {"BTC+ETH": line(cell["BTC"] + cell["ETH"]), "BTC": line(cell["BTC"]), "ETH": line(cell["ETH"]),
                                            "SOL": line(cell["SOL"]), "XRP": line(cell["XRP"]), "not traded": why}
        res[per] = out
    p = res["NEW rule"]["m10_L5"]
    a, b, e = p["BTC+ETH"], p["BTC"], p["ETH"]
    res["READING"] = ("no sample" if not a["n"] else "FAIL" if a["mean_per_dollar"] <= 0 else
                      "PASS" if (a["t"] or 0) >= 2.0 and b.get("mean_per_dollar", 0) > 0 and e.get("mean_per_dollar", 0) > 0 else "UNCLEAR")
    res["price_proxy_check_old_m5"] = proxy_check(W)
    json.dump(res, open(os.path.join(OUT, "result_v1.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k not in ("NEW rule", "old rule (context)")}, indent=1))
    for per in ("NEW rule", "old rule (context)"):
        print(per)
        for k, v in res[per].items(): print("  ", k, {c: v[c] for c in ("BTC+ETH", "BTC", "ETH", "SOL", "XRP")})


if __name__ == "__main__":
    main()
