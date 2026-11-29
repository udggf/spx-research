"""PREREG_2026-11-19_gex-structure-search.md: 56 fixed structures on GEX days; train, then validation for train passes only."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from l2common import score  # noqa: E402

HERE = Path(__file__).parent; ROOT = HERE.parent; SL, FEE, NTR = 0.01, 0.65, 56
TRAIN_END, VAL_END = "2023-06-30", "2023-12-29"

s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)]; s["d"] = s.et.dt.strftime("%Y-%m-%d")
nb = s.groupby("d").size(); SP = s.set_index(["d", "m"]).close.to_dict()
DAYS = sorted(nb[nb >= 380].index)


def spot(d, m):
    for k in range(m, 569, -1):
        if (d, k) in SP:
            return SP[(d, k)]
    return None


# ---- option bars: one frame (d, m, expiry, strike, right, close), years 2018-2023 only
parts = []
for y in range(2018, 2024):
    a = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "exp", "strike", "right", "close"])
    a["expiry"] = a.exp.astype(str).str[:10]; a = a[a.expiry == a.d]
    a["m"] = a.hm.str[:2].astype(int) * 60 + a.hm.str[3:].astype(int)
    parts.append(a[["d", "m", "expiry", "strike", "right", "close"]])
    b = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "m", "expiry", "bdte", "strike", "right", "close"])
    parts.append(b[["d", "m", "expiry", "strike", "right", "close"]])
O = pd.concat(parts, ignore_index=True)
O["expiry"] = O.expiry.astype(str).str[:10]; O["m"] = O.m.astype(int)
assert O.d.max() <= "2023-12-31"
CATS = sorted(O.d.unique()); DI = {d: i for i, d in enumerate(CATS)}
O["di"] = pd.Categorical(O.d, categories=CATS).codes.astype("int32"); O["m"] = O.m.astype("int16"); O["close"] = O.close.astype("float32")
O = O.sort_values(["expiry", "strike", "right", "di", "m"]).reset_index(drop=True)
BDTE = {}   # (d, b) -> expiry
dte = pd.concat([pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "expiry", "bdte"]).drop_duplicates() for y in range(2018, 2024)])
for r in dte.itertuples():
    BDTE[(r.d, int(r.bdte))] = str(r.expiry)[:10]
LEG = {k: g[["di", "m", "close"]].to_numpy(np.float64) for k, g in O.groupby(["expiry", "strike", "right"], sort=False)}
DAY0 = set(O[O.expiry == O.d].d.unique())
del O


def series(key, d):
    a = LEG.get(key)
    if a is None:
        return None
    i = DI.get(d)
    if i is None:
        return None
    lo, hi = np.searchsorted(a[:, 0], i, "left"), np.searchsorted(a[:, 0], i, "right")
    return a[lo:hi] if hi > lo else None


def last_in(key, d, lo, hi):
    x = series(key, d)
    if x is None:
        return None
    x = x[(x[:, 1] >= lo) & (x[:, 1] < hi)]
    return float(x[-1, 2]) if len(x) else None


def intrinsic(key, d):
    S = spot(d, 954); k, r = key[1], key[2]
    return max(S - k, 0.0) if r == "C" else max(k - S, 0.0)


def exit_val(key, d):
    v = last_in(key, d, 950, 955)
    if v is None:
        v = last_in(key, d, 570, 955)
    return v if v is not None else intrinsic(key, d)


def minute_path(key, d, p0):
    """last-known price each minute 600..954 on day d, starting from the entry price p0"""
    x = series(key, d); out = np.full(355, p0)
    if x is not None:
        x = x[(x[:, 1] >= 600) & (x[:, 1] < 955)]
        for m_, c_ in zip(x[:, 1].astype(int), x[:, 2]):
            out[m_ - 600:] = c_
    return out


def buy_usd(legs, p_in, p_out):
    cost = sum((p + SL) * 100 + FEE for p in p_in)
    proc = sum(((v - SL) * 100 - FEE) if v - SL >= 0.05 else 0.0 for v in p_out)
    return proc - cost


def sell_usd(legs, p_in, p_out):   # legs sign -1 = sold, +1 = bought
    usd = 0.0
    for (key, sg), p, v in zip(legs, p_in, p_out):
        if sg < 0:
            usd += (p - SL) * 100 - FEE - (((v + SL) * 100 + FEE) if v >= 0.05 else 0.0)
        else:
            usd += -((p + SL) * 100 + FEE) + ((((v - SL) * 100 - FEE)) if v - SL >= 0.05 else 0.0)
    return usd


g = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "gx_net_open"]).drop_duplicates("night")
GX = dict(zip(g.night, g.gx_net_open))
POS = {d: i for i, d in enumerate(DAYS)}
rows, skip = [], {}
for e in sorted(GX):
    if e not in POS or e > VAL_END:
        continue
    side = "BUY" if GX[e] < 0 else "SELL"
    S = spot(e, 599)
    if S is None:
        continue
    K = float(round(S))
    for b in (0, 1, 2, 3, 5):
        ex = e if b == 0 else BDTE.get((e, b))
        if ex is None or (b == 0 and e not in DAY0):
            skip[f"b{b} no expiry"] = skip.get(f"b{b} no expiry", 0) + 1; continue
        c = last_in((ex, K, "C"), e, 595, 600); p = last_in((ex, K, "P"), e, 595, 600)
        if c is None or p is None:
            skip[f"b{b} no ATM"] = skip.get(f"b{b} no ATM", 0) + 1; continue
        w = max(1.0, float(round(0.5 * (c + p))))
        if side == "BUY":
            structs = {"straddle": [((ex, K, "C"), 1), ((ex, K, "P"), 1)],
                       "strangle": [((ex, K + w, "C"), 1), ((ex, K - w, "P"), 1)]}
        else:
            structs = {"ironfly": [((ex, K, "C"), -1), ((ex, K, "P"), -1), ((ex, K + 2 * w, "C"), 1), ((ex, K - 2 * w, "P"), 1)],
                       "condor": [((ex, K + w, "C"), -1), ((ex, K - w, "P"), -1), ((ex, K + 2 * w, "C"), 1), ((ex, K - 2 * w, "P"), 1)]}
        for sname, legs in structs.items():
            p_in = [last_in(k, e, 595, 600) for k, _ in legs]
            if any(v is None for v in p_in):
                skip[f"{sname} b{b} leg missing"] = skip.get(f"{sname} b{b} leg missing", 0) + 1; continue
            f = buy_usd if side == "BUY" else sell_usd
            # X1 same day
            out1 = [exit_val(k, e) for k, _ in legs]
            res = {"X1": (f(legs, p_in, out1), e)}
            # X2 take profit same day
            paths = np.array([minute_path(k, e, p0) for (k, _), p0 in zip(legs, p_in)])
            if side == "BUY":
                hit = np.nonzero(paths.sum(0)[1:] >= 1.5 * sum(p_in))[0]
            else:
                sg = np.array([s_ for _, s_ in legs]); val = -(sg[:, None] * paths).sum(0); cr0 = val[0]
                hit = np.nonzero(val[1:] <= 0.5 * cr0)[0] if cr0 > 0 else np.array([], int)
            res["X2"] = (f(legs, p_in, list(paths[:, hit[0] + 1])), e) if len(hit) else res["X1"]
            # X3 hold to the expiry day
            if b >= 1 and spot(ex, 954) is None:
                skip["X3 expiry day without SPY data"] = skip.get("X3 expiry day without SPY data", 0) + 1
            elif b >= 1:
                res["X3"] = (f(legs, p_in, [exit_val(k, ex) for k, _ in legs]), ex)
            for xn, (usd, xd) in res.items():
                rows.append(dict(night=e, exit_day=xd, side=side, b=b, struct=sname, exit=xn, usd=usd,
                                 cfg=f"{side} {sname} b{b} {xn}"))
R = pd.DataFrame(rows); R.to_parquet(HERE / "gex_structure_rows.parquet")
T = R[R.exit_day <= TRAIN_END]; V = R[(R.night > TRAIN_END) & (R.exit_day <= VAL_END)]
assert len(R.cfg.unique()) == NTR, R.cfg.nunique()
out = [f"skips: {skip}", f"configs {R.cfg.nunique()}, train rows {len(T)}, nights {T.night.nunique()}", ""]
tab = T.groupby("cfg").usd.agg(["size", "mean", "median"]).sort_values("mean", ascending=False)
out.append("TRAIN table ($ a trade, one structure):")
out += [f"  {c:30s} n {int(r['size']):4d}  mean {r['mean']:+8.2f}  median {r['median']:+8.2f}" for c, r in tab.iterrows()]
passed = []
for c in tab.index:
    ok, lines = score(T[T.cfg == c].sort_values("night"), c, NTR)
    if tab.loc[c, "mean"] > 0:
        out += lines
    if ok:
        passed.append(c)
out.append(f"\nTRAIN passes: {passed if passed else 'none'}")
for c in passed:
    v = V[V.cfg == c]
    out.append(f"VALIDATION {c}: n {len(v)}, mean ${v.usd.mean():+.2f} -> {'PASS' if len(v) and v.usd.mean() > 0 else 'FAIL'}")
print("\n".join(out)); (HERE / "gex_structure_search.log").write_text("\n".join(out) + "\n")
