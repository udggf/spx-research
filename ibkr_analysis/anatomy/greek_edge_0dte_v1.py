"""Full Greek check, Part 1: same-day SPY options 2016-2023 - implied volatility, delta-hedged straddle (gamma vs theta), Greek / state
features, ridge model fitted on 2016-19 and read on 2020-23 (PREREG_2026-11-26_greek-edge-0dte_v1.md). Laptop.
py -3.14 -I -X utf8 greek_edge_0dte_v1.py <rev0_mm dir> <out dir>"""
import json, math, os, sys
import numpy as np, pandas as pd
from math import erf

MM, OUT = sys.argv[1:3]; sys.path.insert(0, MM); os.makedirs(OUT, exist_ok=True)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); OPTD = f"{MM}/in/opra_0dte"; NS = 392; CO = 0.007; TOL = 2; YR = 252 * 390
LOG = open(os.path.join(OUT, "greek_edge_0dte.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


HF = r"D:\0dte\market_data\hf_gemini"
vx = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); vx["date"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); VIX = vx.set_index("date").CLOSE
v9 = pd.read_csv(os.path.join(HF, "cboe_vix9d_daily_pre20251103.csv")); v9["date"] = pd.to_datetime(v9.DATE).dt.strftime("%Y-%m-%d"); VIX9 = v9.set_index("date").CLOSE
gx = pd.read_csv(os.path.join(HF, "batch4", "squeezemetrics_dix_gex.csv")); gx["date"] = gx.date.astype(str).str[:10]; gx = gx.set_index("date").gex
GEXZ = ((gx - gx.rolling(252, min_periods=120).mean()) / gx.rolling(252, min_periods=120).std())
FOMC = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14 2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01
2017-12-13 2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19 2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30
2019-12-11 2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16 2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14 2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DAYS = [str(x) for x in PAN.DAYS]


def Ncdf(x):
    return 0.5 * (1 + np.vectorize(erf)(np.asarray(x, float) / math.sqrt(2)))


def npdf(x):
    return np.exp(-0.5 * x * x) / math.sqrt(2 * math.pi)


def bs(S, K, T, sig, kind):
    """kind: 'C', 'P', 'S' (straddle); rate 0"""
    v = sig * np.sqrt(T); d1 = (np.log(S / K) + 0.5 * sig * sig * T) / v; d2 = d1 - v
    c = S * Ncdf(d1) - K * Ncdf(d2); p = c - S + K
    return {"C": c, "P": p, "S": c + p}[kind]


def implied(price, S, K, T, kind):
    lo, hi = 0.005, 5.0
    if not (np.isfinite(price) and price > 0 and T > 0):
        return np.nan
    if bs(S, K, T, lo, kind) > price or bs(S, K, T, hi, kind) < price:
        return np.nan
    for _ in range(60):
        m = 0.5 * (lo + hi)
        if bs(S, K, T, m, kind) > price:
            hi = m
        else:
            lo = m
    return 0.5 * (lo + hi)


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = q["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000); o = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan); arr[typ[ok], ki, si[ok]] = q[col].values[ok].astype(float); o[nm] = arr
    b, a = o["B"], o["A"]; o["V"] = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a)
    return o


def at(Q, legs, s0):
    for s in range(s0, min(s0 + TOL, NS - 1) + 1):
        if all(Q["V"][t, k, s] for t, k in legs):
            return s, [(float(Q["B"][t, k, s]), float(Q["A"][t, k, s])) for t, k in legs]
    return None, None


st = lambda hm: int(hm[:2]) * 60 + int(hm[3:]) - 570
STAMPS = ["10:00", "12:00", "14:00", "15:00"]; EXIT = st("15:55"); ROWS = []
for i, date in enumerate(DAYS):
    if i == 0:
        continue
    Q = load_day(date)
    if Q is None:
        continue
    K_ = Q["K"]; Sd = GC[i]; prev = GC[i - 1]; lr = np.diff(np.log(Sd)); lrp = np.diff(np.log(prev))
    pd_ = DAYS[i - 1]; vixp, vix9p = VIX.get(pd_, np.nan), VIX9.get(pd_, np.nan); vixpp = VIX.get(DAYS[i - 2], np.nan) if i >= 2 else np.nan
    s0 = st("09:45"); S0 = float(Sd[s0 - 1]); k0 = int(np.argmin(np.abs(K_ - S0))); _, q0 = at(Q, [(0, k0), (1, k0)], s0)
    iv0 = implied(sum((b + a) / 2 for b, a in q0), S0, float(K_[k0]), (390 - s0) / YR, "S") if q0 else np.nan
    for hm in STAMPS:
        t = st(hm); S = float(Sd[t - 1]); ka = int(np.argmin(np.abs(K_ - S))); K = float(K_[ka]); T = (390 - t) / YR
        se, qe = at(Q, [(0, ka), (1, ka)], t)
        if qe is None:
            continue
        mid = sum((b + a) / 2 for b, a in qe); iv = implied(mid, S, K, (390 - se) / YR, "S")
        if not np.isfinite(iv):
            continue
        sx, qx = at(Q, [(0, ka), (1, ka)], EXIT)
        if qx is None:
            continue
        midx = sum((b + a) / 2 for b, a in qx)
        # delta-hedged at the entry volatility, every minute from stamp se to the exit stamp sx
        m = np.arange(se, sx); Sm = Sd[m - 1]; Tm = (390 - m) / YR; v = iv * np.sqrt(Tm); d1 = (np.log(Sm / K) + 0.5 * iv * iv * Tm) / v
        dlt = 2 * Ncdf(d1) - 1; gam = 2 * npdf(d1) / (Sm * v); dS = Sd[m] - Sm
        hedge = float(np.sum(-dlt * dS)); y1 = (midx - mid + hedge) / mid
        gain = float(np.sum(0.5 * gam * dS ** 2)); theta_paid = float(bs(S, K, (390 - se) / YR, iv, "S") - bs(float(Sd[sx - 1]), K, (390 - sx) / YR, iv, "S") + np.sum(dlt * dS))
        row = dict(date=date, year=date[:4], stamp=hm, S=S, K=K, iv=iv, mid=mid, y1=y1, gamma_gain_pct=gain / mid, decay_paid_pct=theta_paid / mid,
                   vega_pct=float(S * npdf(d1[0]) * math.sqrt(T) * 0.01 / mid) if len(d1) else np.nan)
        # Y2: long straddle crossed, one minute later, sold at the 15:55 bids
        s2, q2 = at(Q, [(0, ka), (1, ka)], t + 1)
        if q2 is not None:
            paid = q2[0][1] + q2[1][1]; row["y2"] = (qx[0][0] + qx[1][0] - paid - 4 * CO) / paid
        # Y3: short $2 iron butterfly crossed
        if ka - 2 >= 0 and ka + 2 < len(K_) and K_[ka + 2] - K - 2 == 0 and K - K_[ka - 2] - 2 == 0:
            legs = [(0, ka), (1, ka), (0, ka + 2), (1, ka - 2)]; _, f0 = at(Q, legs, t + 1); _, f1 = at(Q, legs, EXIT)
            if f0 is not None and f1 is not None:
                cr = f0[0][0] + f0[1][0] - f0[2][1] - f0[3][1]; cost = min(max(f1[0][1] + f1[1][1] - f1[2][0] - f1[3][0], 0.0), 2.0)
                if 2 - cr > 0:
                    row["y3"] = (cr - cost - 8 * CO) / (2 - cr)
        # features known at t
        r30 = lr[max(t - 31, 0):t - 1]; rday = lr[:t - 1]; rv30 = np.std(r30) * math.sqrt(YR); rvd = np.std(rday) * math.sqrt(YR); rvp = np.std(lrp) * math.sqrt(YR)
        _, qs = at(Q, [(1, ka - 2), (0, ka + 2)], t) if (ka - 2 >= 0 and ka + 2 < len(K_)) else (None, None)
        skew = np.nan
        if qs is not None:
            ivp = implied((qs[0][0] + qs[0][1]) / 2, S, float(K_[ka - 2]), T, "P"); ivc = implied((qs[1][0] + qs[1][1]) / 2, S, float(K_[ka + 2]), T, "C"); skew = (ivp - ivc) / iv
        impl_move = iv0 * S0 * math.sqrt(max(t - s0, 1) / YR) if np.isfinite(iv0) else np.nan
        row.update(f_iv=iv, f_iv_vix=iv / (vixp / 100), f_iv_vix9=iv / (vix9p / 100), f_iv_rv30=iv / rv30 if rv30 > 0 else np.nan, f_iv_rvday=iv / rvd if rvd > 0 else np.nan,
                   f_iv_rvprev=iv / rvp if rvp > 0 else np.nan, f_skew=skew, f_move_ratio=abs(S - S0) / impl_move if impl_move and np.isfinite(impl_move) else np.nan,
                   f_iv_chg=iv / iv0 - 1 if np.isfinite(iv0) else np.nan, f_gexz=GEXZ.get(pd_, np.nan), f_vix_chg=vixp / vixpp - 1 if np.isfinite(vixpp) else np.nan,
                   f_fomc=float(date in FOMC), f_mon=float(pd.Timestamp(date).dayofweek == 0), f_fri=float(pd.Timestamp(date).dayofweek == 4),
                   f_t12=float(hm == "12:00"), f_t14=float(hm == "14:00"), f_t15=float(hm == "15:00"))
        ROWS.append(row)
    if i % 200 == 0:
        P(f"... {date}: {len(ROWS)} rows")
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "greek_edge_0dte_rows.csv.gz"), index=False, compression="gzip"); P(f"rows {len(T)} on {T.date.nunique()} days"); P("done")
