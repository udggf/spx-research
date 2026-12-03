#!/usr/bin/env python3
"""PREREG_2026-12-03_blind-chart-read-claude_v1.md: draw 40 blind charts (no plotting library on train2: numpy raster + zlib PNG).
Writes blind_v1/charts/bNN.png, blind_v1/info.txt (id, side, time) and the SEALED key blind_v1/sealed/key.csv."""
import os, struct, sys, zlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import n6_inputs_lib as L
B = os.path.join(HERE, "blind_v1"); os.makedirs(os.path.join(B, "charts"), exist_ok=True); os.makedirs(os.path.join(B, "sealed"), exist_ok=True)
SHOWN = {(20250407, 620), (20250404, 650), (20220615, 875), (20220504, 875), (20230207, 815), (20250409, 815),
         (20250407, 600), (20250409, 800), (20250407, 615), (20250408, 760), (20250408, 915), (20250409, 920)}   # the 12 on n6_moments_v1.html (decision minute = entry - 1)
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv"))
T = T[[(int(d), int(t)) not in SHOWN for d, t in zip(T.date, T.tm)]].reset_index(drop=True)
assert len(T) == 907 - 12, len(T)
pick = np.sort(np.random.default_rng(20261203).choice(len(T), 40, replace=False)); S = T.loc[pick].reset_index(drop=True)
r = L.load_rth("SPY", cols=("open", "high", "low", "close")); r["di"] = L.date_int(r["date"]); r = r.reset_index(drop=True)
GR, RD, BD, MD, BG, AX = (29, 158, 117), (216, 90, 48), (175, 173, 166), (120, 118, 112), (255, 255, 255), (60, 60, 60)


def agg(df, key):
    g = df.groupby(key, sort=True); return pd.DataFrame({"o": g["open"].first(), "h": g["high"].max(), "l": g["low"].min(), "c": g["close"].last()}).reset_index(drop=True)


def boll(c, n=20): s = pd.Series(c); m = s.rolling(n, min_periods=5).mean(); sd = s.rolling(n, min_periods=5).std(ddof=0); return m.to_numpy(), (m + 2 * sd).to_numpy(), (m - 2 * sd).to_numpy()


def rsi6(c):
    d = np.diff(c, prepend=c[0]); up = pd.Series(np.maximum(d, 0)).ewm(alpha=1 / 6, adjust=False).mean(); dn = pd.Series(np.maximum(-d, 0)).ewm(alpha=1 / 6, adjust=False).mean()
    return (100 * up / (up + dn + 1e-12)).to_numpy()


class Canvas:
    def __init__(s, w, h): s.a = np.full((h, w, 3), 255, np.uint8); s.w, s.h = w, h
    def rect(s, x0, y0, x1, y1, col):
        x0, x1 = sorted((int(round(x0)), int(round(x1)))); y0, y1 = sorted((int(round(y0)), int(round(y1)))); s.a[max(y0, 0):min(y1 + 1, s.h), max(x0, 0):min(x1 + 1, s.w)] = col
    def line(s, x0, y0, x1, y1, col):
        n = int(max(abs(x1 - x0), abs(y1 - y0), 1)) + 1
        for t in np.linspace(0, 1, n):
            x = int(round(x0 + t * (x1 - x0))); y = int(round(y0 + t * (y1 - y0)))
            if 0 <= x < s.w and 0 <= y < s.h: s.a[y, x] = col
    def png(s, path):
        raw = b"".join(b"\x00" + s.a[y].tobytes() for y in range(s.h))
        ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)  # noqa: E731
        open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", s.w, s.h, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw, 9)) + ch(b"IEND", b""))


