"""Layer 5 - owner's rule with real 0DTE options, 2022-2023 only. PREREG_2026-11-22_layer5-options-owner-v1.md.
Owner's rule is confidential and stays local.  python -I layer5_options_owner_v1.py <panel parquet> <options-target parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[3]; G = P.G
B = P.bars("15m"); H = P.bars("1h")
c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c)
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
rsi = (100 * up / (up + dn)).values
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
SIG = [(k, 1) for k in np.where(bull)[0]] + [(k, -1) for k in np.where(bear)[0]]
SIG = [(k, d) for k, d in SIG if B["endm"][k] < 389]

cols = ["d", "m", "a0_0d_call_5m", "a1_0d_put_5m", "a2_0d_call_20m", "a3_0d_put_20m", "a4_0d_call_60m", "a5_0d_put_60m"]
T = pq.read_table(sys.argv[2], columns=cols).to_pandas(); T["d"] = T["d"].astype(str).str[:10]
T = T[(T.d >= "2022-01-01") & (T.d <= "2023-12-31")]                       # 2024-25 locked: dropped immediately
T = T.set_index(["d", "m"])
Cm = G["close"]; rows = []
for k, d in SIG:
    i = B["day"][k]; e = B["endm"][k]; day = P.DAYS[i]
    if not ("2022" <= day[:4] <= "2023"):
        continue
    key = (day, 570 + e)
    if key not in T.index:
        continue
    r = T.loc[key]
    o5, o20, o60 = (r.a0_0d_call_5m, r.a2_0d_call_20m, r.a4_0d_call_60m) if d > 0 else (r.a1_0d_put_5m, r.a3_0d_put_20m, r.a5_0d_put_60m)
    p0 = Cm[i, min(e + 1, 389)]
    sh = {hz: d * (Cm[i, min(e + 1 + hz, 389)] - p0) * 50 - 50 * 2 * 0.0045 for hz in (5, 20, 30, 60)}
    rows.append(dict(day=day, yr=day[:4], d=d, o5=o5 / 10, o20=o20 / 10, o60=o60 / 10, **{f"s{hz}": v for hz, v in sh.items()}))
R = pd.DataFrame(rows)
lines = ["LAYER 5 - OWNER'S RULE WITH REAL SPY 0DTE OPTIONS, 2022-2023 ONLY ($ per contract after the build's $2.32 costs; shares = 50 shares)",
         f"signals 2022-23 in the panel: {sum(1 for k, d in SIG if '2022' <= P.DAYS[B['day'][k]][:4] <= '2023')} | with an option value: "
         f"{int(R.o5.notna().sum())} (5m), {int(R.o20.notna().sum())} (20m), {int(R.o60.notna().sum())} (60m) | calls {int((R.d > 0).sum())}, puts {int((R.d < 0).sum())}", ""]


def st(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-12) * np.sqrt(len(x)) if len(x) > 2 else np.nan, len(x), 100 * (x > 0).mean() if len(x) else np.nan)


for col, name, scol in (("o5", "option 5 min", "s5"), ("o20", "option 20 min (+25% / -20%)", "s20"), ("o60", "option 60 min (+50% / -25%)", "s60")):
    m = R[col].notna(); a = st(R.loc[m, col]); b = st(R.loc[m, scol]); x = st(R.loc[m, col] - 2.0)
    yrs = {y: st(R.loc[m & (R.yr == y), col])[0] for y in ("2022", "2023")}
    ok = a[0] > 0 and a[1] >= 2 and all(v > 0 for v in yrs.values()) and a[0] > b[0]
    lines.append(f"{name}: n {a[2]} | mean ${a[0]:+.2f} per contract (t {a[1]:+.2f}, win {a[3]:.0f}%) | 2022 ${yrs['2022']:+.2f}, 2023 ${yrs['2023']:+.2f} | "
                 f"with $2 more spread ${x[0]:+.2f} | same signals, 50 shares: ${b[0]:+.2f} (t {b[1]:+.2f}) -> {'PASS' if ok else 'FAIL'}")
b30 = st(R.s30); lines.append(f"[info] 50 shares, 30-min exit (owner's best), all {b30[2]} signals: ${b30[0]:+.2f} (t {b30[1]:+.2f}, win {b30[3]:.0f}%)")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer5_options_owner_v1_report.txt"), "w", encoding="utf-8").write(txt)
