"""Opening half-hour indicator screen (PREREG_2026-11-27_open30-indicator-screen_v1.md). One indicator per run.
py -3.14 -I -X utf8 open30_screen_v1.py <indicator> <out json>      indicator: rsi6 (more added page by page)"""
import json, sys
import numpy as np, pandas as pd

IND, OUT = sys.argv[1], sys.argv[2]; WIN = sys.argv[3] if len(sys.argv) > 3 else "open"; rng = np.random.default_rng(2026)
WLO, WHI = (570, 599) if WIN == "open" else (929, 949)          # bars whose close is 09:31-10:00 / 15:30-15:50
h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet"); ts = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, o=h.open, h=h.high, l=h.low, c=h.close, v=h.volume))
X = X[(X.date >= "2015-10-01") & (X.date <= "2025-12-31") & (X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)
c = X.c.values; n = len(X)


def sma_cn(x, nn, mm=1):
    y = np.full(len(x), np.nan); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v):
            p = v if not np.isfinite(p) else (mm * v + (nn - mm) * p) / nn
        y[i] = p
    return y


# ---- indicator -> call array (+1 up, -1 down, 0 none), on bar close
def shift(a, k=1):
    return np.r_[[np.nan] * k, a[:-k]]


def ema(a, span):
    return pd.Series(a).ewm(span=span, adjust=False).mean().values


o_, h_, l_, v_ = X.o.values, X.h.values, X.l.values, X.v.values
newday = np.r_[True, X.date.values[1:] != X.date.values[:-1]]
if IND == "rsi6":
    d = np.r_[np.nan, np.diff(c)]; val = 100 * sma_cn(np.where(np.isfinite(d), np.maximum(d, 0), np.nan), 6) / sma_cn(np.abs(d), 6)
    prev = shift(val)
    call = np.where((val < 25) & (prev >= 25), 1, np.where((val > 80) & (prev <= 80), -1, 0)); VAL_NAME = "RSI(6)"
elif IND == "boll":
    ma = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values; up, lo = ma + 2 * sd, ma - 2 * sd
    pc, pu, pl = shift(c), shift(up), shift(lo)
    call = np.where((c < lo) & (pc >= pl), 1, np.where((c > up) & (pc <= pu), -1, 0)); val = (c - ma) / (2 * sd) * 100; VAL_NAME = "Bollinger (20, 2)"
elif IND == "new0":
    ll, hh = pd.Series(l_).rolling(21).min().values, pd.Series(h_).rolling(21).max().values; val = sma_cn((c - ll) / (hh - ll) * 100, 5)
    prev = shift(val); call = np.where((val < 20) & (prev >= 20), 1, np.where((val > 80) & (prev <= 80), -1, 0)); VAL_NAME = "NEW0 (中线)"
elif IND == "macd":
    mline = ema(c, 12) - ema(c, 26); sig = ema(mline, 9); dif = mline - sig; pd_ = shift(dif)
    call = np.where((dif > 0) & (pd_ <= 0), 1, np.where((dif < 0) & (pd_ >= 0), -1, 0)); val = dif; VAL_NAME = "MACD (12, 26, 9)"
elif IND == "emastack":
    e8, e20, e60 = ema(c, 8), ema(c, 20), ema(c, 60); su = (e8 > e20) & (e20 > e60); sd_ = (e8 < e20) & (e20 < e60)
    call = np.where(su & ~np.r_[False, su[:-1]], 1, np.where(sd_ & ~np.r_[False, sd_[:-1]], -1, 0)); val = (e8 / e60 - 1) * 100; VAL_NAME = "EMA stack (8 / 20 / 60)"
elif IND == "vwap":
    tp = (h_ + l_ + c) / 3; g = X.groupby("date"); cpv = (pd.Series(tp * v_)).groupby(X.date).cumsum().values; cv = pd.Series(v_).groupby(X.date).cumsum().values
    vw = cpv / np.where(cv > 0, cv, np.nan); above = c > vw; pa = np.r_[False, above[:-1]]
    first = newday.copy()                                                     # the day's first bar has no same-day previous bar: no call
    call = np.where(~first & above & ~pa & np.isfinite(vw), 1, np.where(~first & ~above & pa & np.isfinite(vw), -1, 0)); val = (c / vw - 1) * 100; VAL_NAME = "VWAP cross"
elif IND == "volspike":
    avg = X.assign(v=v_).groupby("m").v.transform(lambda s: s.shift(1).rolling(20, min_periods=15).mean()).values
    ratio = v_ / avg; spike = ratio >= 3
    call = np.where(spike & (c > o_), 1, np.where(spike & (c < o_), -1, 0)); val = ratio; VAL_NAME = "Volume spike (3x same minute)"
