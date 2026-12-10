"""PREREG_2026-12-07_crypto-late-plus-model_v1.md: late-move signal plus the early model's agreement, 16 Nov - now, rebuilt new-rule outcome.
Run on the VPS (same folder as crypto_headstart_history_v1.py):  nice -n 10 ~/crypto_lab/venv/bin/python crypto_late_plus_model_v1.py"""
import glob, json, math, os, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import numpy as np
from crypto_headstart_history_v1 import api_arr, binom_p_ge, NEW0

HOME = os.path.expanduser("~"); OUT = os.path.join(HOME, "late_plus_model_v1"); os.makedirs(OUT, exist_ok=True)
T0 = int(datetime(2026, 11, 16, tzinfo=timezone.utc).timestamp()); BE = 0.5825; COINS = ("BTC", "ETH")


def mmean(a, need):
    v = a[~np.isnan(a)]; return v.mean() if len(v) >= need else np.nan


def main():
    E = {}
    for f in sorted(glob.glob(os.path.join(HOME, "crypto_lab", "data", "signal", "early_2026*.jsonl"))):
        for line in open(f):
            try: r = json.loads(line)
            except ValueError: continue
            for c, p in (r.get("p") or {}).items(): E.setdefault((c, int(r["t0"])), float(p))
    REAL = {}
    for w in json.load(open(os.path.join(HOME, "inwindow_newrule_v1", "windows.json"))):
        if "err" not in w and w["t0"] >= NEW0: REAL[(w["coin"], w["t0"])] = w["up"]
    last = int(time.time()) // 900 * 900 - 1800
    keys = [(c, t0) for t0 in range(T0, last + 1, 900) for c in COINS]
    drop = dict(no_model=0, no_bars=0)
    keys_m = [k for k in keys if k in E]; drop["no_model"] = len(keys) - len(keys_m)
    with ThreadPoolExecutor(6) as ex: arrs = list(ex.map(lambda k: api_arr(*k), keys_m))
    rows = []
    for k, a in zip(keys_m, arrs):
        if a is None: drop["no_bars"] += 1; continue
        nw, pre, l10 = a[54], mmean(a[0:55], 50), a[44]
        s0, e = mmean(a[0:60], 50), mmean(a[900:960], 50)
        if np.isnan(nw) or np.isnan(pre) or np.isnan(s0) or np.isnan(e) or np.isnan(l10): drop["no_bars"] += 1; continue
        H = (nw - pre) * 1e4; up = int(e >= s0)
        rows.append(dict(coin=k[0], t0=k[1], H=H, late=(nw - l10) * 1e4 / H if H else np.nan, p=E[k], up=up, real=REAL.get(k)))
    S = [r for r in rows if abs(r["H"]) >= 3]
    for r in S:
        r["win"] = int((r["H"] > 0) == (r["up"] == 1)); r["agree"] = (r["p"] - 0.5) * np.sign(r["H"]) > 0
        r["late_ok"] = 0.5 <= r["late"] <= 1; r["win_real"] = None if r["real"] is None else int((r["H"] > 0) == (r["real"] == 1))
    def ln(X):
        n, k = len(X), sum(x["win"] for x in X); rr = [x["win_real"] for x in X if x["win_real"] is not None]
        return dict(n=n, win=round(k / n, 4) if n else None, p_vs_breakeven=round(binom_p_ge(k, n, BE), 4) if n else None,
                    BTC=f"{sum(x['win'] for x in X if x['coin'] == 'BTC')}/{sum(1 for x in X if x['coin'] == 'BTC')}",
                    ETH=f"{sum(x['win'] for x in X if x['coin'] == 'ETH')}/{sum(1 for x in X if x['coin'] == 'ETH')}",
                    old_period=f"{sum(x['win'] for x in X if x['t0'] < NEW0)}/{sum(1 for x in X if x['t0'] < NEW0)}",
                    new_period=f"{sum(x['win'] for x in X if x['t0'] >= NEW0)}/{sum(1 for x in X if x['t0'] >= NEW0)}",
                    new_period_real_settlement=f"{sum(rr)}/{len(rr)}")
    res = dict(prereg="PREREG_2026-12-07_crypto-late-plus-model_v1.md", windows=len(keys), drops=drop, rows=len(rows), breakeven=BE,
               rebuild_vs_real_new_period=f"{sum(1 for r in rows if r['real'] is not None and r['real'] == r['up'])}/{sum(1 for r in rows if r['real'] is not None)}")
    res["PRIMARY late & model agrees"] = ln([r for r in S if r["late_ok"] and r["agree"]])
    res["late only"] = ln([r for r in S if r["late_ok"]])
    res["late & model against"] = ln([r for r in S if r["late_ok"] and not r["agree"]])
    res["model agrees (no late)"] = ln([r for r in S if r["agree"]])
    res["|H|>=3 alone"] = ln(S)
    p = res["PRIMARY late & model agrees"]
    res["READING"] = "FAIL" if not p["n"] or p["win"] <= BE else "PASS" if p["p_vs_breakeven"] < 0.10 else "UNCLEAR"
    json.dump(res, open(os.path.join(OUT, "result_v1.json"), "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
