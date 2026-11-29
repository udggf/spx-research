r"""Layer 3 step 3d - momentum strength, price-only vs volume-weighted (identification only, owner eye check).
Book formulas: research\books\BOOKS_L3_momentum_volume.md 3.5 (MA alignment, Kakushadze), 3.34 (MFI-14), 3.35 (VWMA, VW-MACD, TTI,
Dormeier), 3.36 (VPCI), 3.23 / 3.25 (anchored VWAP control, 3-timeframe alignment, Shannon). Only exact book formulas are drawn;
anything needing a number the book does not give is on the manual review list.
Strips (one row per reading; green = bullish state, red = bearish, blank = neither):
   1 MA 3/10/21 aligned          2 MA 10 vs 30                3 close vs VWMA(20)          4 VWMA(5) vs VWMA(20)
   5 MACD 12/26/9 histogram      6 VW-MACD 12/26/9 histogram   7 TTI spread (VM^2-weighted)  8 VPCI(5,20) sign
   9 VPCI vs its signal VPCIs   10 MFI-14 > 80 / < 20 (book: trend FUEL, not a fade)
  11 session VWAP control (OHLC/4; rising & price above = buyers, falling & below = sellers; intraday only)
  12 AVWAP from the last confirmed Layer 1 swing low / high: buyers in control if the swing-low AVWAP is rising and price is
     above it, sellers if the swing-high AVWAP is falling and price is below it
  13 Shannon daily stage: close > 50-day SMA, SMA rising, Layer 1 daily up = stage 2 (mirror = stage 4)
  14 Shannon intermediate: 1,950-minute SMA (130 x 15m bars) rising / falling
  Marker VB = VPCI V-bottom (VPCI dips below its 25-bar 2-SD lower band and closes back above it).
python -I momentum_v1.py <spy_1m_2016_2023.parquet> <out dir>"""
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
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
TF_ENDS = {"15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389], "4h": [239, 389], "daily": [389]}
N_OF = {"15m": 5, "1h": 4, "4h": 3, "daily": 3}
ROWS = ["1 MA 3/10/21 aligned", "2 MA 10 vs 30", "3 close vs VWMA 20", "4 VWMA 5 vs 20", "5 MACD histogram", "6 VW-MACD histogram",
        "7 TTI spread", "8 VPCI sign", "9 VPCI vs signal", "10 MFI-14 >80 / <20", "11 session VWAP control", "12 swing AVWAP control",
        "13 Shannon daily stage", "14 1,950-min SMA direction"]


def swing_state(h, l, c, N):
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, i, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, i, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    lastL, lastH = np.full(n, -1), np.full(n, -1)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            if piv[j][2] == "H":
                Hs.append(piv[j][3]); lh = piv[j][1]
            else:
                Ls.append(piv[j][3]); ll = piv[j][1]
            j += 1
        lastH[t] = lh if Hs else -1; lastL[t] = ll if Ls else -1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return st, lastL, lastH


S = lambda x, n: pd.Series(x).rolling(n).mean().values
E = lambda x, n: pd.Series(x).ewm(span=n, adjust=False).mean().values
VW = lambda x, v, n: pd.Series(x * v).rolling(n).sum().values / pd.Series(v).rolling(n).sum().values
sgn = lambda a, b: np.where(a > b, 1, np.where(a < b, -1, 0))


def readings(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1).ravel()
    n = len(c); day = np.repeat(np.arange(D), nb)
    R = {}
    m3, m10, m21, m30 = S(c, 3), S(c, 10), S(c, 21), S(c, 30)
    R[ROWS[0]] = np.where((m3 > m10) & (m10 > m21), 1, np.where((m3 < m10) & (m10 < m21), -1, 0))
    R[ROWS[1]] = sgn(m10, m30)
    vw5, vw20 = VW(c, v, 5), VW(c, v, 20)
    R[ROWS[2]] = sgn(c, vw20); R[ROWS[3]] = sgn(vw5, vw20)
    macd = E(c, 12) - E(c, 26); R[ROWS[4]] = sgn(macd, E(macd, 9))
    vwm = VW(c, v, 12) - VW(c, v, 26); R[ROWS[5]] = sgn(vwm, E(vwm, 9))
    VM = S(v, 12) / S(v, 26); R[ROWS[6]] = sgn(VW(c, v, 12) * VM ** 2, VW(c, v, 26) * (1 / VM) ** 2)
    vpc = VW(c, v, 20) - S(c, 20); vpr = VW(c, v, 5) / S(c, 5); vm = S(v, 5) / S(v, 20)
    vpci = vpc * vpr * vm; vpcis = VW(vpci, v, 5)
    R[ROWS[7]] = sgn(vpci, 0); R[ROWS[8]] = sgn(vpci, vpcis)
    bb_m, bb_s = S(vpci, 25), pd.Series(vpci).rolling(25).std().values; lower = bb_m - 2 * bb_s
    vb = (np.r_[np.nan, vpci[:-1]] < np.r_[np.nan, lower[:-1]]) & (vpci > lower)
    tp = (h + l + c) / 3; rmf = tp * v; up = tp > np.r_[np.nan, tp[:-1]]; dn = tp < np.r_[np.nan, tp[:-1]]
    pmf, nmf = pd.Series(np.where(up, rmf, 0)).rolling(14).sum().values, pd.Series(np.where(dn, rmf, 0)).rolling(14).sum().values
    mfi = 100 - 100 / (1 + pmf / np.where(nmf > 0, nmf, np.nan))
    R[ROWS[9]] = np.where(mfi > 80, 1, np.where(mfi < 20, -1, 0))
    t4 = (o + h + l + c) / 4
    if tf != "daily":
        cs1 = pd.Series(t4 * v).groupby(day).cumsum().values; cs0 = pd.Series(v).groupby(day).cumsum().values
        svw = cs1 / cs0; prev = np.r_[np.nan, svw[:-1]]; prev[np.r_[True, day[1:] != day[:-1]]] = np.nan
        R[ROWS[10]] = np.where((svw > prev) & (c > svw), 1, np.where((svw < prev) & (c < svw), -1, 0))
    else:
        R[ROWS[10]] = np.zeros(n, int)
    st, lastL, lastH = swing_state(h, l, c, N_OF[tf])
    C1, C0 = np.cumsum(t4 * v), np.cumsum(v)

    def avwap(anchor):
        a = np.where(anchor >= 0, anchor, 0); base1 = np.where(a > 0, C1[a - 1], 0.0); base0 = np.where(a > 0, C0[a - 1], 0.0)
        out = (C1 - base1) / (C0 - base0); out[anchor < 0] = np.nan
        return out
    avL, avH = avwap(lastL), avwap(lastH)
    same_L = np.r_[False, lastL[1:] == lastL[:-1]]; same_H = np.r_[False, lastH[1:] == lastH[:-1]]
    riseL = same_L & (avL > np.r_[np.nan, avL[:-1]]); fallH = same_H & (avH < np.r_[np.nan, avH[:-1]])
    R[ROWS[11]] = np.where(riseL & (c > avL), 1, np.where(fallH & (c < avH), -1, 0))
    return dict(o=o, h=h, l=l, c=c, v=v, day=day, R=R, vb=vb, st=st, vw20=vw20, sma20=S(c, 20), svw=R.get("svw"), nb=nb,
                vpci=vpci, mfi=mfi, macd=macd, vwm=vwm)


TF = {tf: readings(tf) for tf in TF_ENDS}
# daily Shannon stage, mapped to every bar of that day (known from the previous day's close)
Dd = TF["daily"]; sma50 = S(Dd["c"], 50)
stage = np.where((Dd["c"] > sma50) & (sma50 > np.r_[np.nan, sma50[:-1]]) & (Dd["st"] > 0), 1,
                 np.where((Dd["c"] < sma50) & (sma50 < np.r_[np.nan, sma50[:-1]]) & (Dd["st"] < 0), -1, 0))
stage_prev = np.r_[0, stage[:-1]]
# intermediate: 1,950-minute SMA on 15m bars (130 bars), direction; mapped to other timeframes by time
Q = TF["15m"]; sma1950 = S(Q["c"], 130); dir1950 = sgn(sma1950, np.r_[np.nan, sma1950[:-1]])
qkey = Q["day"] * 1000 + np.tile(np.array(TF_ENDS["15m"]), D)
for tf, T in TF.items():
    T["R"][ROWS[12]] = stage_prev[T["day"]] if tf != "daily" else stage
    key = T["day"] * 1000 + np.tile(np.array(TF_ENDS[tf]), D)
    j = np.searchsorted(qkey, key, side="right") - 1
    T["R"][ROWS[13]] = np.where(j >= 0, dir1950[np.clip(j, 0, None)], 0)

lines = ["STEP 3d - MOMENTUM READINGS, SPY 2016-2023: share of candles bullish / bearish", ""]
for tf, T in TF.items():
    ok = np.arange(len(T["c"])) >= 60 * T["nb"] // max(T["nb"], 1)
    parts = [f"{r.split(' ', 1)[0]}: {100 * (T['R'][r][ok] == 1).mean():3.0f}/{100 * (T['R'][r][ok] == -1).mean():3.0f}" for r in ROWS]
    lines.append(f"{tf:6s} " + " | ".join(parts))
lines.append("\nHow often the price-only reading and its volume-weighted twin AGREE (same bullish / bearish state):")
for tf, T in TF.items():
    a1 = (T["R"][ROWS[4]] == T["R"][ROWS[5]]).mean(); a2 = (sgn(T["c"], T["sma20"]) == T["R"][ROWS[2]]).mean()
    lines.append(f"  {tf:6s}: MACD vs VW-MACD histogram {100 * a1:.0f}% | close vs SMA20 vs close vs VWMA20 {100 * a2:.0f}% | VPCI V-bottoms {T['vb'].sum() / 8:.0f} per year")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "momentum_counts.txt"), "w", encoding="utf-8").write(txt)
