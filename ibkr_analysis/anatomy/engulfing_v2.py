"""Layer 3 step 3b v2 - ENGULFING (吞没) per the book chapter extracts (Nison ch. 4 + ch. 15) + volume. Earlier docstring: one candle + its volume: label every candle as the books define it, for the owner's eye check.
Candle size is judged against the typical size at that time of day (median of the last 20 periods at the same slot), like volume.
Volume class from frozen step 3a (median of the last 20 periods at the same slot; low <= 0.7x, high >= 1.5x, ultra >= 2.5x).
Labels (BOOKS_L3 methods 3.10, 3.12, 3.32; geometry numbers are the extraction's suggestions where the books give none):
  V  validated  : wide body (>= 1.25x typical body, wicks <= 40% of range) + high volume   -> book: real move, continues
  F  fake       : wide body + low volume                                                  -> book: not backed, may reverse
  A  absorption : narrow body (<= 0.5x typical body) + high volume                        -> book: effort without result, turn warning
  H / S / D     : hammer / shooting star / long-legged doji, suffix + high vol, - low vol  -> book: wick rejection, stronger on volume
  HM            : hanging man = hammer shape in a Layer 1 UP trend on above-normal volume
  strip         : Bill Williams' 4 bar states from range-per-volume vs the previous bar (green / fade / fake / squat)
python -I candles_v1.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
A = A[A.d <= "2023-12-31"]
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}


def slot_median(x):
    out = np.full_like(x, np.nan, dtype=float)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def layer1_state(h, l, c, N):
    """frozen Layer 1 combined state on a continuous bar series: 2 conf up, 1 new up, -1 new down, -2 conf down."""
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            (Hs if piv[j][1] == "H" else Ls).append(piv[j][2]); j += 1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return st


def build(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts]; c = G["close"][:, ends]
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1)
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1)
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    rvol = v / slot_median(v)
    B, R = np.abs(c - o), h - l
    pc = np.r_[np.nan, c.ravel()[:-1]].reshape(c.shape)
    TR = np.maximum(R, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    bR, rR, tR = B / slot_median(B), R / slot_median(R), TR / slot_median(TR)
    Rs = np.where(R > 0, R, np.nan)
    wu, wd = (h - np.maximum(o, c)) / Rs, (np.minimum(o, c) - l) / Rs; br = B / Rs
    hiv, lov = rvol >= 1.5, rvol <= 0.7
    wide = (bR >= 1.25) & (wu + wd <= 0.4); narrow = bR <= 0.5
    st = layer1_state(h.ravel(), l.ravel(), c.ravel(), N_OF[tf]).reshape(c.shape)
    lab = np.full(c.shape, "", dtype=object)
    # ENGULFING (dashboard analyze_ohlcv.py): opposite colours, 2nd body covers 1st body within tol = 0.10 x ATR(14),
    # bullish only when the trend before the 1st candle is DOWN, bearish only when it is UP (here: frozen Layer 1 state)
    of, cf_, hf, lf = o.ravel(), c.ravel(), h.ravel(), l.ravel()
    pcf = np.r_[np.nan, cf_[:-1]]
    trf = np.maximum(hf - lf, np.maximum(np.abs(hf - pcf), np.abs(lf - pcf)))
    atr = pd.Series(trf).ewm(alpha=1 / 14, adjust=False).mean().values
    tol = 0.10 * atr
    bh, bl = np.maximum(of, cf_), np.minimum(of, cf_)
    pbh, pbl = np.r_[np.nan, bh[:-1]], np.r_[np.nan, bl[:-1]]
    pbull, pbear = np.r_[False, (cf_ > of)[:-1]], np.r_[False, (cf_ < of)[:-1]]
    bull, bear = cf_ > of, cf_ < of
    covers = (bh > pbh) & (bl < pbl)                     # ch. 4: 2nd body completely engulfs the 1st body (strict)
    stf = st.ravel(); pst = np.r_[0, stf[:-1]]
    sameday = np.r_[False, np.repeat(np.arange(D), c.shape[1])[1:] == np.repeat(np.arange(D), c.shape[1])[:-1]] if tf in ("1m", "15m", "1h") else np.ones(len(cf_), bool)
    shape_bull = pbear & bull & covers; shape_bear = pbull & bear & covers
    BE = (shape_bull & (pst < 0)).reshape(c.shape); SE = (shape_bear & (pst > 0)).reshape(c.shape)
    NOCTX = ((shape_bull & ~(pst < 0)) | (shape_bear & ~(pst > 0))).reshape(c.shape)
    lab[BE] = "BE"; lab[SE] = "SE"; lab[NOCTX] = "e"
    # ch. 15: stronger if the 2nd candle has heavier volume than the 1st (relative volume, time-of-day adjusted); ++ if also a spike (>= 1.5x)
    rvf = rvol.ravel(); prv = np.r_[np.nan, rvf[:-1]]
    heavier = ((rvf > prv)).reshape(c.shape); spike = hiv
    lab[(BE | SE) & heavier] = np.char.add(lab[(BE | SE) & heavier].astype(str), "+")
    lab[(BE | SE) & heavier & spike] = np.char.add(lab[(BE | SE) & heavier & spike].astype(str), "+")
    ham = (br <= 0.30) & (wd >= 0.60) & (wu <= 0.15); star = (br <= 0.30) & (wu >= 0.60) & (wd <= 0.15)
    doji = (br <= 0.12) & (wu >= 0.35) & (wd >= 0.35) & (rR >= 1.0)
    suf = np.where(hiv, "+", np.where(lov, "-", ""))
    wick = np.full(c.shape, "", dtype=object)

    mfi = rR / rvol; flat_m, flat_v = mfi.ravel(), rvol.ravel()
    dm = np.r_[np.nan, np.diff(flat_m)].reshape(c.shape); dv = np.r_[np.nan, np.diff(flat_v)].reshape(c.shape)
    will = np.where((dv > 0) & (dm > 0), 1, np.where((dv < 0) & (dm < 0), 2, np.where((dv < 0) & (dm > 0), 3, np.where((dv > 0) & (dm < 0), 4, 0))))
    return dict(o=o, h=h, l=l, c=c, v=v, rvol=rvol, lab=lab, wick=wick, will=will, st=st, bR=bR, rR=rR, tR=tR, ok=np.isfinite(rvol) & np.isfinite(bR))


TF = {tf: build(tf) for tf in TF_ENDS}
WCOL = {1: "#43a047", 2: "#90a4ae", 3: "#fdd835", 4: "#8e24aa", 0: "#ffffff"}
VCOL = lambda r: "#d32f2f" if r >= 2.5 else "#fb8c00" if r >= 1.5 else "#b0bec5" if r <= 0.7 else "#78909c"


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; nb = T["c"].shape[1]
    rows = [(i, k) for i in range(d_lo, d_hi + 1) for k in range(nb)]; n = len(rows)
    W, Hh = 1180, 430; top, pbot, vtop, vbot, wy = 26, 250, 268, 370, 378
    g = lambda key: np.array([T[key][i, k] for i, k in rows])
    o, h, l, c, v, rv, lab, wk, wl = g("o"), g("h"), g("l"), g("c"), g("v"), g("rvol"), g("lab"), g("wick"), g("will")
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.08; pmin -= pad; pmax += pad
    vmax = v.max() * 1.05
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top); YV = lambda x: vbot - x / vmax * (vbot - vtop)
    fs = 9 if xw >= 5 else 7
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    for j, (i, k) in enumerate(rows):
        if tf != "daily" and j and rows[j - 1][0] != i:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{wy + 10}" stroke="#ccc" stroke-dasharray="3,3"/>')
        up = c[j] >= o[j]; cc = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        s.append(f'<rect x="{X(j) - max(xw * 0.4, 0.4):.1f}" y="{YV(v[j]):.1f}" width="{max(xw * 0.8, 0.8):.1f}" height="{vbot - YV(v[j]):.1f}" fill="{VCOL(rv[j]) if np.isfinite(rv[j]) else "#eee"}"/>')
        s.append(f'<rect x="{X(j) - xw / 2:.1f}" y="{wy}" width="{xw + 0.3:.1f}" height="9" fill="{WCOL[wl[j]]}"/>')
        tags = [t for t in (lab[j], wk[j]) if t]
        if tags:
            t = "/".join(tags)
            col = "#1b5e20" if t.startswith("BE") else "#b71c1c" if t.startswith("SE") else "#9e9e9e"
            yy = Y(l[j]) + fs + 2 if t.startswith("BE") else Y(h[j]) - 4
            s.append(f'<text x="{X(j):.1f}" y="{yy:.1f}" font-size="{fs}" text-anchor="middle" fill="{col}" font-weight="700">{t}</text>')
    s.append(f'<text x="55" y="{Hh - 22}" font-size="10" fill="#555"><tspan fill="#1b5e20" font-weight="700">BE</tspan> bullish engulfing (after a fall) | '
             f'<tspan fill="#b71c1c" font-weight="700">SE</tspan> bearish engulfing (after a rise) | + = 2nd candle heavier volume than the 1st (ch. 15), ++ = and a volume spike 1.5x+ | '
             f'<tspan fill="#9e9e9e" font-weight="700">e</tspan> engulfing SHAPE without the required trend (Nison: not a pattern)</text>')
    s.append(f'<text x="55" y="{Hh - 8}" font-size="10" fill="#555">bottom strip (Williams): <tspan fill="#43a047" font-weight="700">green</tspan> range and volume both up | '
             f'<tspan fill="#90a4ae" font-weight="700">fade</tspan> both down | <tspan fill="#c9a800" font-weight="700">fake</tspan> range up, volume down | '
             f'<tspan fill="#8e24aa" font-weight="700">squat</tspan> volume up, range down | volume bar colours as in step 3a</text>')
    s.append("</svg>")
    return "\n".join(s)


lines = ["ENGULFING (吞没) - HOW OFTEN IT OCCURS (SPY 2022-2023)", ""]
for tf, T in TF.items():
    ok = T["ok"]
    for y in ("2022", "2023"):
        m = ok & (YEAR == y)[:, None]; tot = m.sum()
        labs = pd.Series(T["lab"][m]).str.rstrip("+"); cnts = {k: (labs == k).sum() for k in ("BE", "SE", "e")}
        hv = pd.Series(T["lab"][m]).str.endswith("+").sum(); hv2 = pd.Series(T["lab"][m]).str.endswith("++").sum()
        wk = pd.Series(T["wick"][m]); wk = wk[wk != ""].str.replace(r"[+-]$", "", regex=True).value_counts()
        wl = {k: (T["will"][m] == j).mean() * 100 for j, k in ((1, "green"), (2, "fade"), (3, "fake"), (4, "squat"))}
        lines.append(f"{tf:6s} {y}: bars {tot:6d} | bullish engulfing {cnts['BE']:5d} ({100 * cnts['BE'] / tot:4.1f}%) | bearish engulfing {cnts['SE']:5d} "
                     f"({100 * cnts['SE'] / tot:4.1f}%) | with heavier 2nd volume {hv:5d} (and a spike {hv2:5d}) | shape WITHOUT the trend {cnts['e']:5d}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "engulfing_summary_v2.txt"), "w", encoding="utf-8").write(txt)

SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Candle Volume Check</title><style>body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;margin:0;padding:16px;"
        "max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}p,li{font-size:14px;line-height:1.5}"
        "pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto}</style></head><body>",
        "<h1>Engulfing candles (吞没) on SPY - do these look like engulfing to you?</h1>",
        "<p>Rules from the book chapter extracts (Nison, ch. 4 Reversal Patterns and ch. 15 Candles with Volume): the two candles have <b>opposite colours</b>; the second real body <b>completely engulfs</b> the first real body (wicks need not be engulfed); a <b>bullish engulfing (BE)</b> needs a prior downtrend, a <b>bearish engulfing (SE)</b> a prior uptrend (trend = our frozen Layer 1 reading of that timeframe). Volume (ch. 15): <b>+</b> = the engulfing candle has heavier volume than the first candle, <b>++</b> = and it is a volume spike (1.5x normal for that time of day). Grey <b>e</b> = the engulfing shape without the required trend (not a pattern). Volume bars and bottom strip as before.</p>",
        "<pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 120), ("4h", 40), ("1h", 12), ("15m", 4), ("1m", 1)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(20, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("<h2>News day at 1-minute: 2023-12-13 (FOMC decision 14:00)</h2>" + chart("1m", di["2023-12-13"], di["2023-12-13"], "1m bars, 2023-12-13"))
html.append("</body></html>")
open(os.path.join(OUT, "engulfing_charts_v2.html"), "w", encoding="utf-8").write("\n".join(html))
print("written engulfing_charts_v2.html")
