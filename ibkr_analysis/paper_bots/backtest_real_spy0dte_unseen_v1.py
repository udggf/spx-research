"""PREREG_2026-12-01_bollinger-books-unseen-year_v1.md. LOCAL ONLY (owner's strategy). Signal functions imported from the paper bots (unread)."""
import os, random, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); AN = os.path.join(os.path.dirname(HERE), "anatomy"); sys.path.insert(0, HERE); sys.path.insert(0, AN)
from spx_v3_bots import indicators, EXITS, MAX_DAY, WEEK_FLOOR  # noqa: E402
import claude_spy0dte_quotes_v1 as Q  # noqa: E402
T0, T1 = "2025-11-03", "2026-10-30"; HALF = {"2025-11-28", "2025-12-24", "2026-07-02"}
S = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
X = S.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close"})[["date", "m", "open", "high", "low", "close"]]
X = X[(X.date >= "2025-06-01") & (X.date <= T1) & (X.m >= 570) & (X.m < 960)].sort_values(["date", "m"]).reset_index(drop=True)


def bars(w):
    if w == 1:
        B = X.copy(); B["endm"] = B.m + 1
    else:
        g = X.assign(b=(X.m - 570) // w).groupby(["date", "b"])
        B = pd.DataFrame(dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), close=g.close.last())).reset_index()
        B["endm"] = np.minimum(570 + w * (B.b + 1), 960)
    B["key"] = B.date + " " + B.endm.astype(int).map(lambda z: f"{z // 60:02d}:{z % 60:02d}")
    return B.reset_index(drop=True)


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
i60 = np.searchsorted(k60, k15, side="right") - 1
i15 = np.searchsorted(k15, k1, side="right") - 1
dr = X.groupby("date").agg(hi=("high", "max"), lo=("low", "min"))
avg20 = (dr.hi - dr.lo).rolling(20).mean().shift(1)
RUN = {d: pd.Series(np.maximum.accumulate(g.high.values) - np.minimum.accumulate(g.low.values), index=g.m.values) for d, g in X.groupby("date")}
EV = {b: [] for b in "ABCDREFGH"}
for j in range(len(B15)):
    d, e = B15.date.iat[j], int(B15.endm.iat[j]); last = 750 if d in HALF else 930
    if not (T0 <= d <= T1 and 585 <= e <= last):
        continue
    a = s15a[j] if s15a[j] and i60[j] >= 0 and r60[i60[j]] == s15a[j] else 0
    for b, s in (("A", a), ("B", s15b[j]), ("C", a)):
        if s:
            EV[b].append((d, e, int(s)))
seen_day = set()
for j in np.nonzero(s1)[0]:
    d, e = B1.date.iat[j], int(B1.endm.iat[j]); last = 750 if d in HALF else 930
    if T0 <= d <= T1 and 585 <= e <= last and i15[j] >= 0 and r15[i15[j]] == s1[j]:
        sd = int(s1[j]); EV["D"].append((d, e, sd))
        if sd > 0:
            EV["E"].append((d, e, sd))
        if d not in seen_day:
            EV["F"].append((d, e, sd)); seen_day.add(d)
        if 600 <= e <= 660:
            EV["G"].append((d, e, sd))
        a20 = avg20.get(d); rs = RUN[d].get(e - 1)
        if a20 is not None and np.isfinite(a20) and rs is not None and rs >= 0.8 * a20:
            EV["H"].append((d, e, sd))
for d in sorted(X[(X.date >= T0) & (X.date <= T1)].date.unique()):
    rnd = random.Random(d); k = rnd.choice([1, 2]); last = 750 if d in HALF else 930
    for mm, sd in sorted((rnd.randint(585, last), rnd.choice([1, -1])) for _ in range(k)):
        EV["R"].append((d, mm, sd))
print({b: len(v) for b, v in EV.items()}, "signals before the book rules")
PX = {d: pd.Series(g.close.values, index=g.m.values) for d, g in X.groupby("date")}
_qc = {}


def quotes(d):
    if d not in _qc:
        _qc.clear(); q = Q.load_day(d)
        _qc[d] = None if q is None else {k: g.set_index("minute")[["bid", "ask"]] for k, g in q.groupby(["right", "K"])}
    return _qc[d]


EX = dict(EXITS); EX.update({b: EXITS["D"] for b in "EFGH"})
MAXD = {b: MAX_DAY for b in "ABCDREFGH"}; MAXD["F"] = 1