elif IND == "candles":
    body = np.abs(c - o_); rg = h_ - l_; lo_sh = np.minimum(o_, c) - l_; up_sh = h_ - np.maximum(o_, c)
    hammer = (rg > 0) & (lo_sh >= 2 * body) & (up_sh <= 0.25 * rg); star = (rg > 0) & (up_sh >= 2 * body) & (lo_sh <= 0.25 * rg)
    po, pc = shift(o_), shift(c); pbody = np.abs(pc - po)
    beng = (pc < po) & (c > o_) & (o_ <= pc) & (c >= po) & (body > pbody); seng = (pc > po) & (c < o_) & (o_ >= pc) & (c <= po) & (body > pbody)
    dec1, dec2 = shift(c, 1) < shift(c, 6), shift(c, 2) < shift(c, 7); ris1, ris2 = shift(c, 1) > shift(c, 6), shift(c, 2) > shift(c, 7)
    upc = (hammer & dec1) | (beng & dec2); dnc = (star & ris1) | (seng & ris2)
    call = np.where(upc & ~dnc, 1, np.where(dnc & ~upc, -1, 0)); val = np.where(rg > 0, (c - o_) / rg * 100, 0); VAL_NAME = "Hammer / engulfing candles"
elif IND in ("or5", "or15"):
    w = 5 if IND == "or5" else 15; inr = (X.m.values >= 570) & (X.m.values < 570 + w)
    orh = pd.Series(np.where(inr, h_, np.nan)).groupby(X.date).transform("max").values; orl = pd.Series(np.where(inr, l_, np.nan)).groupby(X.date).transform("min").values
    after = X.m.values >= 570 + w; br_up = after & (c > orh); br_dn = after & (c < orl)
    fu = br_up & (pd.Series(br_up.astype(int)).groupby(X.date).cumsum().values == 1); fd = br_dn & (pd.Series(br_dn.astype(int)).groupby(X.date).cumsum().values == 1)
    call = np.where(fu, 1, np.where(fd, -1, 0)); val = np.where(orh > orl, (c - (orh + orl) / 2) / (orh - orl) * 100, 0); VAL_NAME = f"Opening-range break ({w} min)"
elif IND in ("rng30", "dayrng"):
    mm = X.m.values
    if IND == "rng30":
        inr = (mm >= 900) & (mm < 930)
        rh = pd.Series(np.where(inr, h_, np.nan)).groupby(X.date).transform("max").values; rl = pd.Series(np.where(inr, l_, np.nan)).groupby(X.date).transform("min").values
        after = mm >= 930; VAL_NAME = "15:00-15:30 range break"
    else:
        rh = pd.Series(h_).groupby(X.date).cummax().groupby(X.date).shift(1).values; rl = pd.Series(l_).groupby(X.date).cummin().groupby(X.date).shift(1).values
        after = mm >= 929; VAL_NAME = "Day-range break"
    br_up = after & (c > rh); br_dn = after & (c < rl)
    fu = br_up & (pd.Series(br_up.astype(int)).groupby(X.date).cumsum().values == 1); fd = br_dn & (pd.Series(br_dn.astype(int)).groupby(X.date).cumsum().values == 1)
    call = np.where(fu, 1, np.where(fd, -1, 0)); val = np.where(rh > rl, (c - (rh + rl) / 2) / (rh - rl) * 100, 0)
else:
    raise SystemExit("unknown indicator")
X["val"] = val; X["call"] = call

# ---- forward moves (same day only)
same = X.date.values
for k in (1, 3, 5, 10):
    fwd = np.r_[c[k:], [np.nan] * k]; okk = np.r_[same[k:] == same[:-k], [False] * k]
    X[f"f{k}"] = np.where(okk, (fwd / c - 1) * 100, np.nan)
X["yr"] = X.date.str[:4].astype(int); X["per"] = np.where(X.yr <= 2019, "2016-19", np.where(X.yr <= 2023, "2020-23", "2024-25"))
W = X[(X.m >= WLO) & (X.m <= WHI) & (X.date >= "2016-01-01")]
calls = W[W.call != 0].copy()
for k in (1, 3, 5, 10):
    calls[f"s{k}"] = calls[f"f{k}"] * calls.call
