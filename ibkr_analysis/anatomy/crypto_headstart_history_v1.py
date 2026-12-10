"""PREREG_2026-12-07_crypto-headstart-newrule-history_v1.md: the pilot's head start H against the new settlement rule rebuilt from Binance 1-second mids.
Run on the VPS:  nice -n 10 ~/crypto_lab/venv/bin/python crypto_headstart_history_v1.py   (writes ~/headstart_history_v1/)"""
import glob, json, math, os, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import httpx, numpy as np, pandas as pd

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "headstart_history_v1"); os.makedirs(OUT, exist_ok=True)
KDIR = os.path.join(HOME, "crypto_lab", "data", "klines_1s"); DEC = os.path.join(HOME, "crypto_lab", "data", "headstart_paper")
ts = lambda *a: int(datetime(*a, tzinfo=timezone.utc).timestamp())             # noqa: E731
NEW0, OLDC0, OLDC1 = ts(2026, 12, 4, 16, 45), ts(2026, 11, 24), ts(2026, 12, 4, 16, 30)
H0, H1, HALF = ts(2026, 2, 1), ts(2026, 11, 14, 23, 45), ts(2026, 7, 1)
COINS, MIN_BP = ("BTC", "ETH"), 3.0
fee = lambda p: 0.07 * p * (1 - p)                                               # noqa: E731


def mean_ok(a, need):
    v = a[~np.isnan(a)]; return float(v.mean()) if len(v) >= need else None


def pieces(arr, i):
    """H and the three rebuilt outcomes for the window whose t0 is index i of arr (log mids, one a second, NaN = no bar)"""
    pre = arr[i - 60:i - 5]; newest = arr[i - 6]
    m = mean_ok(pre, 50); H = None if m is None or np.isnan(newest) else (newest - m) * 1e4
    s_pre, s_post = mean_ok(arr[i - 60:i], 50), mean_ok(arr[i:i + 60], 50)
    e60, whole = mean_ok(arr[i + 840:i + 900], 50), mean_ok(arr[i:i + 900], 800)
    up = lambda a, b: None if a is None or b is None else int(a >= b)          # noqa: E731
    return H, dict(A=up(e60, s_pre), B=up(e60, s_post), old=up(whole, s_pre))


def api_arr(coin, t0):
    """log mids t0-60 .. t0+939 from the Binance API (index 60 = t0)"""
    with httpx.Client() as cl:
        for k in range(4):
            try:
                r = cl.get("https://api.binance.com/api/v3/klines", params={"symbol": f"{coin}USDT", "interval": "1s", "startTime": (t0 - 60) * 1000, "limit": 1000}, timeout=25)
                if r.status_code == 200: break
            except httpx.HTTPError:
                pass
            time.sleep(2 + 3 * k)
        else:
            return None
    a = np.full(1000, np.nan)
    for row in r.json():
        j = int(row[0]) // 1000 - (t0 - 60)
        if 0 <= j < 1000: a[j] = math.log((float(row[2]) + float(row[3])) / 2)
    return a


def calibration():
    W = {}
    for f in (os.path.join(HOME, "inwindow_newrule_v1", "windows.json"), os.path.join(HOME, "trailing_side_v1", "windows_A.json")):
        for w in json.load(open(f)):
            if "err" not in w and w["coin"] in COINS and OLDC0 <= w["t0"]: W[(w["coin"], w["t0"])] = w
    keys = sorted(W); print(f"calibration windows {len(keys)}", flush=True)
    with ThreadPoolExecutor(6) as ex: arrs = dict(zip(keys, ex.map(lambda k: api_arr(*k), keys)))
    rec = {}
    for f in sorted(glob.glob(os.path.join(DEC, "decisions_2026*.jsonl"))):
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            rec.setdefault((r["coin"], int(r["t0"])), r.get("h_bp"))
    agree = {"new A": [0, 0], "new B": [0, 0], "old": [0, 0]}; hcheck = []; prices = []
    for k in keys:
        a, w = arrs[k], W[k]
        if a is None: continue
        H, o = pieces(a, 60)
        if w["t0"] >= NEW0:
            for c in ("A", "B"):
                if o[c] is not None: agree[f"new {c}"][0] += int(o[c] == w["up"]); agree[f"new {c}"][1] += 1
            hp = rec.get(k)                                                     # price: highest BUY print on the favoured token in [t0-10, t0+10)
            if hp is not None and abs(hp) >= MIN_BP:
                tok = w["tok_up"] if hp > 0 else w["tok_dn"]
                p = [pr for (ti, tk, pr) in w["buys"] if tk == tok and w["t0"] - 10 <= ti < w["t0"] + 10]
                if p: prices.append(max(p))
        elif w["t0"] <= OLDC1 and o["old"] is not None:
            agree["old"][0] += int(o["old"] == w["up"]); agree["old"][1] += 1
        if H is not None and rec.get(k) is not None: hcheck.append((H, rec[k]))
    h = np.array(hcheck)
    hres = dict(n=len(h), corr=round(float(np.corrcoef(h[:, 0], h[:, 1])[0, 1]), 4) if len(h) > 2 else None,
                same_side_when_recorded_ge_3=round(float(np.mean(np.sign(h[np.abs(h[:, 1]) >= 3, 0]) == np.sign(h[np.abs(h[:, 1]) >= 3, 1]))), 4) if len(h) else None,
                median_abs_diff_bp=round(float(np.median(np.abs(h[:, 0] - h[:, 1]))), 3) if len(h) else None)
    ag = {k: dict(n=v[1], agree=round(v[0] / v[1], 4) if v[1] else None) for k, v in agree.items()}
    P = float(np.mean(prices)) if prices else None
    return ag, hres, dict(n=len(prices), avg_price=round(P, 4) if P else None, median=round(float(np.median(prices)), 4) if prices else None,
                          breakeven=round(P + fee(P), 4) if P else None)