for tf, T in TF.items():
    df = pd.DataFrame({"date": DAYS[T["day"]], "bar": np.tile(np.arange(T["nb"]), D)})
    for r in ROWS:
        df[r] = T["R"][r]
    df["VPCI_V_bottom"] = T["vb"]; df.to_csv(os.path.join(OUT, f"momentum_states_{tf}.csv.gz"), index=False)


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; idx = np.where((T["day"] >= d_lo) & (T["day"] <= d_hi))[0]; n = len(idx)
    W, top, pbot, sh = 1180, 26, 230, 9; s0 = pbot + 12; Hh = s0 + len(ROWS) * (sh + 2) + 26
    o, h, l, c, day = (T[k][idx] for k in ("o", "h", "l", "c", "day"))
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.05; pmin -= pad; pmax += pad
    xw = (W - 230) / n; X = lambda j: 225 + (j + 0.5) * xw; Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for j in range(1, n):
        if tf != "daily" and day[j] != day[j - 1]:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{Hh - 20}" stroke="#ddd" stroke-dasharray="3,3"/>')
    for arr, col in ((T["vw20"][idx], "#6a1b9a"), (T["sma20"][idx], "#90a4ae")):
        pts = " ".join(f"{X(j):.1f},{Y(arr[j]):.1f}" for j in range(n) if np.isfinite(arr[j]) and pmin < arr[j] < pmax)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.3"/>')
    for j in range(n):
        cc = "#26a69a" if c[j] >= o[j] else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        if T["vb"][idx[j]]:
            s.append(f'<text x="{X(j):.1f}" y="{Y(l[j]) + 11:.1f}" font-size="9" text-anchor="middle" fill="#1b5e20" font-weight="700">VB</text>')
    for r_, name in enumerate(ROWS):
        y = s0 + r_ * (sh + 2); vals = T["R"][name][idx]
        s.append(f'<text x="6" y="{y + 8}" font-size="9" fill="#333">{name}</text>')
        for j in range(n):
            if vals[j]:
                s.append(f'<rect x="{X(j) - xw / 2:.1f}" y="{y}" width="{xw + 0.3:.1f}" height="{sh}" fill="{"#43a047" if vals[j] > 0 else "#e53935"}"/>')
    s.append(f'<text x="225" y="{Hh - 6}" font-size="10" fill="#555"><tspan fill="#6a1b9a" font-weight="700">purple line = VWMA 20</tspan>, '
             f'<tspan fill="#90a4ae" font-weight="700">grey line = plain SMA 20</tspan>; strips: green = bullish reading, red = bearish, blank = neither</text>')
    s.append("</svg>")
    return "\n".join(s)


SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Momentum Readings Check</title><style>:root{color-scheme:light}body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}"
        "p{font-size:14px;line-height:1.5}pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto;white-space:pre-wrap}</style></head><body>",
        "<h1>Step 3d - momentum readings, plain and volume-weighted: do they read the move the way you would?</h1>",
        "<p>Each strip under a chart is one momentum reading from the books (exact book formulas only). Green = the reading says buyers / "
        "up-momentum, red = sellers / down-momentum, blank = neither. Compare the plain readings (1, 2, 5) with their volume-weighted twins "
        "(3, 4, 6, 8, 9) - Dormeier's claim is that the volume-weighted ones react faster AND more reliably.</p>",
        "<pre>" + __doc__.split("python -I")[0].replace("<", "&lt;") + "</pre><pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 120), ("4h", 40), ("1h", 12), ("15m", 4)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(70, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("</body></html>")
open(os.path.join(OUT, "momentum_charts.html"), "w", encoding="utf-8").write("\n".join(html))
print("written momentum_charts.html")