def run_trade(b, d, e, sd):
    QQ = quotes(d); s = PX.get(d)
    if QQ is None or s is None or (e - 1) not in s.index:
        return None
    rt = "C" if sd > 0 else "P"; ks = sorted(k for (r, k) in QQ if r == rt)
    if not ks:
        return None
    K = min(ks, key=lambda k: abs(k - s[e - 1])); q = QQ[(rt, K)]
    t0 = next((m for m in range(e, e + 3) if m in q.index and q.ask.at[m] > 0), None)
    if t0 is None:
        return None
    a = float(q.ask.at[t0]); b0 = q.bid.at[t0]; b0 = float(b0) if np.isfinite(b0) else 0.0; mid0 = (a + b0) / 2
    tp, sl, hold = EX[b]; flat = 775 if d in HALF else 955
    for m in q.index[q.index > t0]:
        bid = q.bid.at[m]; bid = float(bid) if np.isfinite(bid) else 0.0; rb = bid / a - 1; why = None
        if tp is not None and rb >= tp:
            why = "take"
        elif rb <= sl:
            why = "cut"
        elif m >= t0 + hold:
            why = "time"
        elif m >= flat:
            why = "close"
        if why:
            ak = q.ask.at[m]; mid = (bid + float(ak)) / 2 if np.isfinite(ak) else bid
            return dict(book=b, date=d, sig=e, side=sd, entry_m=t0, exit_m=int(m), ask=a, bid_out=bid, why=why, ret_bid=rb * 100,
                        ret_mid=(mid / mid0 - 1) * 100 if mid0 > 0 else np.nan, pnl=(bid - a) * 100 * 10)
    return None


TR = []
for b, evs in EV.items():
    busy = (None, -1); cnt = {}; lost = {}; closed = []
    for d, e, sd in sorted(evs):
        if busy[0] == d and e <= busy[1]:
            continue
        if cnt.get(d, 0) >= MAXD[b] or lost.get(d):
            continue
        wk = pd.Timestamp(d).to_period("W-SUN").start_time
        prior = sum(p for (w, p) in closed if wk - pd.Timedelta(weeks=4) <= w < wk); cur = sum(p for (w, p) in closed if w == wk)
        if cur < -(0.5 * prior if prior > 0 else WEEK_FLOOR):
            continue
        cnt[d] = cnt.get(d, 0) + 1; t = run_trade(b, d, e, sd)
        if t is None:
            continue
        TR.append(t); closed.append((wk, t["pnl"])); busy = (d, t["exit_m"]); lost[d] = lost.get(d) or t["pnl"] < 0
T = pd.DataFrame(TR); T.to_csv(os.path.join(HERE, "backtest_real_spy0dte_unseen_v1_trades.csv"), index=False)
NAMES = {"A": "v3 as written", "B": "looser V1", "C": "v3 no take-profit", "D": "1-minute style", "R": "random control",
         "E": "D calls only", "F": "D first signal of day", "G": "D 10-11am only", "H": "D wide-range days"}
rmean = T[T.book == "R"].ret_bid.mean()
print(f"\nREAL SPY same-day option quotes, {T.date.min()} to {T.date.max()} ({T.date.nunique()} days with trades); ask in / bid out; $ per SPX-size contract")
for b in "ABCDEFGHR":
    g = T[T.book == b]
    if not len(g):
        print(b, NAMES[b], "no trades"); continue
    r = np.sort(g.ret_bid.values); h1, h2 = g[g.date < "2026-05-01"], g[g.date >= "2026-05-01"]
    wo3 = r[:-3].mean() if len(r) > 3 else float("nan")
    ok = g.ret_bid.mean() > 0 and g.ret_bid.mean() - rmean >= 5 and h1.ret_bid.mean() > 0 and h2.ret_bid.mean() > 0 and wo3 > 0
    print(f"{b} {NAMES[b]:22s} n {len(g):4d} win {(g.pnl > 0).mean() * 100:3.0f}% | mean {g.ret_bid.mean():+5.1f}% (mid {g.ret_mid.mean():+5.1f}%) | vs R {g.ret_bid.mean() - rmean:+5.1f} pts | "
          f"halves {h1.ret_bid.mean():+5.1f}% (n {len(h1)}) / {h2.ret_bid.mean():+5.1f}% (n {len(h2)}) | w/o best 3 {wo3:+5.1f}% | "
          f"calls {g[g.side > 0].ret_bid.mean():+5.1f}% (n {int((g.side > 0).sum())}) puts {g[g.side < 0].ret_bid.mean():+5.1f}% (n {int((g.side < 0).sum())}) | ${g.pnl.sum():+,.0f} | {'PASS' if ok else 'fail'}")
print("exit reasons:", T.groupby(["book", "why"]).size().unstack(fill_value=0).to_dict("index"))