def load_coin(coin):
    n = H1 + 2000 - (H0 - 120); arr = np.full(n, np.nan)
    for f in sorted(glob.glob(os.path.join(KDIR, f"{coin}USDT-1s-*.parquet"))):
        d = pd.read_parquet(f); t = d.ts.to_numpy().astype(np.int64) - (H0 - 120); ok = (t >= 0) & (t < n)
        arr[t[ok]] = np.log((d.high.to_numpy()[ok] + d.low.to_numpy()[ok]) / 2)
    return arr


def binom_p_ge(k, n, p):
    if n == 0: return None
    from math import lgamma, log, exp
    return float(sum(exp(lgamma(n + 1) - lgamma(i + 1) - lgamma(n - i + 1) + i * log(p) + (n - i) * log(1 - p)) for i in range(k, n + 1)))


def main():
    ag, hres, price = calibration(); print("calibration", ag, hres, price, flush=True)
    conv = "A" if (ag["new A"]["agree"] or 0) >= (ag["new B"]["agree"] or 0) else "B"
    BE = price["breakeven"]
    rows = []
    for coin in COINS:
        arr = load_coin(coin); base = H0 - 120
        for t0 in range(H0, H1 + 1, 900):
            i = t0 - base; H, o = pieces(arr, i)
            if H is None or o[conv] is None: continue
            rows.append(dict(coin=coin, t0=t0, H=H, new=o[conv], old=o["old"]))
        print(coin, "windows with data", sum(1 for r in rows if r["coin"] == coin), flush=True)
    R = pd.DataFrame(rows); Hm = R.pivot_table(index="t0", columns="coin", values="H")
    R["eth_h"] = R.t0.map(Hm["ETH"]) if "ETH" in Hm else np.nan
    S = R[R.H.abs() >= MIN_BP].copy(); S["win_new"] = ((S.H > 0).astype(int) == S.new).astype(int)
    S["win_old"] = np.where(S.old.isna(), np.nan, ((S.H > 0).astype(int) == S.old).astype(float))
    S["confirmed"] = (S.coin == "ETH") | (S.eth_h * np.sign(S.H) >= MIN_BP)
    def ln(X):
        n, k = len(X), int(X.win_new.sum())
        return dict(n=n, win_new=round(k / n, 4) if n else None, p_vs_breakeven=round(binom_p_ge(k, n, BE), 5) if n and BE else None,
                    win_old=round(float(X.win_old.mean()), 4) if n else None)
    res = dict(prereg="PREREG_2026-12-07_crypto-headstart-newrule-history_v1.md", calibration=ag, convention_used=conv, h_check=hres, price=price,
               windows_all=int(len(R)), windows_signal=int(len(S)))
    res["PRIMARY BTC+ETH"] = ln(S); res["BTC"] = ln(S[S.coin == "BTC"]); res["ETH"] = ln(S[S.coin == "ETH"])
    res["ETH confirmation"] = ln(S[S.confirmed]); res["Feb-Jun"] = ln(S[S.t0 < HALF]); res["Jul-14 Nov"] = ln(S[S.t0 >= HALF])
    res["by month"] = {m: ln(g) for m, g in S.groupby(pd.to_datetime(S.t0, unit="s").dt.strftime("%Y-%m"))}
    w = res["PRIMARY BTC+ETH"]["win_new"]
    res["breakeven_price_for_new_rule_win_rate"] = round(float([p for p in np.arange(0.30, 0.70, 0.0005) if p + fee(p) <= w][-1]), 4) if w else None
    ok_all = all((res[k]["win_new"] or 0) > BE for k in ("BTC", "ETH", "Feb-Jun", "Jul-14 Nov"))
    reliable = max(ag["new A"]["agree"] or 0, ag["new B"]["agree"] or 0) >= 0.95
    res["READING"] = ("UNRELIABLE (calibration under 95%) - " if not reliable else "") + (
        "FAIL" if w <= BE else "PASS" if res["PRIMARY BTC+ETH"]["p_vs_breakeven"] < 0.01 and ok_all else "UNCLEAR")
    json.dump(res, open(os.path.join(OUT, "result_v1.json"), "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
