"""PREREG_2026-11-19_earnings-runup-broad.md: pre-earnings straddle run-up, 178-ticker universe. Train only by default
(E <= 2023-06-30); `--validation` runs E in 2023-07-01 .. 2023-12-28 (only after a train PASS). Read-only."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.compute as pc
import pyarrow.parquet as pq

VAL = "--validation" in sys.argv
RAW = Path(r"D:\0dte\market_data\hf_gemini\raw\options_1m"); OUT = Path(__file__).parent
SL, FEE = 0.02, 0.65
U = pd.read_csv("D:/0dte/mag7/data/universe_200.csv")
E_ = pd.read_csv("D:/0dte/mag7/data/earnings_broad.csv")
E_ = E_[(E_.kind == "earnings") & E_.timing.isin(["after_close", "before_open"]) & E_.ticker.isin(U.ticker)]

s = pd.read_parquet(Path(r"D:\0dte\two_tier\ml\spy_stock_to2023.parquet"), columns=["ts"])
dd = s.ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
nb = dd.value_counts(); days = sorted(nb[nb >= 200].index); pos = {d: i for i, d in enumerate(days)}


def prev_td(d, n=1):  # n-th trading day strictly before d (d need not be a trading day)
    i = np.searchsorted(days, d) - n
    return days[i] if i >= 0 else None


ev = []
for r in E_.itertuples():
    fd = r.filing_date
    E = (fd if fd in pos else prev_td(fd)) if r.timing == "after_close" else prev_td(fd)
    if E is None or E not in pos or pos[E] < 3:
        continue
    ev.append(dict(ticker=r.ticker, timing=r.timing, filing=fd, E=E, D=days[pos[E] - 3], Em1=days[pos[E] - 1]))
EV = pd.DataFrame(ev)
lo, hi = ("2023-07-01", "2023-12-28") if VAL else ("2016-01-01", "2023-06-30")
EV = EV[(EV.E >= lo) & (EV.E <= hi)]

rows, drops = [], {"no file": 0, "no expiry": 0, "no ATM pair": 0, "no exit": 0}
for t, g in EV.groupby("ticker"):
    files = sorted(RAW.glob(f"{t}_*.parquet"))
    if not files:
        drops["no file"] += len(g); continue
    need = set(g.D) | set(g.E) | set(g.Em1)
    parts = []
    for f in files:
        tb = pq.read_table(f, columns=["ts", "expiry", "right", "strike", "close"])
        um = pc.add(pc.multiply(pc.hour(tb["ts"]), 60), pc.minute(tb["ts"]))   # UTC minute: 15:00-15:44 ET = 19:00-19:44 (EDT) or 20:00-20:44 (EST)
        tb = tb.filter(pc.or_(pc.and_(pc.greater_equal(um, 1140), pc.less(um, 1185)), pc.and_(pc.greater_equal(um, 1200), pc.less(um, 1245))))
        x = tb.to_pandas(); x["et"] = pd.to_datetime(x.ts, utc=True).dt.tz_convert("America/New_York")
        x["d"] = x.et.dt.strftime("%Y-%m-%d"); x["m"] = x.et.dt.hour * 60 + x.et.dt.minute
        x = x[x.d.isin(need) & (x.m >= 900) & (x.m < 945)]
        if len(x):
            x["expiry"] = x.expiry.astype(str).str[:10]; parts.append(x[["d", "m", "expiry", "right", "strike", "close"]])
    if not parts:
        drops["no file"] += len(g); continue
    X = pd.concat(parts).sort_values("m")
    WIN = X[X.m >= 940].groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()       # 15:40-15:44
    LATE = X.groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()                  # 15:00-15:44
    exp_by_day = X.groupby("d").expiry.apply(lambda s: sorted(set(s))).to_dict()
    BYDE = {}
    for (d_, x_, k, r), v in WIN.items():
        BYDE.setdefault((d_, x_), {}).setdefault(k, {})[r] = v
    for e in g.itertuples():
        cands = [x for x in exp_by_day.get(e.D, []) if x > e.E and (pd.Timestamp(x) - pd.Timestamp(e.D)).days <= 14]
        if not cands:
            drops["no expiry"] += 1; continue
        ex = cands[0]
        ks = BYDE.get((e.D, ex), {})
        pairs = [(abs(v["C"] - v["P"]), k) for k, v in ks.items() if "C" in v and "P" in v]
        if not pairs:
            drops["no ATM pair"] += 1; continue
        K = min(pairs)[1]; c, p = ks[K]["C"], ks[K]["P"]
        xc = WIN.get((e.E, ex, K, "C"), LATE.get((e.E, ex, K, "C"))); xp = WIN.get((e.E, ex, K, "P"), LATE.get((e.E, ex, K, "P")))
        if xc is None or xp is None:
            drops["no exit"] += 1; continue
        mc, mp = LATE.get((e.Em1, ex, K, "C")), LATE.get((e.Em1, ex, K, "P"))
        cost = (c + SL) * 100 + FEE + (p + SL) * 100 + FEE
        proc = sum(((v - SL) * 100 - FEE) if v - SL >= 0.05 else 0.0 for v in (xc, xp))
        cost5 = c * 105 + FEE + p * 105 + FEE
        proc5 = sum((v * 95 - FEE) if v * 0.95 >= 0.05 else 0.0 for v in (xc, xp))
        rows.append(dict(ticker=t, E=e.E, D=e.D, timing=e.timing, expiry=ex, dte=(pd.Timestamp(ex) - pd.Timestamp(e.D)).days, K=K,
                         straddle=c + p, r=proc / cost - 1, r5=proc5 / cost5 - 1, gross=(xc + xp) / (c + p) - 1,
                         drop_Em1_to_E=(1 - (xc + xp) / (mc + mp)) if (mc is not None and mp is not None and mc + mp > 0) else np.nan))
R = pd.DataFrame(rows).sort_values("E").reset_index(drop=True)
R.to_parquet(OUT / ("runup_validation_events.parquet" if VAL else "runup_train_events.parquet"))


def cl_t(x, week):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(week)).sum().to_numpy(); G = len(s)
    return m, m / (np.sqrt((s * s).sum() * G / (G - 1)) / len(x))


wk = pd.to_datetime(R.E).dt.strftime("%G-%V")
m, t = cl_t(R.r, wk)
half = len(R) // 2; h1, h2 = R.r.iloc[:half].mean(), R.r.iloc[half:].mean()
ok = (m > 0 and t >= 2.0 and h1 > 0 and h2 > 0) if not VAL else (m > 0)
out = [f"{'VALIDATION' if VAL else 'TRAIN'} pre-earnings run-up (E-3 15:45 -> E 15:45, parity-ATM straddle, nearest expiry after E <= 14 d)",
       f"events used {len(R)} of {len(EV)} | drops {drops} | tickers {R.ticker.nunique()} | E {R.E.min()} .. {R.E.max()}",
       f"net (+-$0.02, $0.65): mean {m:+.2%} (t {t:+.2f}, clustered by week of E), median {R.r.median():+.2%}, SD {R.r.std():.1%}, win {np.mean(R.r > 0):.0%}",
       f"halves by date: {h1:+.2%} / {h2:+.2%} | gross mean {R.gross.mean():+.2%} | net at 5% slippage {R.r5.mean():+.2%}",
       f"-> {'PASS' if ok else 'FAIL'}", "Beside (not pass checks):"]
for name, sub in [("Mag 7", R[R.ticker.isin(U[U.mag7].ticker)]), ("50 most-traded", R[R.ticker.isin(U[U['rank'] <= 50].ticker)]),
                  ("after-close", R[R.timing == "after_close"]), ("before-open", R[R.timing == "before_open"])]:
    if len(sub) > 5:
        mm, tt = cl_t(sub.r, pd.to_datetime(sub.E).dt.strftime("%G-%V"))
        out.append(f"  {name}: n {len(sub)}, mean {mm:+.2%} (t {tt:+.2f}), median {sub.r.median():+.2%}")
out.append("  by year: " + "; ".join(f"{y} {v.r.mean():+.2%} n{len(v)}" for y, v in R.groupby(R.E.str[:4])))
out.append("  by days to expiry at entry: " + "; ".join(f"{b} {v.r.mean():+.2%} n{len(v)}" for b, v in R.groupby(pd.cut(R.dte, [0, 5, 8, 11, 14]), observed=True)))
bad = R[(R.timing == "after_close") & (R.drop_Em1_to_E > 0.25)]
out.append(f"  timing check: after-close events whose straddle already fell >25% from E-1 to E: {len(bad)}; mean without them {R.drop(bad.index).r.mean():+.2%}")
print("\n".join(out)); (OUT / ("runup_validation.log" if VAL else "runup_train.log")).write_text("\n".join(out) + "\n")
