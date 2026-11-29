"""Layer 9 - journal & review on the owner's real trades (local only). Book methods (research\\books\\BOOKS_L9_journal_review.md,
BOOKS_L6 6.20): 9.2 scorecard (expectancy, profit factor = Omega(0), payoff, tail ratio, SQN-100 with the positive-skew guard),
9.4 PlayBook cells (market x session x VIX regime) with Benjamini-Hochberg FDR and the habit error codes, 9.5 probabilistic Sharpe
(RAW kurtosis) + minimum track record, 6.20 lower tabular CUSUM drift alarm (k 0.5, warn h 4, kill h 5) with a bootstrap check of
its false-alarm rate. R-multiples are not possible (no stop is recorded), so return on notional is used and said so.
python -I layer9_review.py [fills.jsonl]  -> layer9_review.html + layer9_review.txt"""
import os
import runpy
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm, skew, kurtosis, ttest_1samp

HERE = os.path.dirname(os.path.abspath(__file__))
real = sys.stdout; sys.stdout = open(os.devnull, "w", encoding="utf-8")
sys.argv = [os.path.join(HERE, "weekly_check.py")] + sys.argv[1:]
g = runpy.run_path(os.path.join(HERE, "weekly_check.py"), run_name="lib")
sys.stdout.close(); sys.stdout = real; sys.stdout.reconfigure(encoding="utf-8", errors="replace")
P = g["P"].copy(); FLAGS = g["FLAGS"]
P = P[~P.open_now].copy()
VIXF = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"
rng = np.random.default_rng(9)
out, html = [], []


def score(x):
    x = np.asarray(x, float); w, l = x[x > 0], x[x < 0]; n = len(x)
    pf = w.sum() / -l.sum() if len(l) else np.nan
    om = (np.clip(x, 0, None).sum() / np.clip(-x, 0, None).sum()) if len(l) else np.nan      # Omega(0)
    sqn = np.sqrt(min(n, 100)) * x.mean() / x.std(ddof=1) if n > 2 else np.nan
    tail = np.percentile(x, 95) / abs(np.percentile(x, 5)) if n > 10 else np.nan
    return dict(n=n, exp=x.mean(), win=100 * (x > 0).mean(), aw=w.mean() if len(w) else 0, al=l.mean() if len(l) else 0,
                payoff=(w.mean() / -l.mean()) if len(w) and len(l) else np.nan, pf=pf, omega=om, sqn=sqn, tail=tail)


# ---- 9.2 scorecard
S_all = score(P.pnl); assert np.isnan(S_all["pf"]) or abs(S_all["pf"] - S_all["omega"]) < 1e-9   # book identity: PF == Omega(0)
P["month"] = P.open_t.dt.strftime("%Y-%m")
rows = [("all", S_all)] + [(m, score(g_.pnl)) for m, g_ in P.groupby("month")]
weeks = sorted(P.week.unique())[-8:]; rows.insert(1, ("last 8 weeks", score(P[P.week.isin(weeks)].pnl)))
out.append("9.2 SCORECARD ($ per position; PF = Omega(0); SQN-100 pause signal only if SQN-100 < 2 AND Omega < 1.2)")
for k, s in rows:
    pause = "PAUSE SIGNAL" if (s["sqn"] < 2 and s["omega"] < 1.2) else ""
    out.append(f"  {k:12s} n {s['n']:4d} | expectancy {s['exp']:+8.0f} | win {s['win']:4.1f}% | avg win {s['aw']:+7.0f} / loss {s['al']:+7.0f} | "
               f"payoff {s['payoff']:.2f} | PF {s['pf']:.2f} | tail {s['tail']:.2f} | SQN-100 {s['sqn']:+.2f} {pause}")
# ---- 9.4 PlayBook cells with BH-FDR
vx = pd.read_csv(VIXF); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y")
vxs = vx.set_index("d").CLOSE.sort_index()
od = P.open_t.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
P["vix_prev"] = vxs.reindex(vxs.index.union(od.unique())).ffill().shift(1).reindex(od).values
P["vix_bin"] = pd.cut(P.vix_prev, [0, 15, 20, 25, 100], labels=["VIX<15", "15-20", "20-25", "VIX>25"])
hr = P.open_t.dt.hour; P["session"] = np.where((hr >= 8) & (hr < 18), "Asia hours", "US hours")
P["market"] = P.tk.astype(str)
cells = []
for keys, g_ in P.groupby(["market", "session", "vix_bin"], observed=True):
    if len(g_) >= 8:
        t, p = ttest_1samp(g_.pnl, 0.0)
        cells.append((" | ".join(map(str, keys)), len(g_), g_.pnl.mean(), 100 * (g_.pnl > 0).mean(), g_.pnl.sum(), p))
