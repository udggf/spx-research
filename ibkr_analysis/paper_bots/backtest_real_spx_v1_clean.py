"""PREREG_2026-11-27_spx-v3-backtest-real-quotes_v1.md. LOCAL ONLY (owner's strategy). Same signal functions as the paper bots.
Needs: spx_quotes/<date>.parquet (from train2 ~/spxday/quotes), market_data/hf_spy_stock_1m_clean.parquet. py -3.14 -I -X utf8 backtest_real_spx_v1.py"""
import json, os, random, sys, urllib.request
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from spx_v3_bots import indicators, EXITS, MAX_DAY, WEEK_FLOOR  # noqa: E402
MD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "market_data"); QD = os.path.join(HERE, "spx_quotes")
T0, T1 = "2024-01-02", "2025-10-31"; HALF = {"2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}

# ---- SPY regular-hours bars
h = pd.read_parquet(os.path.join(MD, "hf_spy_stock_1m_clean.parquet")); ts = h.ts.dt.tz_convert("America/New_York")
X = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), m=ts.dt.hour * 60 + ts.dt.minute, open=h.open, high=h.high, low=h.low, close=h.close))
X = X[(X.date >= "2023-09-01") & (X.date <= T1) & (X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)


def bars(w):
    if w == 1:
        B = X.copy(); B["endm"] = B.m + 1
    else:
        g = X.assign(b=(X.m - 570) // w).groupby(["date", "b"])
        B = pd.DataFrame(dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), close=g.close.last())).reset_index()
        B["endm"] = np.minimum(570 + w * (B.b + 1), 960)
    B["key"] = B.date + " " + B.endm.astype(int).map(lambda z: f"{z // 60:02d}:{z % 60:02d}"); return B.reset_index(drop=True)


B1, B15, B60 = bars(1), bars(15), bars(60)
I1, I15, I60 = indicators(B1), indicators(B15), indicators(B60)


def sides(I, need_new0):
    up = (I["c"] > I["upper"]) & (I["rsi"] > 80) & ((I["new0"] > 80) if need_new0 else True)
    dn = (I["c"] < I["lower"]) & (I["rsi"] < 25) & ((I["new0"] < 20) if need_new0 else True)
    return np.where(up, -1, np.where(dn, 1, 0))


def rsis(I):
    return np.where(I["rsi"] > 80, -1, np.where(I["rsi"] < 25, 1, 0))


s15a, s15b, r15, r60, s1 = sides(I15, True), sides(I15, False), rsis(I15), rsis(I60), sides(I1, True)
k15 = B15.key.values; k60 = B60.key.values; k1 = B1.key.values
i60 = np.searchsorted(k60, k15, side="right") - 1                                 # last closed 1-hour bar at each 15-min bar end
i15 = np.searchsorted(k15, k1, side="right") - 1                                  # last closed 15-min bar at each 1-min bar end
EV = {b: [] for b in "ABCDR"}
for j in range(len(B15)):
    d, e = B15.date.iat[j], int(B15.endm.iat[j]); last = 750 if d in HALF else 930
    if not (T0 <= d <= T1 and 585 <= e <= last):
        continue
    a = s15a[j] if s15a[j] and i60[j] >= 0 and r60[i60[j]] == s15a[j] else 0
    for b, s in (("A", a), ("B", s15b[j]), ("C", a)):
        if s:
            EV[b].append((d, e, int(s)))
for j in np.nonzero(s1)[0]:
    d, e = B1.date.iat[j], int(B1.endm.iat[j]); last = 750 if d in HALF else 930
    if T0 <= d <= T1 and 585 <= e <= last and i15[j] >= 0 and r15[i15[j]] == s1[j]:
        EV["D"].append((d, e, int(s1[j])))
for d in sorted(X[(X.date >= T0) & (X.date <= T1)].date.unique()):
    rnd = random.Random(d); k = rnd.choice([1, 2]); last = 750 if d in HALF else 930
    for mm, sd in sorted((rnd.randint(585, last), rnd.choice([1, -1])) for _ in range(k)):
        EV["R"].append((d, mm, sd))
print({b: len(v) for b, v in EV.items()}, "signals before the book rules")

# ---- S&P 500 level = SPY x previous day's ^GSPC / SPY close ratio
p1, p2 = int(pd.Timestamp("2023-12-01", tz="UTC").timestamp()), int(pd.Timestamp("2025-11-05", tz="UTC").timestamp())
r = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC?period1={p1}&period2={p2}&interval=1d",
    headers={"User-Agent": "Mozilla/5.0 (research script)"}), timeout=60).read())["chart"]["result"][0]