def panel(cv, k, x0, y0, w, h, rs=None):
    """candles k (o,h,l,c) with Bollinger on its closes; optional RSI strip below (height 50)"""
    m, u, lo = boll(k["c"].to_numpy()); n = len(k); show = slice(max(0, n - PANEL_N[id(k)]), n); kk = k.iloc[show].reset_index(drop=True)
    ms, us, ls = m[show], u[show], lo[show]; top = np.nanmax(np.r_[kk["h"], us]); bot = np.nanmin(np.r_[kk["l"], ls]); pad = (top - bot) * 0.04 + 1e-9
    Y = lambda v: y0 + h - (v - bot + pad) / (top - bot + 2 * pad) * h  # noqa: E731
    cw = w / len(kk); cv.rect(x0, y0, x0 + w, y0, AX); cv.rect(x0, y0 + h, x0 + w, y0 + h, AX)
    for arr, col in ((us, BD), (ls, BD), (ms, MD)):
        for i in range(len(kk) - 1):
            if np.isfinite(arr[i]) and np.isfinite(arr[i + 1]): cv.line(x0 + (i + .5) * cw, Y(arr[i]), x0 + (i + 1.5) * cw, Y(arr[i + 1]), col)
    for i, q in kk.iterrows():
        col = GR if q["c"] >= q["o"] else RD; xc = x0 + (i + .5) * cw
        cv.rect(xc, Y(q["h"]), xc, Y(q["l"]), col); cv.rect(xc - cw * .32, Y(max(q["o"], q["c"])), xc + cw * .32, Y(min(q["o"], q["c"])) + 1, col)
    if rs is not None:
        rv = rs[show]; ry0 = y0 + h + 8; rh = 50; R = lambda v: ry0 + rh - v / 100 * rh  # noqa: E731
        for g in (20, 80): cv.rect(x0, R(g), x0 + w, R(g), BD)
        cv.rect(x0, ry0, x0 + w, ry0, AX); cv.rect(x0, ry0 + rh, x0 + w, ry0 + rh, AX)
        for i in range(len(rv) - 1): cv.line(x0 + (i + .5) * cw, R(rv[i]), x0 + (i + 1.5) * cw, R(rv[i + 1]), (83, 74, 183))


PANEL_N = {}; info = []; key = []
days = np.sort(r["di"].unique())
for j, q in S.iterrows():
    d, tm = int(q["date"]), int(q["tm"]); i_d = int(np.searchsorted(days, d)); hist = r[(r["di"] >= days[max(0, i_d - 45)]) & ((r["di"] < d) | ((r["di"] == d) & (r["m"] <= tm)))].copy()
    dly = agg(hist, hist["di"]); hist["b15"] = hist["di"] * 100 + (hist["m"] - 571) // 15; hist["b5"] = hist["di"] * 1000 + (hist["m"] - 571) // 5
    k15 = agg(hist, hist["b15"]); k5 = agg(hist, hist["b5"]); k1 = hist[["open", "high", "low", "close"]].rename(columns={"open": "o", "high": "h", "low": "l", "close": "c"}).reset_index(drop=True)
    for kk_, nn in ((dly, 40), (k15, 40), (k5, 30), (k1, 40)): PANEL_N[id(kk_)] = nn
    cv = Canvas(1040, 760)
    panel(cv, dly, 20, 15, 480, 300); panel(cv, k15, 540, 15, 480, 300)
    panel(cv, k5, 20, 360, 480, 300, rsi6(k5["c"].to_numpy())); panel(cv, k1, 540, 360, 480, 300, rsi6(k1["c"].to_numpy()))
    bid = "b%02d" % (j + 1); cv.png(os.path.join(B, "charts", bid + ".png"))
    info.append("%s  N6 side: %s  time %d:%02d New York" % (bid, "CALL (bet up)" if q["action"] == 1 else "PUT (bet down)", tm // 60, tm % 60))
    # sealed outcome: 15-minute path in N6's direction against the slot unit
    day = r[r["di"] == d].set_index("m")["close"]; sg = 1 if q["action"] == 1 else -1
    p0 = float(day.get(tm, np.nan)); p15 = float(day.get(min(tm + 15, 960), np.nan)); ret = sg * (p15 / p0 - 1)
    prev = days[max(0, i_d - 20):i_d]; mv = []
    for pd_ in prev:
        dd = r[r["di"] == pd_].set_index("m")["close"]
        if tm in dd.index and min(tm + 15, 960) in dd.index: mv.append(abs(dd[min(tm + 15, 960)] / dd[tm] - 1))
    u = float(np.median(mv)) if mv else np.nan; path = "continue" if ret >= 0.5 * u else ("reverse" if ret <= -0.5 * u else "stall")
    key.append({"id": bid, "date": d, "tm": tm, "action": int(q["action"]), "result_c": float(q["result_c"]), "after_cost_c": float(q["result_c"]) - 9.0, "ret15": ret, "unit": u, "path": path})
open(os.path.join(B, "info.txt"), "w").write("\n".join(info) + "\n"); pd.DataFrame(key).to_csv(os.path.join(B, "sealed", "key.csv"), index=False); print("BLIND_CHARTS_END", len(info))