for f in FLAGS:
    g_ = P[P[f]]
    if len(g_) >= 8:
        t, p = ttest_1samp(g_.pnl, 0.0); cells.append((f"habit flag {f}", len(g_), g_.pnl.mean(), 100 * (g_.pnl > 0).mean(), g_.pnl.sum(), p))
C = pd.DataFrame(cells, columns=["cell", "n", "mean", "win", "total", "p"]).sort_values("p")
m = len(C); C["bh"] = [(i + 1) * 0.10 / m for i in range(m)]
sig = C.p <= C.bh; last = np.where(sig)[0].max() if sig.any() else -1
C["FDR10"] = [i <= last for i in range(m)]
out.append("\n9.4 PLAYBOOK CELLS (market x session x prior-day VIX, and habit flags; Benjamini-Hochberg at 10%: * = real, not chance)")
for r in C.sort_values("total").itertuples():
    out.append(f"  {'*' if r.FDR10 else ' '} {r.cell:40s} n {r.n:4d} | mean {r.mean:+7.0f} | win {r.win:4.1f}% | total {r.total:+9,.0f}")
# ---- 9.5 probabilistic Sharpe on daily P&L
d = P.groupby(P.close_t.dt.date).pnl.sum().values
sr = d.mean() / d.std(ddof=1); g3 = skew(d); g4 = kurtosis(d, fisher=False); n = len(d)
psr = norm.cdf((sr - 0) * np.sqrt(n - 1) / np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
mintrl = 1 + (1 - g3 * sr + (g4 - 1) / 4 * sr ** 2) * (norm.ppf(0.95) / sr) ** 2 if sr > 0 else np.inf
out.append(f"\n9.5 DAILY P&L: {n} days, Sharpe per day {sr:+.3f}, skew {g3:+.2f}, raw kurtosis {g4:.1f} | probabilistic Sharpe "
           f"P(true Sharpe > 0) = {100 * psr:.0f}% | days of record needed for 95% confidence: {'never (Sharpe <= 0)' if not np.isfinite(mintrl) else f'{mintrl:.0f}'}")
# ---- 6.20 CUSUM drift alarm on daily P&L (mu0 = 0: the goal is to stop losing; sigma0 = trailing 60-day sd)
x = pd.Series(d); sig0 = x.rolling(60, min_periods=20).std().shift(1).values
z = np.clip(x.values / sig0, -3.5, 3.5); S = 0.0; Ss = []
for zi in z:
    S = max(0.0, S - (zi if np.isfinite(zi) else 0.0) - 0.5); Ss.append(S)
Ss = np.array(Ss); dates = sorted(P.close_t.dt.date.unique())
alarm_w = [str(dates[i]) for i in range(1, len(Ss)) if Ss[i] >= 4 > Ss[i - 1]]; alarm_k = [str(dates[i]) for i in range(1, len(Ss)) if Ss[i] >= 5 > Ss[i - 1]]
# false-alarm check (book warning): resample de-meaned days in blocks, count warn alarms per 100 days
fa = []
for _ in range(300):
    idx = []; i = rng.integers(n)
    while len(idx) < n:
        idx.append(i); i = rng.integers(n) if rng.random() < 0.1 else (i + 1) % n
    y = d[idx] - d.mean(); zz = np.clip(y / y.std(ddof=1), -3.5, 3.5); S_ = 0.0; c = 0
    for zi in zz:
        S_new = max(0.0, S_ - zi - 0.5); c += S_new >= 4 > S_; S_ = 0.0 if S_new >= 4 else S_new
    fa.append(100 * c / n)
out.append(f"\n6.20 DRIFT ALARM (lower CUSUM, k 0.5): today S = {Ss[-1]:.2f} (warn at 4 = cut size 50%, kill at 5 = stop and review) | "
           f"warn alarms on {len(alarm_w)} days, kill on {len(alarm_k)}; latest warn {alarm_w[-1] if alarm_w else '-'} | "
           f"false-alarm check on break-even days: {np.mean(fa):.1f} warn alarms per 100 days")
txt = "\n".join(out); print(txt)
open(os.path.join(HERE, "layer9_review.txt"), "w", encoding="utf-8").write(txt)
page = ("<!doctype html><html><head><meta charset='utf-8'><title>Trading Review Scorecard</title><style>:root{color-scheme:light}"
        "body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;margin:0;padding:16px;max-width:1200px}"
        "pre{font-size:12px;background:#fff;border:1px solid #ddd;padding:12px;border-radius:6px;white-space:pre-wrap}</style></head><body>"
        "<h1 style='font-size:20px'>Weekly review - book scorecards (local only)</h1><pre>" + txt.replace("<", "&lt;") + "</pre></body></html>")
open(os.path.join(HERE, "layer9_review.html"), "w", encoding="utf-8").write(page)