G = pd.Series(r["indicators"]["quote"][0]["close"], index=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")).dropna()
SPYC = X.groupby("date").close.last(); RATIO = (G / SPYC.reindex(G.index)).dropna().shift(1)
PX = {d: pd.Series(g.close.values, index=g.m.values) for d, g in X.groupby("date")}

_qcache = {}


def quotes(d):
    if d not in _qcache:
        f = os.path.join(QD, f"{d}.parquet")
        if not os.path.exists(f):
            _qcache.clear(); _qcache[d] = None; return None
        q = pd.read_parquet(f)
        if not len(q):
            _qcache[d] = None; return None
        t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); q = q.assign(m=t.dt.hour * 60 + t.dt.minute).sort_values("ts_recv")
        q = q.groupby(["symbol", "m"]).tail(1); q = q[(q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]
        _qcache.clear(); _qcache[d] = {s: g.set_index("m")[["bid_px_00", "ask_px_00"]] for s, g in q.groupby("symbol")}
    return _qcache[d]


def run_trade(b, d, e, sd):
    Q = quotes(d); rt = RATIO.get(d); s = PX.get(d)
    if Q is None or rt is None or not np.isfinite(rt) or s is None or (e - 1) not in s.index:
        return None
    K = round(s[e - 1] * rt / 5) * 5; sym = f"SPXW  {d[2:4]}{d[5:7]}{d[8:10]}{'C' if sd > 0 else 'P'}{int(K * 1000):08d}"; q = Q.get(sym)
    if q is None:
        return None
    t0 = next((m for m in range(e, e + 3) if m in q.index), None)
    if t0 is None:
        return None
    a = q.ask_px_00.at[t0]; mid0 = (a + q.bid_px_00.at[t0]) / 2; tp, sl, hold = EXITS[b]; flat = 775 if d in HALF else 955; why = None
    for m in q.index[q.index > t0]:
        bid = q.bid_px_00.at[m]; rb = bid / a - 1
        if tp is not None and rb >= tp:
            why = "take"
        elif rb <= sl:
            why = "cut"
        elif m >= t0 + hold:
            why = "time"
        elif m >= flat:
            why = "close"
        if why:
            mid = (bid + q.ask_px_00.at[m]) / 2
            return dict(book=b, date=d, sig=e, side=sd, sym=sym.replace(" ", ""), entry_m=t0, exit_m=int(m), ask=a, bid_out=bid, why=why,
                        ret_bid=rb * 100, ret_mid=(mid / mid0 - 1) * 100, pnl=(bid - a) * 100)
    return None


TR = []
for b, evs in EV.items():
    busy_until = (None, -1); cnt = {}; lost = {}; closed = []
    for d, e, sd in sorted(evs):
        if busy_until[0] == d and e <= busy_until[1]:
            continue
        if cnt.get(d, 0) >= MAX_DAY or lost.get(d):
            continue
        wk = pd.Timestamp(d).to_period("W-SUN").start_time
        prior = sum(p for (w, p) in closed if wk - pd.Timedelta(weeks=4) <= w < wk); cur = sum(p for (w, p) in closed if w == wk)
        if cur < -(0.5 * prior if prior > 0 else WEEK_FLOOR):
            continue
        cnt[d] = cnt.get(d, 0) + 1; t = run_trade(b, d, e, sd)
        if t is None:
            continue
        TR.append(t); closed.append((wk, t["pnl"])); busy_until = (d, t["exit_m"]); lost[d] = lost.get(d) or t["pnl"] < 0
T = pd.DataFrame(TR); T.to_csv(os.path.join(HERE, "backtest_real_spx_v1_clean_trades.csv"), index=False)
T["per"] = np.where(T.date < "2025", "2024", "2025 Jan-Oct"); T["month"] = T.date.str[:7]
NAMES = {"A": "v3 as written", "B": "looser V1", "C": "v3 no take-profit", "D": "1-minute style", "R": "random control"}
print(f"\nREAL SPX same-day option quotes, {T.date.min()} to {T.date.max()}, 1 contract, ask in / bid out (mid in brackets)")
for b, g in T.groupby("book"):
    line = " | ".join(f"{p}: n {len(q)} win {(q.pnl > 0).mean() * 100:.0f}% {q.ret_bid.mean():+.1f}% ({q.ret_mid.mean():+.1f}%) ${q.pnl.sum():+,.0f}" for p, q in g.groupby("per"))
    print(f"{b} {NAMES[b]:18s} all: n {len(g)} win {(g.pnl > 0).mean() * 100:.0f}% {g.ret_bid.mean():+.1f}% ({g.ret_mid.mean():+.1f}%) ${g.pnl.sum():+,.0f}, "
          f"worst {g.ret_bid.min():.0f}%, months + {int((g.groupby('month').pnl.sum() > 0).sum())}/{g.month.nunique()} || {line}")
print("exit reasons:", T.groupby(["book", "why"]).size().unstack(fill_value=0).to_dict("index"))
