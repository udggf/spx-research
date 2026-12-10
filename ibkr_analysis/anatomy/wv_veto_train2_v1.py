#!/usr/bin/env python3
"""PREREG_2026-12-05_t-trades-wick-veto_v1.md: the owner's wick veto on book T's trades. V1 = 1-minute failed new 15-minute extreme against the trade in
the last 3 bars up to the entry bar; V2 = the same on the last complete 5-minute candle against the 3 before. SPY bars END-labelled (j = m - 571).
Reads rx_out/t_trades.parquet (all 985) and rx_out/rx_trades.parquet (852 priced, T's own exit). Writes wv_out/wv_result.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
OUT = os.path.join(HERE, "wv_out"); os.makedirs(OUT, exist_ok=True)
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[r["di"] >= 20220101]
assert not r.duplicated(["di", "m"]).any()
px = LC.Px(r); C, H, L = px.CM, px.HM, px.LM


def v1(h, l, c, ej, side):
    for b in range(max(15, ej - 2), ej + 1):
        if side < 0:
            w = l[b - 15:b]
            if not np.isfinite(w).all(): continue
            old = w.min()
            if l[b] < old and c[b] > old: return True
        else:
            w = h[b - 15:b]
            if not np.isfinite(w).all(): continue
            old = w.max()
            if h[b] > old and c[b] < old: return True
    return False


def v2(h, l, c, em, side):
    e = em - (em % 5)                                                            # last 5-minute candle ends at minute e <= em (END-labelled)
    def cnd(end):                                                                # candle = bars end-4 .. end
        j1 = end - 571; j0 = j1 - 4
        if j0 < 0: return None
        hh, ll = h[j0:j1 + 1], l[j0:j1 + 1]
        if not (np.isfinite(hh).all() and np.isfinite(ll).all() and np.isfinite(c[j1])): return None
        return hh.max(), ll.min(), c[j1]
    cur = cnd(e); prev = [cnd(e - 5 * q) for q in (1, 2, 3)]
    if cur is None or any(p is None for p in prev): return False
    if side < 0:
        old = min(p[1] for p in prev); return bool(cur[1] < old and cur[2] > old)
    old = max(p[0] for p in prev); return bool(cur[0] > old and cur[2] < old)


T = pd.read_parquet(os.path.join(HERE, "rx_out", "t_trades.parquet")); T = T[HO.keep(T["date_int"].to_numpy()) & (T["date_int"] >= 20220101) & (T["date_int"] <= 20251031)].reset_index(drop=True)
P = pd.read_parquet(os.path.join(HERE, "rx_out", "rx_trades.parquet"))
assert set(T["side"].unique()) <= {-1, 1} and len(T) == 985, (len(T), set(T["side"].unique()))
rows, la_bad, pc_changed = [], 0, 0
for t in T.itertuples():
    d, side, em = int(t.date_int), int(t.side), int(t.ent_m)
    assert d in px.row, f"missing SPY day {d}"
    k = px.row[d]; h, l, c = H[k], L[k], C[k]; ej = em - 571
    a1, a2 = v1(h, l, c, ej, side), v2(h, l, c, em, side)
    h2, l2, c2 = h.copy(), l.copy(), c.copy(); h2[ej + 1:] = np.nan; l2[ej + 1:] = np.nan; c2[ej + 1:] = np.nan
    la_bad += int((a1, a2) != (v1(h2, l2, c2, ej, side), v2(h2, l2, c2, em, side)))
    pc_changed += int(v1(h, l, c, ej + 1, side) != a1)                         # positive control: one bar later must change some vetoes
    rows.append(dict(date_int=d, ent_m=em, side=side, V1=a1, V2=a2, spy_bp=float(t.mv_c) / 6.8))
assert la_bad == 0, f"look-ahead failed on {la_bad}"
A = pd.DataFrame(rows); M = P.merge(A[["date_int", "ent_m", "side", "V1", "V2"]], on=["date_int", "ent_m", "side"], how="left", validate="one_to_one")
assert M[["V1", "V2"]].notna().all().all() and len(M) == len(P) == 852 and len(A) == 985 and pc_changed > 0


def boot_lb_diff(x, vt, days, n=5000, q=5.0):
    """Day-clustered bootstrap of (kept mean - all-trade mean): resample days once, recompute both means (Amendment 1)."""
    s = pd.DataFrame(dict(x=x, k=np.where(vt, np.nan, x), d=days)).dropna(subset=["x"]); g = s.groupby("d")
    sa, na, sk, nk = g["x"].sum().to_numpy(), g["x"].count().to_numpy(), g["k"].sum().to_numpy(), g["k"].count().to_numpy()
    i = np.random.default_rng(7).integers(0, len(sa), (n, len(sa))); nks = nk[i].sum(1); ok = nks > 0
    if not ok.any(): return None
    return float(np.percentile((sk[i].sum(1)[ok] / nks[ok]) - sa[i].sum(1)[ok] / na[i].sum(1)[ok], q))


res = {"trades_all": int(len(A)), "priced": int(len(M)), "lookahead_bad": la_bad, "positive_control_changed": pc_changed, "veto_count_basis": "priced 852 for the 40-trade floor; spy_bp_all985 over all 985"}
for v in ("V1", "V2"):
    vt = M[v].astype(bool).to_numpy(); R = {"vetoed": int(vt.sum()), "vetoed_puts": int((vt & (M["side"] < 0)).sum()), "vetoed_calls": int((vt & (M["side"] > 0)).sum())}
    for f in ("p", "f"):
        x = M[f"A_{f}"].to_numpy(); allm = float(x.mean())
        R[f"fill_{f}"] = {"all": allm, "kept": float(x[~vt].mean()) if (~vt).any() else None, "vetoed": float(x[vt].mean()) if vt.any() else None,
                          "kept_minus_all_lb5": boot_lb_diff(x, vt, M["date_int"].to_numpy()),
                          "by_year": {int(y): {"kept": float(g.loc[~g[v].astype(bool), f"A_{f}"].mean()), "vetoed": float(g.loc[g[v].astype(bool), f"A_{f}"].mean()) if g[v].any() else None, "n_vetoed": int(g[v].sum())} for y, g in M.assign(year=M["date_int"] // 10000).groupby("year")}}
    va = A[v].astype(bool).to_numpy(); R["spy_bp_all985"] = {"kept": float(A.loc[~va, "spy_bp"].mean()), "vetoed": float(A.loc[va, "spy_bp"].mean()) if va.any() else None, "n_vetoed": int(va.sum())}
    res[v] = R
f = res["V1"]["fill_f"]["by_year"]; yrs = [y for y in (2022, 2023, 2024, 2025) if y in f and f[y]["vetoed"] is not None]
res["V1_helps"] = bool(res["V1"]["vetoed"] >= 40 and all((res["V1"][f"fill_{q}"]["kept"] or -9) > res["V1"][f"fill_{q}"]["all"] and (res["V1"][f"fill_{q}"]["kept_minus_all_lb5"] or -9) > 0 for q in ("p", "f"))
                       and sum(f[y]["vetoed"] < f[y]["kept"] for y in yrs) >= 3)
json.dump(res, open(os.path.join(OUT, "wv_result.json"), "w"), indent=1)
print("written wv_out/wv_result.json | trades", len(A), "priced", len(M), "| look-ahead bad", la_bad, "| vetoed V1", res["V1"]["vetoed"], "V2", res["V2"]["vetoed"], flush=True)