pool = {p: {m: g for m, g in W.groupby(["per", "m"]).get_group((p, m)).groupby("m")} if False else None for p in ("2016-19", "2020-23", "2024-25")}
POOL = {(p, m): g[[f"f{k}" for k in (1, 3, 5, 10)]].values for (p, m), g in W.groupby(["per", "m"])}
res = dict(indicator=VAL_NAME, periods={}, years={}, examples={})
for p, g in calls.groupby("per"):
    r = dict(n=int(len(g)), n_up=int((g.call > 0).sum()), n_down=int((g.call < 0).sum()), days=int(g.date.nunique()))
    for k in (1, 3, 5, 10):
        s = g[f"s{k}"].dropna(); r[f"hit{k}"] = round(float((s > 0).mean() * 100), 1); r[f"mean{k}"] = round(float(s.mean()), 4)
        sims = np.empty(1000)
        mins, dirs = g.m.values, g.call.values; idx = [k_ for k_ in (1, 3, 5, 10)].index(k)
        draws = []
        for mm, dd in zip(mins, dirs):
            arr = POOL[(p, mm)][:, idx]; arr = arr[np.isfinite(arr)]
            draws.append(dd * rng.choice(arr, 1000))
        sims = np.mean(np.vstack(draws), axis=0)
        r[f"rand{k}_mean"] = round(float(sims.mean()), 4); r[f"rand{k}_p95"] = round(float(np.percentile(sims, 95)), 4)
        r[f"rand{k}_p5"] = round(float(np.percentile(sims, 5)), 4); r[f"beats{k}"] = bool(s.mean() > np.percentile(sims, 95))
        r[f"share_rand_ge{k}"] = round(float((sims >= s.mean()).mean()), 3)
        for sd, nm in ((1, "up"), (-1, "down")):
            q = g[g.call == sd][f"s{k}"].dropna(); r[f"{nm}_mean{k}"] = round(float(q.mean()), 4) if len(q) else None; r[f"{nm}_hit{k}"] = round(float((q > 0).mean() * 100), 1) if len(q) else None
    res["periods"][p] = r
for y_, g in calls.groupby("yr"):
    res["years"][int(y_)] = dict(n=int(len(g)), mean5=round(float(g.s5.mean()), 4), mean10=round(float(g.s10.mean()), 4), hit5=round(float((g.s5.dropna() > 0).mean() * 100), 1))
pp = res["periods"]
res["PASS"] = bool(all(pp[p]["n"] >= 100 for p in pp) and any(all(pp[p][f"beats{k}"] for p in pp) for k in (5, 10)))
res["audit_trigger"] = bool(any(pp[p]["hit5"] > 65 or pp[p]["mean5"] > 0.20 for p in pp))
# examples: two best and two worst 10-minute outcomes (one per year bucket), with the morning's bars
ex = calls.dropna(subset=["s10"]); ex = ex[(ex.s10.abs() < 0.4) & ~ex.date.str.startswith("2020-03")]          # ordinary mornings, not the crash
good, bad = ex[ex.s10 > 0.03], ex[ex.s10 < -0.03]; pick = []
for src in (good, bad):
    yrs = rng.choice(sorted(src.yr.unique()), 2, replace=False)
    for y_ in yrs:
        q = src[src.yr == y_]; pick.append(q.iloc[int(rng.integers(len(q)))])
pick = [type("R", (), dict(r_._asdict() if hasattr(r_, "_asdict") else r_.to_dict())) for r_ in pick]
for r_ in pick:
    g = X[(X.date == r_.date) & (X.m >= (570 if WIN == "open" else 915)) & (X.m <= (615 if WIN == "open" else 959))]
    res["examples"][f"{r_.date} {r_.m // 60}:{r_.m % 60:02d}"] = dict(date=r_.date, sig_m=int(r_.m), call=int(r_.call), s=[round(float(getattr(r_, f's{k}')), 3) for k in (1, 3, 5, 10)],
        bars=[dict(m=int(b.m), o=round(b.o, 2), h=round(b.h, 2), l=round(b.l, 2), c=round(b.c, 2), v=round(float(b.val), 1)) for b in g.itertuples()])
# spot check: one call's inputs printed beside the computed value
sc = calls.iloc[len(calls) // 2]; j = sc.name
res["spot_check"] = dict(date=sc.date, m=int(sc.m), closes=[round(float(x), 2) for x in c[j - 7:j + 1]], value=round(float(sc.val), 2), prev=round(float(X.val[j - 1]), 2), call=int(sc.call))
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({p: {k: v for k, v in r.items() if k.startswith(("n", "hit", "mean", "rand", "beats"))} for p, r in pp.items()}, indent=1))
print("years:", res["years"]); print("PASS:", res["PASS"], "| audit trigger:", res["audit_trigger"]); print("spot check:", res["spot_check"])
