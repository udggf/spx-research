"""PREREG_2026-12-07_crypto-newrule-model-dev_v1.md: feature panel for the new-rule model (train2, ~/mm/crypto1s).
  python crypto_newrule_panel_v1.py dev     -> panel_dev_v1.parquet   (1 Jan 2025 - 6 Dec 2026, development)
  python crypto_newrule_panel_v1.py sealed  -> panel_2024_SEALED_v1.parquet (2024; built only after a candidate is frozen and committed)
Every input is known at t0-5 s: 1 s bars up to the one opening at t0-6, 1 min candles whose close is <= t0-60.
Outcome = the rebuilt NEW rule: mean log mid over [t0+840, t0+900) >= mean over [t0-60, t0)."""
import glob, os, sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd

D = os.path.expanduser("~/mm/crypto1s")
ts_ = lambda y, m, d: int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())  # noqa: E731
PART = sys.argv[1]
M1TAG = "to20261206"
if PART == "range":  # forward scoring (PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md): range START END OUTFILE M1TAG, dates YYYY-MM-DD, END exclusive
    _a, _b = (ts_(*map(int, x.split("-"))) for x in sys.argv[2:4]); M1TAG = sys.argv[5]
A, B = (_a, _b) if PART == "range" else {"dev": (ts_(2025, 1, 1), ts_(2026, 12, 7)), "sealed": (ts_(2024, 1, 1), ts_(2025, 1, 1)), "pre": (ts_(2023, 1, 1), ts_(2024, 1, 1))}[PART]
OUTF = sys.argv[4] if PART == "range" else {"dev": "panel_dev_v1.parquet", "sealed": "panel_2024_SEALED_v1.parquet", "pre": "panel_2023_train_v1.parquet"}[PART]
CUT = B if PART == "pre" else B + 3 * 3600  # "pre" (2023, training-only history, Amendment 2) loads no 2024 file
PAD = 3 * 3600


def load_1s(coin):
    """per-second log mid / log high / log low over [A-PAD, B+PAD), NaN where missing"""
    n = B - A + 2 * PAD; M = np.full(n, np.nan); Hh = np.full(n, np.nan); Ll = np.full(n, np.nan)
    files = glob.glob(f"{D}/{coin}/*.parquet") + glob.glob(f"{D}/vps1s/{coin}USDT-1s-*.parquet")
    used = 0
    for f in files:
        day = os.path.basename(f).replace(".parquet", "")[-10:]
        t = ts_(*map(int, day.split("-")))
        if t + 86400 <= A - PAD or t >= CUT: continue
        d = pd.read_parquet(f, columns=["ts", "high", "low"])
        i = d.ts.values - (A - PAD); k = (i >= 0) & (i < n); i = i[k]
        h, l = d.high.values[k], d.low.values[k]
        M[i] = np.log((h + l) / 2); Hh[i] = np.log(h); Ll[i] = np.log(l); used += 1
    print(coin, "1s day files", used, "seconds present", int(np.isfinite(M).sum()), flush=True)
    return M, Hh, Ll


def nmean(X, need):
    c = np.isfinite(X).sum(1); s = np.nansum(X, 1)
    return np.where(c >= need, s / np.maximum(c, 1), np.nan)


