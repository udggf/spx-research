r"""Layer 3 step 3c part 2 - Crabel contraction / expansion and early-entry / trend-day states (identification only, owner eye check).
Rules: research\books\BOOKS_L3_momentum_volume.md methods 3.41 and 3.42 (Crabel 1990); [s] = extraction's suggested number.
CONTRACTION (flag on the completed candle; Crabel uses it for the NEXT one), R = high - low:
  NR4 / NR7  narrowest range of the last 4 / 7 candles        ID  inside candle (high below and low above the previous one)
  IDNR4      inside candle that is also NR4                      2NR / 3NR  narrowest 2- / 3-candle span of the last 20 candles
  4NR / 8NR  narrowest 4-candle span in 30 / 8-candle span in 40
EXPANSION: WS4 / WS7 widest range of the last 4 / 7 candles (book: breakouts after these fail more often)
EARLY ENTRY (5-minute bars, decided at 09:40):
  EE1  first 5m range > average first-5m range of the last 10 days, open in the bottom 15% and close in the top 20% of that bar
       (bullish; mirror bearish) [s], and the second 5m bar moves on in the same direction by >= 0.75x the first body [s]
  EE2  first 5m range > the largest first-5m range of the last 20 days, open / close at opposite ends [s]
  EEF  early-entry failure: before 10:30 a 5m bar against the early entry with a range >= the first 5m bar's range that
       breaks the first bar's far end (low for a bullish entry)
LIVE TREND DAY (30-minute bars, from 10:30): TDu while no 30m bar has broken the previous 30m bar's low since 10:00 and a new
  high of the day was made within the last 60 minutes (TDd mirror) - Crabel p. 136.
python -I contraction_v1.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"5m": list(range(4, NM, 5)), "15m": list(range(14, NM, 15)), "30m": list(range(29, NM, 30)),
           "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}


def bars(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts]; c = G["close"][:, ends]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    return o, h, l, c


def contraction(h, l):
    R = h - l; n = len(R); Rs = pd.Series(R)
    F = {}
    F["NR4"] = R < Rs.rolling(3).min().shift(1).values
    F["NR7"] = R < Rs.rolling(6).min().shift(1).values
    F["ID"] = (h < np.r_[np.nan, h[:-1]]) & (l > np.r_[np.nan, l[:-1]])
    F["IDNR4"] = F["ID"] & F["NR4"]
    for k, look, name in ((2, 20, "2NR"), (3, 20, "3NR"), (4, 30, "4NR"), (8, 40, "8NR")):
        span = (pd.Series(h).rolling(k).max() - pd.Series(l).rolling(k).min()).values
        F[name] = span <= pd.Series(span).rolling(look).min().values           # narrowest k-candle span within the last `look`
    F["WS4"] = R > Rs.rolling(3).max().shift(1).values
    F["WS7"] = R > Rs.rolling(6).max().shift(1).values
    return {k: np.nan_to_num(v.astype(float)).astype(bool) for k, v in F.items()}


CODES = ["NR4", "NR7", "ID", "IDNR4", "2NR", "3NR", "4NR", "8NR", "WS4", "WS7"]
TF = {}
lines = ["STEP 3c part 2 - CRABEL STATES, SPY 2016-2023", "", "Contraction / expansion: share of candles flagged (average per year in brackets)"]
for tf in ("15m", "1h", "4h", "daily"):
    o, h, l, c = bars(tf); hf, lf = h.ravel(), l.ravel()
    F = contraction(hf, lf)
    TF[tf] = dict(o=o.ravel(), h=hf, l=lf, c=c.ravel(), F=F, day=np.repeat(np.arange(D), o.shape[1]))
    lines.append(f"  {tf:6s}: " + " | ".join(f"{k} {100 * F[k].mean():4.1f}% ({F[k].sum() / 8:.0f})" for k in CODES))
    lab = np.full(len(hf), "", dtype=object)
    for k in CODES:
        idx = np.where(F[k])[0]; lab[idx] = [x + ("|" if x else "") + k for x in lab[idx]]
    TF[tf]["lab"] = lab
    has = lab != ""
    pd.DataFrame({"date": DAYS[TF[tf]["day"][has]], "bar": np.tile(np.arange(o.shape[1]), D)[has], "states": lab[has]}).to_csv(
        os.path.join(OUT, f"crabel_states_{tf}.csv.gz"), index=False)

# ---------------- early entry and live trend day ----------------
o5, h5, l5, c5 = bars("5m"); R1 = h5[:, 0] - l5[:, 0]
avg10 = pd.Series(R1).rolling(10).mean().shift(1).values; max20 = pd.Series(R1).rolling(20).max().shift(1).values
ibs_open = (o5[:, 0] - l5[:, 0]) / np.where(R1 > 0, R1, np.nan); ibs_close = (c5[:, 0] - l5[:, 0]) / np.where(R1 > 0, R1, np.nan)
bull1 = (ibs_open <= 0.15) & (ibs_close >= 0.80); bear1 = (ibs_open >= 0.85) & (ibs_close <= 0.20)
body1 = np.abs(c5[:, 0] - o5[:, 0])
thrust_up = (c5[:, 1] - c5[:, 0]) >= 0.75 * body1; thrust_dn = (c5[:, 0] - c5[:, 1]) >= 0.75 * body1
EE2 = np.where((R1 > max20) & bull1, 1, np.where((R1 > max20) & bear1, -1, 0))
EE1 = np.where((R1 > avg10) & bull1 & thrust_up, 1, np.where((R1 > avg10) & bear1 & thrust_dn, -1, 0))
EE1[EE2 != 0] = 0
ee = np.where(EE2 != 0, EE2, EE1); ee_type = np.where(EE2 != 0, "EE2", np.where(EE1 != 0, "EE1", ""))
eef = np.full(D, -1)
for i in np.where(ee != 0)[0]:
    for k in range(2, 12):                                           # 5m bars from 09:40 to 10:30
        r = h5[i, k] - l5[i, k]; against = (c5[i, k] < o5[i, k]) if ee[i] > 0 else (c5[i, k] > o5[i, k])
        brk = l5[i, k] < l5[i, 0] if ee[i] > 0 else h5[i, k] > h5[i, 0]
        if against and r >= R1[i] and brk:
            eef[i] = k; break
o30, h30, l30, c30 = bars("30m")
TDu = np.zeros(h30.shape, bool); TDd = np.zeros(h30.shape, bool)
for i in range(D):
    for k in range(2, 13):                                            # 30m bar ending 10:30 .. 16:00 (k = 1 is 10:00-10:30... index 1)
        seg_l, seg_h = l30[i, 1:k + 1], h30[i, 1:k + 1]
        no_low_break = np.all(seg_l[1:] >= seg_l[:-1]); no_high_break = np.all(seg_h[1:] <= seg_h[:-1])
        hod = np.maximum.accumulate(np.r_[h30[i, 0], h30[i, 1:k + 1]]); lod = np.minimum.accumulate(np.r_[l30[i, 0], l30[i, 1:k + 1]])
        new_high_recent = (hod[-1] > hod[-3]) if len(hod) >= 3 else True
        new_low_recent = (lod[-1] < lod[-3]) if len(lod) >= 3 else True
        TDu[i, k] = no_low_break and new_high_recent; TDd[i, k] = no_high_break and new_low_recent
day_range = G["high"].max(1) - G["low"].min(1); fh_range = G["high"][:, :60].max(1) - G["low"][:, :60].min(1)
ok = np.arange(D) >= 20
lines += ["", "Early entry (decided at 09:40) - share of days:",
          f"  EE1 {100 * (ee_type[ok] == 'EE1').mean():.1f}% | EE2 {100 * (ee_type[ok] == 'EE2').mean():.1f}% | any early entry {100 * (ee[ok] != 0).mean():.1f}% "
          f"(book: ~10%) | early-entry failures (of early-entry days) {100 * (eef[ok & (ee != 0)] >= 0).mean():.0f}%",
          "Live trend-day state still on at 15:00 (30m bar ending 15:00): "
          f"up {100 * TDu[ok, 10].mean():.1f}% of days, down {100 * TDd[ok, 10].mean():.1f}%",
          f"First hour = 100% of the day's range (book: non-trend day): {100 * (fh_range[ok] >= day_range[ok] - 1e-9).mean():.1f}% of days"]
pd.DataFrame({"date": DAYS, "early_entry": ee_type, "direction": ee, "ee_failure_5m_bar": eef,
              "trend_day_up_at_1500": TDu[:, 10], "trend_day_down_at_1500": TDd[:, 10]}).to_csv(os.path.join(OUT, "crabel_early_entry_days.csv.gz"), index=False)
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "crabel_counts.txt"), "w", encoding="utf-8").write(txt)

# ---------------- charts ----------------
CC = {"NR4": "#1565c0", "NR7": "#0d47a1", "ID": "#5e35b1", "IDNR4": "#311b92", "2NR": "#00838f", "3NR": "#006064", "4NR": "#2e7d32",
      "8NR": "#1b5e20", "WS4": "#ef6c00", "WS7": "#d84315"}


def candles(s, X, Y, o, h, l, c, xw):
    for j in range(len(o)):
        cc = "#26a69a" if c[j] >= o[j] else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')


def chart_states(tf, d_lo, d_hi, title):
    T = TF[tf]; idx = np.where((T["day"] >= d_lo) & (T["day"] <= d_hi))[0]; n = len(idx)
    W, Hh, top, pbot = 1180, 360, 26, 300
    o, h, l, c, lab, day = (T[k][idx] for k in ("o", "h", "l", "c", "lab", "day"))
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.06; pmin -= pad; pmax += pad
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw; Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for j in range(1, n):
        if tf != "daily" and day[j] != day[j - 1]:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{Hh - 30}" stroke="#ccc" stroke-dasharray="3,3"/>')
    candles(s, X, Y, o, h, l, c, xw)
    fs = 8 if xw >= 7 else 6
    for j in range(n):
        if lab[j]:
            for r, k in enumerate(lab[j].split("|")):
                s.append(f'<text x="{X(j):.1f}" y="{pbot + 10 + r * (fs + 1):.1f}" font-size="{fs}" text-anchor="middle" fill="{CC[k]}" font-weight="700">{k}</text>')
    s.append("</svg>")
    return "\n".join(s)


def chart_open(i, title):
    W, Hh, top, pbot = 1180, 330, 26, 300
    o, h, l, c = o5[i], h5[i], l5[i], c5[i]; n = len(o)
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.06; pmin -= pad; pmax += pad
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw; Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>',
         f'<rect x="{X(0) - xw / 2:.1f}" y="{top}" width="{2 * xw:.1f}" height="{pbot - top}" fill="#fff8e1"/>']
    candles(s, X, Y, o, h, l, c, xw)
    if eef[i] >= 0:
        s.append(f'<text x="{X(eef[i]):.1f}" y="{Y(l[eef[i]]) + 12:.1f}" font-size="10" text-anchor="middle" fill="#b71c1c" font-weight="700">EEF</text>')
    for k in range(2, 13):
        xk = X((k + 1) * 6 - 1)
        if TDu[i, k]:
            s.append(f'<text x="{xk:.1f}" y="{pbot + 14}" font-size="9" text-anchor="middle" fill="#1b5e20" font-weight="700">TDu</text>')
        if TDd[i, k]:
            s.append(f'<text x="{xk:.1f}" y="{pbot + 24}" font-size="9" text-anchor="middle" fill="#b71c1c" font-weight="700">TDd</text>')
    s.append("</svg>")
    return "\n".join(s)


SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Crabel States Check</title><style>:root{color-scheme:light}body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}"
        "p{font-size:14px;line-height:1.5}pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto;white-space:pre-wrap}</style></head><body>",
        "<h1>Step 3c part 2 - Crabel: quiet candles, wide candles, early entry and trend days</h1>",
        "<p>Codes under the candles: <b style='color:#1565c0'>blue / purple / teal / green = contraction</b> (quiet: NR4, NR7, inside candle ID, IDNR4, "
        "narrowest 2/3/4/8-candle spans 2NR 3NR 4NR 8NR) and <b style='color:#ef6c00'>orange = expansion</b> (WS4, WS7 widest of 4 / 7). "
        "Each code is on the candle that completed the state; Crabel uses it for the NEXT candle or day. The second half shows 5-minute "
        "charts of example opening types: the first two 5-minute candles are shaded; EEF = early-entry failure; TDu / TDd under the "
        "30-minute marks = the live trend-day rule still holding (up / down) at that time.</p>",
        "<pre>" + __doc__.split("python -I")[0].replace("<", "&lt;") + "</pre><pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Contraction / expansion, snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 120), ("4h", 40), ("1h", 12), ("15m", 4)):
        html.append(f"<h3>{tf}</h3>" + chart_states(tf, max(45, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("<h2>Opening types on 5-minute charts (examples from 2023)</h2>")
y23 = np.where(YEAR == "2023")[0]
picks = [("EE1 bullish", [i for i in y23 if ee_type[i] == "EE1" and ee[i] > 0 and eef[i] < 0]),
         ("EE1 bearish", [i for i in y23 if ee_type[i] == "EE1" and ee[i] < 0 and eef[i] < 0]),
         ("EE2", [i for i in y23 if ee_type[i] == "EE2"]),
         ("early entry that FAILED (EEF)", [i for i in y23 if ee[i] != 0 and eef[i] >= 0]),
         ("no early entry (sluggish open)", [i for i in y23 if ee[i] == 0 and i % 7 == 0])]
for name, lst in picks:
    for i in lst[:2]:
        html.append(f"<h3>{DAYS[i]} - {name}</h3>" + chart_open(i, f"5m bars {DAYS[i]} ({name})"))
html.append("</body></html>")
open(os.path.join(OUT, "crabel_charts.html"), "w", encoding="utf-8").write("\n".join(html))
print("written crabel_charts.html")
