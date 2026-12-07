"""Live inputs of the frozen new-rule model (frozen_newrule_v1), computed exactly as crypto_newrule_panel_v1.py does, for one window open t0.
Used by newrule_paper.py (VPS dry-run book) and checked against the development panel by newrule_feats_parity_v1.py.
  sec[coin] = {second: (log mid, log high, log low)} for closed Binance 1-second bars (needs t0-90 .. t0-6)
  m1[coin]  = 1-minute candles DataFrame (ts = open second, close, volume, taker_base), at least the 400 candles up to the one opening at t0-120"""
import numpy as np
import pandas as pd

FEATS = ["H30", "H60", "H90", "late_share", "last5", "range60", "r1m", "r3m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio",
         "taker5", "taker15", "x_H60", "x_r5m", "hour", "wday", "is_eth"]


def _nmean(v, need):
    v = np.asarray(v, float); k = np.isfinite(v)
    return v[k].mean() if k.sum() >= need else np.nan


def one_coin(sec: dict, m1: pd.DataFrame, t0: int) -> dict:
    M = lambda s: sec[s][0] if s in sec else np.nan  # noqa: E731
    rng = lambda a, b: [M(s) for s in range(t0 + a, t0 + b)]  # noqa: E731  seconds t0+a .. t0+b-1
    nw = M(t0 - 6); f = {}
    f["H60"] = (nw - _nmean(rng(-60, -5), 50)) * 1e4
    f["H30"] = (nw - _nmean(rng(-30, -5), 20)) * 1e4
    f["H90"] = (nw - _nmean(rng(-90, -5), 75)) * 1e4
    f["late10"] = (nw - M(t0 - 16)) * 1e4
    f["late_share"] = float(np.clip(f["late10"] / f["H60"] if abs(f["H60"]) > 0.5 else 0.0, -3, 3)) if np.isfinite(f["H60"]) else np.nan
    f["last5"] = (nw - M(t0 - 11)) * 1e4
    hi = [sec[s][1] for s in range(t0 - 65, t0 - 5) if s in sec]; lo = [sec[s][2] for s in range(t0 - 65, t0 - 5) if s in sec]
    f["range60"] = (max(hi) - min(lo)) * 1e4 if hi else np.nan
    last = t0 - 120; g = np.arange(int(m1.ts.min()), last + 60, 60)
    m = m1.set_index("ts").reindex(g)
    c = np.log(m.close.ffill().values); r1 = np.diff(c, prepend=np.nan)
    vol = m.volume.fillna(0).values; tak = m.taker_base.fillna(0).values
    dl = pd.Series(r1); up_, dn_ = dl.clip(lower=0), (-dl).clip(lower=0)
    rsi = 100 - 100 / (1 + up_.ewm(alpha=1 / 14, adjust=False).mean() / dn_.ewm(alpha=1 / 14, adjust=False).mean().replace(0, np.nan))
    j = len(g) - 1
    for k in (1, 3, 5, 15, 60, 240): f[f"r{k}m"] = (c[j] - c[j - k]) * 1e4
    f["rsi14"] = float(rsi.values[j]); f["rv60"] = float(np.nanstd(r1[j - 59:j + 1])) * 1e4
    v15 = vol[j - 14:j + 1].sum(); v60p = vol[j - 74:j - 14].sum()
    f["vratio"] = v15 / (v60p / 4) if v60p > 0 else np.nan
    for n in (5, 15):
        vv = vol[j - n + 1:j + 1].sum(); f[f"taker{n}"] = tak[j - n + 1:j + 1].sum() / max(vv, 1e-12) if vv > 0 else np.nan
    return f


def features(sec: dict, m1: dict, t0: int) -> dict:
    """{coin: feature dict} for every coin in sec (BTC required), with the cross inputs, hour, weekday and coin flag.
    Other coin: ETH for BTC, BTC for every other coin; coin flag 1 for every coin but BTC (SOL / XRP as
    PREREG_2026-12-07_crypto-realask-sol-xrp_v1.md). BTC / ETH outputs are unchanged."""
    F = {c: one_coin(sec[c], m1[c], t0) for c in sec}
    dt = pd.Timestamp(t0, unit="s", tz="UTC")
    o = lambda c: F.get("ETH" if c == "BTC" else "BTC", {})  # noqa: E731  the other coin; missing -> NaN cross inputs (as rows in the panel)
    x = {c: (o(c).get("H60", np.nan), o(c).get("r5m", np.nan)) for c in F}
    for c in F: F[c].update(x_H60=x[c][0], x_r5m=x[c][1], hour=dt.hour, wday=dt.weekday(), is_eth=int(c != "BTC"))
    return F