def one_coin(coin):
    M, Hh, Ll = load_1s(coin)
    t0 = np.arange(A, B, 900); i0 = t0 - (A - PAD)
    G = lambda a, lo, hi: a[i0[:, None] + np.arange(lo, hi)]  # noqa: E731  columns = seconds t0+lo .. t0+hi-1
    nw = M[i0 - 6]
    f = pd.DataFrame(dict(coin=coin, t0=t0))
    f["H60"] = (nw - nmean(G(M, -60, -5), 50)) * 1e4
    f["H30"] = (nw - nmean(G(M, -30, -5), 20)) * 1e4
    f["H90"] = (nw - nmean(G(M, -90, -5), 75)) * 1e4
    f["late10"] = (nw - M[i0 - 16]) * 1e4
    f["late_share"] = np.clip(np.where(np.abs(f.H60) > 0.5, f.late10 / f.H60, 0.0), -3, 3)
    f["last5"] = (nw - M[i0 - 11]) * 1e4
    f["range60"] = (np.nanmax(G(Hh, -65, -5), 1) - np.nanmin(G(Ll, -65, -5), 1)) * 1e4
    # v2 inputs (Amendment 1): longer look-backs, 1 s return vol, place in the last-15-min range
    L = G(M, -905, -5)
    f["H300"] = (nw - nmean(L[:, -300:], 250)) * 1e4
    f["H900"] = (nw - nmean(L, 750)) * 1e4
    f["rv1s60"] = np.nanstd(np.diff(L[:, -61:], axis=1), 1) * 1e4
    hi, lo = np.nanmax(G(Hh, -905, -5), 1), np.nanmin(G(Ll, -905, -5), 1)
    f["pos15"] = np.where(hi > lo, (nw - lo) / np.maximum(hi - lo, 1e-12), 0.5)
    del L
    s0 = nmean(G(M, -60, 0), 50); e = nmean(G(M, 840, 900), 50)
    f["up"] = np.where(np.isfinite(s0) & np.isfinite(e), (e >= s0).astype(float), np.nan)
    f["move_end"] = (e - nw) * 1e4  # outcome side (v2 Amendment 1): end 60 s mean minus the mid at t0-6, bp
    f["ok1s"] = np.isfinite(nw) & np.isfinite(f.H60)

    m = pd.read_parquet(f"{D}/m1/klines_{coin}USDT_1m_{M1TAG}.parquet")
    g = np.arange(A - PAD - 300 * 60, B + 60, 60)
    m = m.set_index("ts").reindex(g)
    c = np.log(m.close.ffill().values); r1 = np.diff(c, prepend=np.nan)
    vol = m.volume.fillna(0).values; tak = m.taker_base.fillna(0).values
    dl = pd.Series(r1); up_, dn_ = dl.clip(lower=0), (-dl).clip(lower=0)
    rsi = 100 - 100 / (1 + up_.ewm(alpha=1 / 14, adjust=False).mean() / dn_.ewm(alpha=1 / 14, adjust=False).mean().replace(0, np.nan))
    j = (t0 - 120 - g[0]) // 60  # last candle opening at t0-120 closes at t0-60
    for k in (1, 3, 5, 15, 60, 240): f[f"r{k}m"] = (c[j] - c[j - k]) * 1e4
    f["rsi14"] = rsi.values[j]
    W = lambda a, n: a[j[:, None] - np.arange(n)]  # noqa: E731  the n candles ending at j
    f["rv60"] = np.nanstd(W(r1, 60), 1) * 1e4
    v15 = W(vol, 15).sum(1); v60p = vol[j[:, None] - 15 - np.arange(60)].sum(1)
    f["vratio"] = np.where(v60p > 0, v15 / (v60p / 4), np.nan)
    for n in (5, 15):
        vv = W(vol, n).sum(1); f[f"taker{n}"] = np.where(vv > 0, W(tak, n).sum(1) / np.maximum(vv, 1e-12), np.nan)
    dt = pd.to_datetime(t0, unit="s", utc=True)
    f["hour"] = dt.hour; f["wday"] = dt.weekday; f["month"] = dt.strftime("%Y-%m")
    return f


def main():
    P = {c: one_coin(c) for c in ("BTC", "ETH")}
    for c, o in (("BTC", "ETH"), ("ETH", "BTC")):
        P[c]["x_H60"] = P[o]["H60"].values; P[c]["x_r5m"] = P[o]["r5m"].values
    out = pd.concat(P.values(), ignore_index=True); out["is_eth"] = (out.coin == "ETH").astype(int)
    n0 = len(out); out = out[out.ok1s & out.up.notna()].drop(columns="ok1s").reset_index(drop=True)
    out.to_parquet(f"{D}/{OUTF}")
    print(OUTF, "windows", n0, "kept", len(out), "dropped (missing 1 s bars)", n0 - len(out))
    print(out.groupby("month").size().to_string())


if __name__ == "__main__":
    main()
