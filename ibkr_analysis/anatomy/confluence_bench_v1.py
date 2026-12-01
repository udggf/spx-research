"""Real-quote bench for model picks. TUNE = SPX same-day quotes 2024-01-02..2025-10-31; CONFIRM = SPY same-day quotes 2025-11-03..2026-10-30.
Rules: buy at the ask at the decision minute (first of e, e+1, e+2), exits checked each later minute at the bid (NaN bid = $0), max 2 trades a day,
no entry while in a trade, none after a losing trade that day. Usage: py -3.14 -X utf8 confluence_bench_v1.py <preds.parquet> tune|confirm"""
import os, sys, random, numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
import claude_spy0dte_quotes_v1 as Q
SPXQ = os.path.join(os.path.dirname(AN), "paper_bots", "spx_quotes")
PERIOD = {"tune": ("2024-01-02", "2025-10-31", "spx"), "confirm": ("2025-11-03", "2026-10-30", "spy")}
_c = {}


def day_quotes(d, src):
    if (d, src) in _c:
        return _c[(d, src)]
    _c.clear()
    if src == "spx":
        f = os.path.join(SPXQ, f"{d}.parquet")
        if not os.path.exists(f):
            _c[(d, src)] = None; return None
        q = pd.read_parquet(f)
        if not len(q):
            _c[(d, src)] = None; return None
        t = q.ts_recv.dt.tz_convert("America/New_York"); q = q.assign(minute=(t.dt.hour * 60 + t.dt.minute).astype(int), right=q.symbol.str[12], K=q.symbol.str[13:].astype(int) / 1000.0)
        q = q.sort_values("ts_recv").groupby(["right", "K", "minute"]).tail(1).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    else:
        q = Q.load_day(d)
        if q is None:
            _c[(d, src)] = None; return None
    _c[(d, src)] = {k: g.set_index("minute")[["bid", "ask"]] for k, g in q.groupby(["right", "K"])}
    return _c[(d, src)]


def atm(QQ, e, spot=None):
    best, bk = 1e18, None
    for (r, k), g in QQ.items():
        if r != "C" or (("P", k) not in QQ):
            continue
        t0 = next((m for m in (e, e + 1, e + 2) if m in g.index and m in QQ[("P", k)].index), None)
        if t0 is None:
            continue
        ca, cb = g.ask.at[t0], g.bid.at[t0]; pa, pb = QQ[("P", k)].ask.at[t0], QQ[("P", k)].bid.at[t0]
        if not (ca > 0 and pa > 0):
            continue
        dlt = abs((ca + np.nan_to_num(cb)) / 2 - (pa + np.nan_to_num(pb)) / 2)
        if dlt < best:
            best, bk = dlt, k
    return bk


def price(QQ, e, side, ex, mult):
    tp, sl, hold = ex; K = atm(QQ, e)
    if K is None:
        return None
    q = QQ[("C" if side > 0 else "P", K)]
    t0 = next((m for m in (e, e + 1, e + 2) if m in q.index and q.ask.at[m] > 0), None)
    if t0 is None:
        return None
    a = float(q.ask.at[t0]); b0 = float(np.nan_to_num(q.bid.at[t0])); mid0 = (a + b0) / 2
    for m in q.index[q.index > t0]:
        bid = float(np.nan_to_num(q.bid.at[m])); rb = bid / a - 1; why = None
        if tp is not None and rb >= tp: why = "take"
        elif rb <= sl: why = "cut"
        elif m >= t0 + hold: why = "time"
        elif m >= 955: why = "close"
        if why:
            ak = q.ask.at[m]; mid = (bid + float(ak)) / 2 if np.isfinite(ak) else bid
            return dict(exit_m=int(m), ret=rb * 100, ret_mid=(mid / mid0 - 1) * 100 if mid0 > 0 else np.nan, pnl=(bid - a) * 100 * mult, why=why, prem=a)
    return None


