"""Improving the dip signal with outside information: DIX, breadth, put-buying pressure, expiry week (PREREG_2026-11-26_dip-signal-outside-info_v1.md).
Laptop:  py -3.14 -I -X utf8 dip_signal_outside_v1.py <anatomy dir> <spy option parquet>"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd, pyarrow.parquet as pq

A, OPT = sys.argv[1:3]; OUT = os.path.join(A, "optB_out_v1", "dip_signal"); os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "dip_signal_outside.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, ac, base_k, TR, HMAX = (NS[k] for k in ("d", "ac", "base_k", "TR", "HMAX")); n = len(d)
ROWS = []
for i in range(n - 1):
    tg = next((t for t in ("A", "B", "C") if TR[t]["sig"][i]), None)
    if tg is None or d[i] < "1994-01-03":
        continue
    k = min(base_k(i, tg), i + HMAX, n - 1)
    if k <= i:
        continue
    ROWS.append(dict(date=d[i], tg=tg, ret=ac[k] / ac[i] - 1, month=d[i][:7]))
S = pd.DataFrame(ROWS); P(f"signal days 1994-2025: {len(S)} (A {int((S.tg == 'A').sum())}, B {int((S.tg == 'B').sum())}, C {int((S.tg == 'C').sum())}); mean share return {100 * S.ret.mean():+.2f}%")
HF = r"D:\0dte\market_data\hf_gemini"
dix = pd.read_csv(os.path.join(HF, "batch4", "squeezemetrics_dix_gex.csv")); dix["date"] = dix.date.astype(str).str[:10]; S["G1"] = S.date.map(dix.set_index("date").dix)
br = pd.read_csv(os.path.join(A, "optB_out_v1", "breadth_rsi2_2015_2023.csv")); S["G2"] = S.date.map(br.set_index("date").breadth)
fl = pq.read_table(os.path.join(HF, "options_flow_daily_pre20251103.parquet")).to_pandas(); fl = fl[fl.symbol == "SPY.csv.gz"].copy()
fl["date"] = pd.to_datetime(fl.ts, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"); fl["press"] = (fl.put_ask_volume - fl.put_bid_volume) / fl.put_volume
S["G3"] = S.date.map(fl.groupby("date").press.mean())
dt = pd.to_datetime(S.date); fri3 = dt.apply(lambda x: (x + pd.offsets.Week(weekday=4)) if x.weekday() != 4 else x)       # the Friday of that week
S["G4"] = ((fri3.dt.day >= 15) & (fri3.dt.day <= 21) & (fri3.dt.month == dt.dt.month)).astype(float)
GAUGES = {"G1 DIX": ("G1", "2018-12-31"), "G2 breadth": ("G2", "2019-12-31"), "G3 put-buying pressure": ("G3", "2019-12-31"), "G4 expiry week": ("G4", "2009-12-31")}
rng = np.random.default_rng(26); RES = {}; USEFUL = []
for nm, (col, split) in GAUGES.items():
    g = S.dropna(subset=[col]).copy(); h1 = g[g.date <= split]; h2 = g[g.date > split]
    if col == "G4":
        g["grp"] = np.where(g[col] > 0, "top", "bottom")
    else:
        lo, hi = h1[col].quantile(1 / 3), h1[col].quantile(2 / 3); g["grp"] = np.where(g[col] >= hi, "top", np.where(g[col] <= lo, "bottom", "mid"))
    def diff(x):
        t, b = x[x.grp == "top"].ret, x[x.grp == "bottom"].ret
        return (t.mean() - b.mean()) if len(t) and len(b) else np.nan
    a1, a2, ap = diff(g[g.date <= split]), diff(g[g.date > split]), diff(g)
    months = g.month.unique(); bs = []
    byM = {m: x for m, x in g.groupby("month")}
    for _ in range(5000):
        smp = pd.concat([byM[m] for m in rng.choice(months, len(months))]); bs.append(diff(smp))
    lo_, hi_ = np.nanpercentile(bs, [0.625, 99.375]); useful = bool(np.sign(a1) == np.sign(a2) and (lo_ > 0 or hi_ < 0))
    cnt = g.grp.value_counts().to_dict(); means = {k: round(100 * float(v.ret.mean()), 2) for k, v in g.groupby("grp")}
    RES[nm] = dict(n=int(len(g)), groups=cnt, mean_by_group=means, diff_h1=round(100 * a1, 2), diff_h2=round(100 * a2, 2), diff_all=round(100 * ap, 2),
                   interval9875=[round(100 * lo_, 2), round(100 * hi_, 2)], useful=useful)
    P(f"{nm:24s} n {len(g):4d} groups {cnt} | mean by group {means} | top-minus-bottom: first half {100 * a1:+.2f}, second half {100 * a2:+.2f}, all {100 * ap:+.2f} "
      f"(98.75% interval {100 * lo_:+.2f} .. {100 * hi_:+.2f}) -> USEFUL {useful}")
    if useful:
        USEFUL.append(nm)
P(f"\nUSEFUL GAUGES: {USEFUL if USEFUL else 'none'}")
S.to_csv(os.path.join(OUT, "dip_signal_days.csv"), index=False)
json.dump(dict(gauges=RES, useful=USEFUL), open(os.path.join(OUT, "dip_signal_outside_result.json"), "w"), indent=1); P("done")
