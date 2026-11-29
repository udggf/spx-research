"""Record all Nison chapter patterns (nison_patterns.py) on SPY 1m / 15m / 1h / 4h / daily, 2016-2023, as context, and draw
charts for the owner's eye check. Writes nison_flags_<tf>.csv.gz (bars with at least one pattern), nison_counts.txt and
nison_charts.html. python -I nison_record.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nison_patterns import CODES, detect  # noqa: E402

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
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}


def layer1_state(h, l, c, N):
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


TF = {}
counts = ["NISON PATTERNS RECORDED (book chapter rules, nison_patterns.py) - SPY 2016-2023, number per year (average)", ""]
for tf, ends in TF_ENDS.items():
    print(f"recording {tf} ...", flush=True)
    starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    st = layer1_state(h, l, c, N_OF[tf])
    F = detect(o, h, l, c, st)
    day = np.repeat(np.arange(D), nb); bar = np.tile(np.arange(nb), D)
    lab = np.full(len(c), "", dtype=object)
    for k in CODES:
        idx = np.where(F[k])[0]
        lab[idx] = [x + ("|" if x else "") + k for x in lab[idx]]
    TF[tf] = dict(o=o, h=h, l=l, c=c, lab=lab, day=day, nb=nb)
    has = lab != ""
    pd.DataFrame({"date": DAYS[day[has]], "bar": bar[has], "end_minute": np.array(ends)[bar[has]] + 571,
                  "patterns": lab[has]}).to_csv(os.path.join(OUT, f"nison_flags_{tf}.csv.gz"), index=False)
    yrs = len(set(YEAR))
    counts.append(f"{tf}: " + " | ".join(f"{k} {F[k].sum() / yrs:.0f}" for k in CODES))
counts.append("\nCodes: " + "; ".join(f"{k} = {v[0]} (ch. {v[1]})" for k, v in CODES.items()))
txt = "\n".join(counts); print(txt)
open(os.path.join(OUT, "nison_counts.txt"), "w", encoding="utf-8").write(txt)


def colour(code):
    d = CODES[code][2]
    return "#1b5e20" if d > 0 else "#b71c1c" if d < 0 else "#455a64"


def chart(tf, d_lo, d_hi, title):
    T = TF[tf]; m = (T["day"] >= d_lo) & (T["day"] <= d_hi); idx = np.where(m)[0]; n = len(idx)
    W, Hh, top, pbot = 1180, 330, 26, 300
    o, h, l, c, lab, day = T["o"][idx], T["h"][idx], T["l"][idx], T["c"][idx], T["lab"][idx], T["day"][idx]
    pmin, pmax = l.min(), h.max(); pad = (pmax - pmin) * 0.12; pmin -= pad; pmax += pad
    xw = (W - 70) / n; X = lambda j: 55 + (j + 0.5) * xw; Y = lambda p: top + (pmax - p) / (pmax - pmin) * (pbot - top)
    fs = 9 if xw >= 6 else 7
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#999">{q:.2f}</text>')
    for j in range(n):
        if tf != "daily" and j and day[j] != day[j - 1]:
            s.append(f'<line x1="{X(j) - xw / 2:.1f}" x2="{X(j) - xw / 2:.1f}" y1="{top}" y2="{pbot}" stroke="#ccc" stroke-dasharray="3,3"/>')
        up = c[j] >= o[j]; cc = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(j):.1f}" x2="{X(j):.1f}" y1="{Y(h[j]):.1f}" y2="{Y(l[j]):.1f}" stroke="{cc}"/>')
        y0, y1 = sorted((Y(o[j]), Y(c[j])))
        s.append(f'<rect x="{X(j) - max(xw * 0.35, 0.4):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 0.8):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{cc}"/>')
        if lab[j]:
            codes = lab[j].split("|")
            ups = [k for k in codes if CODES[k][2] > 0]; dns = [k for k in codes if CODES[k][2] <= 0]
            for grp, base, step in ((ups, Y(l[j]) + fs + 2, fs + 1), (dns, Y(h[j]) - 4, -(fs + 1))):
                for r, k in enumerate(grp):
                    s.append(f'<text x="{X(j):.1f}" y="{base + r * step:.1f}" font-size="{fs}" text-anchor="middle" fill="{colour(k)}" font-weight="700">{k}</text>')
    s.append("</svg>")
    return "\n".join(s)


SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
legend = "".join(f"<tr><td><b style='color:{colour(k)}'>{k}</b></td><td>{v[0]}</td><td>ch. {v[1]}</td></tr>" for k, v in CODES.items())
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Nison Pattern Check</title><style>:root{color-scheme:light}body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}h3{font-size:14px;margin:12px 0 4px}"
        "p{font-size:14px;line-height:1.5}table{font-size:12px;border-collapse:collapse;background:#fff}td{padding:2px 10px;border-bottom:1px solid #eee}"
        "pre{font-size:11px;background:#fff;border:1px solid #ddd;padding:10px;border-radius:6px;overflow-x:auto}</style></head><body>",
        "<h1>All Nison candlestick patterns (book chapter rules) on SPY - do they look right?</h1>",
        "<p>Every pattern from chapters 4-8 of the book extracts, marked on the candle where the pattern is complete. "
        "<b style='color:#1b5e20'>Green codes</b> (below the candle) are patterns the book calls bullish, <b style='color:#b71c1c'>red codes</b> "
        "(above) bearish. Trend before a pattern = our frozen Layer 1 reading. Where the book gives no number (how long is a 'long' body, "
        "how close is 'equal'), a working default is used: long body = 1.3x the median of the last 20 candles, small = 0.6x, doji = body "
        "at most 0.1x ATR(14), equal = within 0.1x ATR, near the high / low = within 20% of the candle. These are recorded as context only; "
        "they will be tested at levels, with trend and volume, in Layer 4.</p>",
        "<table><tr><th>code</th><th>pattern</th><th>chapter</th></tr>" + legend + "</table>",
        "<pre>" + txt + "</pre>"]
for snap, desc in SNAPS:
    e = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf, nd in (("daily", 100), ("4h", 30), ("1h", 10), ("15m", 3), ("1m", 1)):
        html.append(f"<h3>{tf}</h3>" + chart(tf, max(25, e - nd + 1), e, f"{tf} bars to {snap}"))
html.append("</body></html>")
open(os.path.join(OUT, "nison_charts.html"), "w", encoding="utf-8").write("\n".join(html))
print("written nison_charts.html")
