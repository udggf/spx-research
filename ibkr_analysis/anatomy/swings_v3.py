"""Layer 1 v1 frozen candidate (owner 21 Nov: N per timeframe 1m 5, 15m 5, 1h 4, 4h 3, daily 3) - swing structure identifier on 1m / 15m / 1h / 4h / daily SPY bars (identification only, no prediction).
Swing high = a bar whose high is above the N bars before it and not exceeded by the N bars after it (mirror for lows);
it is only KNOWN N bars later. Structure (as in the owner's reference video): last swing high above the previous one AND last
swing low above the previous one = UP; both lower = DOWN; otherwise SIDEWAYS. The state at each bar uses only swings known by then.
Writes swing_charts.html (charts to check by eye) and swing_summary.txt.
python -I swings.py <spy 1m parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close"]); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
TF_MIN = {"1m": 1, "15m": 15, "1h": 60, "4h": 240, "daily": 390}


def make_bars(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]
    o = G["open"][:, starts].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    c = G["close"][:, ends].ravel()
    day = np.repeat(np.arange(D), len(ends)); end = np.tile(np.array(ends), D); st = np.tile(np.array(starts), D)
    return dict(o=o, h=h, l=l, c=c, day=day, end=end, start=st)


def swings(b, N):
    h, l = b["h"], b["l"]; n = len(h); piv = []                  # (bar, kind, price, known_at)
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i, "H", h[i], i + N))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i, "L", l[i], i + N))
    lab, lastH, lastL = {}, None, None
    for i, k, p, _ in piv:
        if k == "H":
            lab[(i, k)] = "" if lastH is None else ("HH" if p > lastH else "LH" if p < lastH else "EH"); lastH = p
        else:
            lab[(i, k)] = "" if lastL is None else ("HL" if p > lastL else "LL" if p < lastL else "EL"); lastL = p
    state = np.zeros(n, int); Hs, Ls = [], []
    known = sorted(piv, key=lambda x: x[3]); j = 0
    for t in range(n):
        while j < len(known) and known[j][3] <= t:
            (Hs if known[j][1] == "H" else Ls).append(known[j][2]); j += 1
        if len(Hs) >= 2 and len(Ls) >= 2:
            state[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
    # break of structure: UP after a close above the last known swing high, DOWN after a close below the last known swing low
    bos = np.zeros(n, int); Hs, Ls, j, cur = [], [], 0, 0
    for t in range(n):
        while j < len(known) and known[j][3] <= t:
            (Hs if known[j][1] == "H" else Ls).append(known[j][2]); j += 1
        if Hs and b["c"][t] > Hs[-1]:
            cur = 1
        elif Ls and b["c"][t] < Ls[-1]:
            cur = -1
        bos[t] = cur
    comb = np.where(bos == 1, np.where(state == 1, 2, 1), np.where(bos == -1, np.where(state == -1, -2, -1), 0))
    return piv, lab, state, bos, comb


def svg_chart(b, lo, hi, piv, lab, state, title, tf, bos=None, comb=None):
    W, Hh, top, strip = 1180, 350, 26, 12
    idx = np.arange(lo, hi); n = len(idx)
    pmin, pmax = b["l"][idx].min(), b["h"][idx].max(); pad = (pmax - pmin) * 0.08
    pmin, pmax = pmin - pad, pmax + pad
    xw = (W - 60) / n; X = lambda k: 50 + (k - lo + 0.5) * xw
    Y = lambda p: top + (pmax - p) / (pmax - pmin) * (Hh - top - 3 * strip - 30)
    s = [f'<svg viewBox="0 0 {W} {Hh}" width="100%" style="background:#fff;border:1px solid #ddd;border-radius:6px">',
         f'<text x="10" y="17" font-size="13" font-weight="600" fill="#222">{title}</text>']
    for q in np.linspace(pmin + pad, pmax - pad, 4):
        s.append(f'<line x1="50" x2="{W - 10}" y1="{Y(q):.1f}" y2="{Y(q):.1f}" stroke="#eee"/><text x="4" y="{Y(q) + 4:.1f}" font-size="10" fill="#888">{q:.2f}</text>')
    prev_day = None
    for k in idx:
        if tf in ("1m", "15m", "1h") and b["day"][k] != prev_day and prev_day is not None:
            s.append(f'<line x1="{X(k) - xw / 2:.1f}" x2="{X(k) - xw / 2:.1f}" y1="{top}" y2="{Hh - 3 * strip - 30}" stroke="#bbb" stroke-dasharray="3,3"/>')
        prev_day = b["day"][k]
        up = b["c"][k] >= b["o"][k]; col = "#26a69a" if up else "#ef5350"
        s.append(f'<line x1="{X(k):.1f}" x2="{X(k):.1f}" y1="{Y(b["h"][k]):.1f}" y2="{Y(b["l"][k]):.1f}" stroke="{col}" stroke-width="1"/>')
        y0, y1 = sorted((Y(b["o"][k]), Y(b["c"][k])))
        s.append(f'<rect x="{X(k) - max(xw * 0.35, 0.5):.1f}" y="{y0:.1f}" width="{max(xw * 0.7, 1):.1f}" height="{max(y1 - y0, 0.8):.1f}" fill="{col}"/>')
        sc = {1: "#26a69a", -1: "#ef5350", 0: "#cfcfcf"}[state[k]]
        s.append(f'<rect x="{X(k) - xw / 2:.1f}" y="{Hh - 3 * strip - 18}" width="{xw + 0.3:.1f}" height="{strip}" fill="{sc}"/>')
        cc = {2: "#00796b", 1: "#a5d6a7", -1: "#ef9a9a", -2: "#c62828", 0: "#eeeeee"}[comb[k]]
        s.append(f'<rect x="{X(k) - xw / 2:.1f}" y="{Hh - strip - 14}" width="{xw + 0.3:.1f}" height="{strip}" fill="{cc}"/>')
        sb = {1: "#26a69a", -1: "#ef5350", 0: "#cfcfcf"}[bos[k]]
        s.append(f'<rect x="{X(k) - xw / 2:.1f}" y="{Hh - 2 * strip - 16}" width="{xw + 0.3:.1f}" height="{strip}" fill="{sb}"/>')
    for i, k, p, kn in piv:
        if lo <= i < hi:
            t = lab[(i, k)]; c = "#1565c0" if t in ("HH", "HL") else "#c62828" if t in ("LH", "LL") else "#555"
            yy = Y(p) - 5 if k == "H" else Y(p) + 13
            s.append(f'<circle cx="{X(i):.1f}" cy="{Y(p):.1f}" r="2.6" fill="{c}"/>')
            if t and (xw > 4 or tf != "1m" or True):
                s.append(f'<text x="{X(i):.1f}" y="{yy:.1f}" font-size="{9 if xw < 4 else 10}" text-anchor="middle" fill="{c}" font-weight="600">{t}</text>')
    s.append(f'<text x="4" y="{Hh - 2 * strip - 8}" font-size="9" fill="#444">rule A</text><text x="4" y="{Hh - strip - 6}" font-size="9" fill="#444">rule B</text>'
             f'<text x="4" y="{Hh - 4}" font-size="9" font-weight="700" fill="#222">BOTH</text>')
    s.append(f'<text x="50" y="{top - 8}" font-size="10" fill="#555" text-anchor="start" dx="560">BOTH strip: '
             f'<tspan fill="#00796b" font-weight="700">confirmed UP</tspan> | <tspan fill="#66bb6a" font-weight="700">new UP</tspan> | '
             f'<tspan fill="#e57373" font-weight="700">new DOWN</tspan> | <tspan fill="#c62828" font-weight="700">confirmed DOWN</tspan></text>')
    s.append("</svg>")
    return "\n".join(s)


BARS = {tf: make_bars(tf) for tf in TF_ENDS}
CHOSEN = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}
SHOW = {"1m": 1, "15m": 5, "1h": 20, "4h": 60, "daily": 150}            # days shown per timeframe
SNAPS = [("2023-12-14", "a rising period"), ("2023-10-26", "a falling period"), ("2023-06-21", "a mixed period")]
html = ["<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>Swing Structure Check</title><style>body{font-family:system-ui,Segoe UI,sans-serif;background:#f6f6f4;color:#222;"
        "margin:0;padding:16px;max-width:1240px}h1{font-size:20px}h2{font-size:17px;margin-top:28px}p{font-size:14px;line-height:1.5}"
        ".n{display:grid;grid-template-columns:1fr;gap:8px;margin:8px 0 18px}</style></head><body>",
        "<h1>Swing structure on SPY (rule A + rule B combined) - settings: 1m N=5, 15m N=5, 1h N=4, 4h N=3, daily N=3</h1>",
        "<p><b>Bottom strip BOTH</b>: dark green = confirmed UP (price broke above the last swing high AND higher high + higher low); light green = new UP (broke above, not yet confirmed); light red = new DOWN; dark red = confirmed DOWN. Strips above it: rule A and rule B on their own. Earlier notes: each timeframe is shown with two swing sizes. <b>N = 2</b>: a swing high is a bar higher than the 2 bars on each side "
        "(the common 'fractal'). <b>N = 5</b>: higher than 5 bars on each side (fewer, bigger swings). Labels: HH higher high, LH lower "
        "high, HL higher low, LL lower low. The coloured strip under each chart is the structure the bot would know at that bar "
        "(a swing is only confirmed N bars after it forms). Two strips: <b>rule A</b> = the video's rule (HH + HL = up, LH + LL = down); "
        "<b>rule B</b> = break of structure (the trend turns UP when price closes above the last swing high, DOWN when it closes below "
        "the last swing low). Rule A stays DOWN through a straight rally that never makes a new swing high (see daily, Nov-Dec 2023); "
        "rule B does not. Pick the swing size and rule that look right to you for each timeframe.</p>"]
for snap, desc in SNAPS:
    d_end = di[snap]
    html.append(f"<h2>Snapshot ending {snap} ({desc})</h2>")
    for tf in ("daily", "4h", "1h", "15m", "1m"):
        b = BARS[tf]; per = len(TF_ENDS[tf])
        hi = (d_end + 1) * per; lo = max(0, hi - SHOW[tf] * per)
        html.append(f"<div class='n'>")
        for N in (CHOSEN[tf],):
            piv, lab, st, bo, cb = swings(b, N)
            span = f"{DAYS[b['day'][lo]]} to {snap}" if tf != "1m" else snap
            html.append(svg_chart(b, lo, hi, piv, lab, st, f"{tf} bars, swing size N = {N}  ({span})", tf, bo, cb))
        html.append("</div>")
html.append("</body></html>")
open(os.path.join(OUT, "swing_charts_v3.html"), "w", encoding="utf-8").write("\n".join(html))

# ---------------- summary over all days (2022-01 .. 2025-10) ----------------
out = ["SWING STRUCTURE SUMMARY - SPY 1-minute data 2022-01-03 .. 2025-10-31 (regular hours)",
       "share of time UP / SIDEWAYS / DOWN | average length of one UP or DOWN stretch | swing confirmed after (N bars)",
       "| how often this timeframe agrees with the next higher one (same UP / DOWN / SIDEWAYS state at the same moment)", ""]
STATE = {}
COMB = {}
for tf in TF_ENDS:
    for N in (CHOSEN[tf],):
        piv, lab, stA, stB, stC = swings(BARS[tf], N); COMB[tf] = stC
        for rule, st in (("A", stA), ("B", stB)):
            STATE[(tf, N, rule)] = st
            runs = []; cur, ln = st[0], 0
            for x in st:
                if x == cur:
                    ln += 1
                else:
                    if cur != 0:
                        runs.append(ln)
                    cur, ln = x, 1
            avg = np.mean(runs) * TF_MIN[tf] if runs else np.nan
            unit = f"{avg / 60:6.1f} h" if tf != "daily" else f"{np.mean(runs):6.1f} days"
            delay = N * TF_MIN[tf]
            dl = f"{delay} min" if delay < 60 else (f"{delay / 60:.0f} h" if tf != "daily" else f"{N} days")
            out.append(f"{tf:6s} N {N} rule {rule}: UP {100 * (st == 1).mean():4.1f}% | SIDEWAYS {100 * (st == 0).mean():4.1f}% | DOWN {100 * (st == -1).mean():4.1f}% | "
                       f"swings {len(piv) / D:5.1f}/day | avg UP/DOWN stretch {unit} | confirmed after {dl}")
out.append("")
ORDER = ["1m", "15m", "1h", "4h", "daily"]
for rule in ("A", "B"):
    for lo_tf, hi_tf in zip(ORDER[:-1], ORDER[1:]):
        bl, bh = BARS[lo_tf], BARS[hi_tf]
        kl = bl["day"] * 1000 + bl["end"]; kh = bh["day"] * 1000 + bh["end"]
        j = np.searchsorted(kh, kl, side="right") - 1                 # last higher-timeframe bar completed by then
        ok = j >= 0
        a, c = STATE[(lo_tf, CHOSEN[lo_tf], rule)][ok], STATE[(hi_tf, CHOSEN[hi_tf], rule)][j[ok]]
        out.append(f"rule {rule}: {lo_tf:4s} agrees with {hi_tf:5s} {100 * (a == c).mean():4.1f}% of the time | "
                   f"opposite (one UP, other DOWN) {100 * ((a * c) == -1).mean():4.1f}%")
open(os.path.join(OUT, "swing_summary_v3.txt"), "w", encoding="utf-8").write("\n".join(out))
print("\n".join(out))

out2 = ["", "COMBINED STATE (rule A + rule B) per timeframe, 2022-01 .. 2025-10",
        "share of time | how a 'new' trend ends: becomes CONFIRMED vs flips the other way first | typical time to confirm", ""]
NAMES = {2: "confirmed UP", 1: "new UP", -1: "new DOWN", -2: "confirmed DOWN"}
for tf in ORDER:
    c = COMB[tf]; bm = TF_MIN[tf]
    sh = " | ".join(f"{NAMES[k]} {100 * (c == k).mean():4.1f}%" for k in (2, 1, -1, -2))
    res = {}
    for k, conf in ((1, 2), (-1, -2)):
        ok_, bad, wait = 0, 0, []
        t = 1
        while t < len(c):
            if c[t] == k and c[t - 1] != k and c[t - 1] != conf:          # a new trend starts
                u = t
                while u < len(c) and c[u] == k:
                    u += 1
                if u < len(c) and c[u] == conf:
                    ok_ += 1; wait.append((u - t) * bm)
                else:
                    bad += 1
                t = u
            else:
                t += 1
        w = np.median(wait) if wait else np.nan
        wt = f"{w / 60:.1f} h" if tf != "daily" else f"{w / 390:.0f} days"
        res[k] = f"{NAMES[k]}: {ok_ + bad} starts, {100 * ok_ / max(ok_ + bad, 1):3.0f}% become confirmed (median wait {wt}), {100 * bad / max(ok_ + bad, 1):3.0f}% flip back first"
    out2.append(f"{tf:6s} {sh}")
    out2.append(f"       {res[1]}")
    out2.append(f"       {res[-1]}")
open(os.path.join(OUT, "swing_summary_v3.txt"), "a", encoding="utf-8").write(chr(10).join(out2))
print(chr(10).join(out2))