def run_book(cands, src, ex, max_day=2, stop_after_loss=True):
    """cands: DataFrame date, e, side (sorted). Returns trades DataFrame."""
    mult = 1 if src == "spx" else 10; out = []
    for d, g in cands.groupby("date", sort=True):
        QQ = day_quotes(d, src)
        if QQ is None:
            continue
        busy, n, lost = -1, 0, False
        for r in g.itertuples():
            if r.e <= busy or n >= max_day or lost:
                continue
            t = price(QQ, int(r.e), int(r.side), ex, mult)
            if t is None:
                continue
            n += 1; busy = t["exit_m"]; lost = stop_after_loss and t["pnl"] < 0; out.append(dict(date=d, e=int(r.e), side=int(r.side), **t))
    return pd.DataFrame(out)


def random_cands(dates, seed=0):
    rows = []
    for d in dates:
        rnd = random.Random(f"{d}-{seed}"); k = rnd.choice([1, 2])
        for mm, sd in sorted((rnd.randint(585, 930), rnd.choice([1, -1])) for _ in range(k)):
            rows.append((d, mm, sd))
    return pd.DataFrame(rows, columns=["date", "e", "side"])


def summ(T, rmean=None, split=None):
    if not len(T):
        return "no trades"
    r = np.sort(T.ret.values); wo3 = r[:-3].mean() if len(r) > 3 else float("nan")
    s = f"n {len(T):4d} days {T.date.nunique():3d} win {(T.ret > 0).mean() * 100:3.0f}% | mean {T.ret.mean():+5.1f}% (mid {T.ret_mid.mean():+5.1f}%)"
    if rmean is not None: s += f" | vs R {T.ret.mean() - rmean:+5.1f}"
    if split: s += f" | halves {T[T.date < split].ret.mean():+5.1f}% / {T[T.date >= split].ret.mean():+5.1f}%"
    s += f" | w/o best 3 {wo3:+5.1f}% | calls {T[T.side > 0].ret.mean():+5.1f}% (n {int((T.side > 0).sum())}) puts {T[T.side < 0].ret.mean():+5.1f}% (n {int((T.side < 0).sum())}) | ${T.pnl.sum():+,.0f}"
    return s


def picks(P, name, q, t0, t1, ref=("2023-01-01", "2023-12-31")):
    R = P[(P.date >= ref[0]) & (P.date <= ref[1])]; tc = R[f"p_call_{name}"].quantile(1 - q); tpv = R[f"p_put_{name}"].quantile(1 - q)
    X = P[(P.date >= t0) & (P.date <= t1)]; pc, pp = X[f"p_call_{name}"].values, X[f"p_put_{name}"].values
    sel = (pc >= tc) | (pp >= tpv); side = np.where((pc - tc) >= (pp - tpv), 1, -1)
    return pd.DataFrame(dict(date=X.date.values[sel], e=X.e.values[sel].astype(int), side=side[sel])).sort_values(["date", "e"])


if __name__ == "__main__":
    P = pd.read_parquet(sys.argv[1]); mode = sys.argv[2]; t0, t1, src = PERIOD[mode]; split = "2025-01-01" if mode == "tune" else "2026-05-01"
    dates = sorted(P[(P.date >= t0) & (P.date <= t1)].date.unique())
    EXITS = {"his +8/-11/15m": (0.08, -0.11, 15), "+15/-11/30m": (0.15, -0.11, 30), "run -15/60m": (None, -0.15, 60)}
    cfgs = [(n, q, x) for n in ("full",) for q in (0.05, 0.01, 0.002) for x in EXITS] if len(sys.argv) < 4 else [tuple(c.split("|")) for c in sys.argv[3:]]
    RB = {x: run_book(random_cands(dates), src, EXITS[x]) for x in EXITS}
    print(f"{mode.upper()} {t0}..{t1} ({src} quotes, {len(dates)} days)")
    for x in EXITS: print(f"  RANDOM            {x:16s} {summ(RB[x], split=split)}")
    for n, q, x in cfgs:
        T = run_book(picks(P, n, float(q), t0, t1), src, EXITS[x]); print(f"  {n:5s} top {float(q)*100:4.1f}%  {x:16s} {summ(T, RB[x].ret.mean(), split)}")
