#!/usr/bin/env python3
"""PREREG_2026-12-05_engulf5-veto-and-exit_v1.md: the owner's 5-minute engulfing (and the 5-minute failed extreme) as a veto at entry and as an exit,
on book T's 985 trades and N6's 907 gate trades, priced as same-day ATM options (fair and pessimistic fills).
SPY 1-minute bars END-labelled (j = m - 571); 5-minute candle ending at e = bars e-4..e; option bar after a decision at the close of bar m is mi = m - 570.
Writes en_out/en_result.json and en_out/en_trades.parquet."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
import v3_opt as V
OUT = os.path.join(HERE, "en_out"); os.makedirs(OUT, exist_ok=True); FEE = V.FEE; CAP = 0.50; LAST_M = 955
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[r["di"] >= 20220101]; assert not r.duplicated(["di", "m"]).any()
px = LC.Px(r); C, H, L = px.CM, px.HM, px.LM
O = r.pivot(index="di", columns="m", values="open").reindex(index=px.days, columns=range(571, 961)).to_numpy(float)

# ---- trades of both books
T = pd.read_parquet(os.path.join(HERE, "rx_out", "t_trades.parquet")); T = T[HO.keep(T["date_int"].to_numpy()) & (T["date_int"] >= 20220101) & (T["date_int"] <= 20251031)]
assert len(T) == 985
trades = [dict(book="T", d=int(t.date_int), side=int(t.side), em=int(t.ent_m), xm=int(t.ex_m), mv=float(t.mv_c)) for t in T.itertuples()]
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); G = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); assert len(G) == 907
row = {(int(a), int(b)): k for k, (a, b, s) in enumerate(zip(D["dec_dt"], D["dec_tm"], D["dec_sym"])) if s == 0}
for g in G.itertuples():
    k = row[(int(g.date), int(g.tm))]; a = int(g.action); assert a in (1, 5)
    trades.append(dict(book="N6", d=int(g.date), side=1 if a == 1 else -1, em=int(D["dec_entm"][k]), xm=int(D["Y_exm"][k, a]), mv=float(D["Y_moves"][k, a])))
trades = [t for t in trades if HO.keep(np.array([t["d"]]))[0] and t["d"] <= 20251119]
assert sum(t["book"] == "N6" for t in trades) == 907, "N6 trades outside allowed dates"


def candle(o, h, l, c, e):
    j1 = e - 571; j0 = j1 - 4
    if j0 < 0 or j1 >= o.size: return None
    sl = slice(j0, j1 + 1)
    if not all(np.isfinite(a[sl]).all() for a in (o, h, l, c)): return None                  # all five bars complete (Amendment 1)
    return o[j0], h[sl].max(), l[sl].min(), c[j1]


def engulf_against(cur, prev, side):
    if cur is None or prev is None or cur[3] == cur[0] or prev[3] == prev[0]: return False
    cg, pg = cur[3] > cur[0], prev[3] > prev[0]
    if cg == pg: return False
    if not (cg if side < 0 else not cg): return False                            # green against a put, red against a call
    bh, bl, ph, pl = max(cur[0], cur[3]), min(cur[0], cur[3]), max(prev[0], prev[3]), min(prev[0], prev[3])
    return bh >= ph and bl <= pl and (bh > ph or bl < pl)


def failed_ext(cur, prevs, side):
    if cur is None or any(p is None for p in prevs): return False
    if side < 0: old = min(p[2] for p in prevs); return bool(cur[2] < old and cur[3] > old)
    old = max(p[1] for p in prevs); return bool(cur[1] > old and cur[3] < old)


def veto(o, h, l, c, em, side):
    e = em - (em % 5); cur = candle(o, h, l, c, e); prevs = [candle(o, h, l, c, e - 5 * q) for q in (1, 2, 3)]
    return engulf_against(cur, prevs[0], side), failed_ext(cur, prevs, side)


def engulf_end(o, h, l, c, e, side): return engulf_against(candle(o, h, l, c, e), candle(o, h, l, c, e - 5), side)


def last_px(Zb, i, m, mi_in):
    for x in range(m - 571, mi_in - 1, -1):
        b = Zb[i, x]
        if np.isfinite(b[1]): return float((b[1] + b[2]) / 2)
    return None


def money(fin, fout): return (fout - fin - FEE) / fin


rows, drops, mv_bad, la_bad, la_n, pc_changed, cand, real_bad, real_n = [], {}, {"T": 0, "N6": 0}, 0, 0, 0, [], 0, 0
def drop(k): drops[k] = drops.get(k, 0) + 1
for t in trades:
    d, side, em, xm, bk = t["d"], t["side"], t["em"], t["xm"], t["book"]
    assert d in px.row, f"missing SPY day {d}"
    k = px.row[d]; o, h, l, c = O[k], H[k], L[k], C[k]; ej = em - 571
    if not abs(side * (c[xm - 571] / c[ej] - 1.0) * 68000.0 - t["mv"]) < 0.5: mv_bad[bk] += 1
    e5, v2 = veto(o, h, l, c, em, side)
    h2, l2, c2, o2 = h.copy(), l.copy(), c.copy(), o.copy()
    for a in (h2, l2, c2, o2): a[ej + 1:] = np.nan
    la_bad += int((e5, v2) != veto(o2, h2, l2, c2, em, side)); la_n += 1
    pc_changed += int(veto(o, h, l, c, em + 5, side) != (e5, v2))
    if em >= LAST_M or xm <= em: drop("late_or_bad_times"); continue
    Z = V.day(d)
    if Z is None: drop("no_option_file"); continue
    mi_in = em - 570; S = float(c[ej])
    if not np.isfinite(S): drop("no_spy_price"); continue
    pk = V.pick(Z, S, side, mi_in)
    if pk is None: drop("no_contract"); continue
    i = pk[0]; K = float(Z["strike"][i]); e = V.entry(Z, i, mi_in)
    if e is None: drop("no_entry_print"); continue
    p_in, f_in = e
    if not (p_in > 0 and f_in > 0): drop("zero_premium"); continue
    spy_close = float(c[389]); Zb = Z["bars"]
    xa = V.exit_(Z, i, xm - 570, K, side, spy_close)
    first_e = em + (5 - em % 5) if em % 5 else em + 5
    xe = next((ee for ee in range(first_e, xm, 5) if engulf_end(o, h, l, c, ee, side)), None); xmX = xe if xe is not None else xm
    def x5(ref):                                                                # X5-only: cap against each leg's own entry price / engulfing / 15:55 (Amendment 1)
        for m in range(em + 1, LAST_M + 1):
            lp = last_px(Zb, i, m, mi_in)
            if lp is not None and lp <= CAP * ref: return m, "cap"
            if m % 5 == 0 and engulf_end(o, h, l, c, m, side): return m, "engulf"
        return LAST_M, "close"
    (xo_mp, xo_rp), (xo_m, xo_r) = x5(p_in), x5(f_in)
    xx = V.exit_(Z, i, xmX - 570, K, side, spy_close); xo = V.exit_(Z, i, xo_m - 570, K, side, spy_close); xop = V.exit_(Z, i, xo_mp - 570, K, side, spy_close)
    if xe is not None:                                                          # realised early exit recomputed with every price after its candle spoiled
        o3, h3, l3, c3 = o.copy(), h.copy(), l.copy(), c.copy()
        for z in (o3, h3, l3, c3): z[xe - 571 + 1:] = np.nan
        real_bad += int(next((ee for ee in range(first_e, xm, 5) if engulf_end(o3, h3, l3, c3, ee, side)), None) != xe); real_n += 1
    cand.append((k, em, xm, side))
    rows.append(dict(book=bk, date_int=d, year=d // 10000, side=side, ent_m=em, ex_own=xm, ex_X=xmX, X_early=xe is not None, fill_m_own=xa[2], fill_m_X=xx[2], ex_X5=xo_m, X5_reason=xo_r,
                     E5=e5, V2=v2, VC=e5 or v2, A_p=money(p_in, xa[0]), A_f=money(f_in, xa[1]), X_p=money(p_in, xx[0]), X_f=money(f_in, xx[1]),
                     X5_p=money(p_in, xop[0]), X5_f=money(f_in, xo[1]), spy_own_bp=t["mv"] / 6.8, prem=f_in))
if mv_bad != {"T": 0, "N6": 0}: raise RuntimeError(f"stored move check failed {mv_bad}")
if la_bad != 0 or pc_changed == 0: raise RuntimeError(f"veto look-ahead {la_bad}, positive control {pc_changed}")
rng = np.random.default_rng(20261205); xla, xn = 0, 0                                # exit look-ahead: 300 decisions the trade really faced (candle ends inside its holding time)
live = [(k, em, xm, side) for (k, em, xm, side) in cand if (em // 5 + 1) * 5 < xm]
while xn < 300:
    k, em, xm, side = live[int(rng.integers(len(live)))]; ee = int(rng.integers(em // 5 + 1, (xm - 1) // 5 + 1)) * 5; j = ee - 571; xn += 1
    o, h, l, c = O[k], H[k], L[k], C[k]; a = engulf_end(o, h, l, c, ee, side)
    h2, l2, c2, o2 = h.copy(), l.copy(), c.copy(), o.copy()
    for z in (h2, l2, c2, o2): z[j + 1:] = np.nan
    xla += int(a != engulf_end(o2, h2, l2, c2, ee, side))
if xla != 0 or real_bad != 0 or xn != 300: raise RuntimeError(f"exit look-ahead failed {xla} of {xn}, realised exits {real_bad} of {real_n}")
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "en_trades.parquet"))


def boot_kept_minus_all(x, vt, days, n=5000, q=5.0):
    s = pd.DataFrame(dict(x=x, k=np.where(vt, np.nan, x), d=days)); g = s.groupby("d")
    sa, na, sk, nk = g["x"].sum().to_numpy(), g["x"].count().to_numpy(), g["k"].sum().to_numpy(), g["k"].count().to_numpy()
    i = np.random.default_rng(7).integers(0, len(sa), (n, len(sa))); nks = nk[i].sum(1); ok = nks > 0
    return float(np.percentile(sk[i].sum(1)[ok] / nks[ok] - sa[i].sum(1)[ok] / na[i].sum(1)[ok], q)) if ok.any() else None


def boot_mean(x, days, n=5000, q=5.0):
    g = pd.Series(x).groupby(days); s, cnt = g.sum().to_numpy(), g.count().to_numpy(); i = np.random.default_rng(7).integers(0, len(s), (n, len(s)))
    return float(np.percentile(s[i].sum(1) / cnt[i].sum(1), q))


def veto_block(M, v):
    vt = M[v].to_numpy(bool); out = {"vetoed": int(vt.sum()), "of": int(len(M))}
    for f in ("p", "f"):
        x = M[f"A_{f}"].to_numpy()
        out[f"fill_{f}"] = {"all": float(x.mean()), "kept": float(x[~vt].mean()) if (~vt).any() else None, "vetoed": float(x[vt].mean()) if vt.any() else None,
                            "kept_minus_all_lb5": boot_kept_minus_all(x, vt, M["date_int"].to_numpy()),
                            "by_year": {int(y): {"kept": float(g.loc[~g[v], f"A_{f}"].mean()) if (~g[v]).any() else None, "vetoed": float(g.loc[g[v], f"A_{f}"].mean()) if g[v].any() else None, "n_vetoed": int(g[v].sum())} for y, g in M.groupby("year")}}
    return out


def exit_block(M, col):
    out = {}
    for f in ("p", "f"):
        dlt = (M[f"{col}_{f}"] - M[f"A_{f}"]).to_numpy()
        out[f"fill_{f}"] = {"own": float(M[f"A_{f}"].mean()), col: float(M[f"{col}_{f}"].mean()), "diff": float(dlt.mean()), "diff_lb5": boot_mean(dlt, M["date_int"].to_numpy()),
                            "by_year": {int(y): float((g[f"{col}_{f}"] - g[f"A_{f}"]).mean()) for y, g in M.groupby("year")}}
    return out


res = {"trades": {"T": sum(t["book"] == "T" for t in trades), "N6": 907}, "priced": {b: int((R["book"] == b).sum()) for b in ("T", "N6")}, "drops": drops,
       "lookahead_veto_bad": la_bad, "lookahead_exit_bad": xla, "lookahead_exit_cases": xn, "realised_exit_recheck": [real_bad, real_n], "positive_control_changed": pc_changed, "mv_check": mv_bad,
       "X_early_share": round(float(R["X_early"].mean()), 3), "X5_reason_share": R["X5_reason"].value_counts(normalize=True).round(3).to_dict(),
       "median_fill_hold": {"own": float((R["fill_m_own"] + 570 - R["ent_m"]).median()), "X": float((R["fill_m_X"] + 570 - R["ent_m"]).median())}, "median_hold": {"own": float((R["ex_own"] - R["ent_m"]).median()), "X": float((R["ex_X"] - R["ent_m"]).median()), "X5": float((R["ex_X5"] - R["ent_m"]).median())}}
res["veto"] = {v: {"pooled": veto_block(R, v), "T": veto_block(R[R["book"] == "T"], v), "N6": veto_block(R[R["book"] == "N6"], v)} for v in ("VC", "E5", "V2")}
res["exit"] = {x: {"pooled": exit_block(R, x), "T": exit_block(R[R["book"] == "T"], x), "N6": exit_block(R[R["book"] == "N6"], x)} for x in ("X", "X5")}
P = res["veto"]["VC"]["pooled"]; yv = [y for y, v in P["fill_f"]["by_year"].items() if v["vetoed"] is not None]
res["VC_helps"] = bool(P["vetoed"] >= 40 and all(P[f"fill_{q}"]["kept"] is not None and P[f"fill_{q}"]["kept"] > P[f"fill_{q}"]["all"] and P[f"fill_{q}"]["kept_minus_all_lb5"] is not None and P[f"fill_{q}"]["kept_minus_all_lb5"] > 0 for q in ("p", "f"))
                       and sum(P["fill_f"]["by_year"][y]["kept"] is not None and P["fill_f"]["by_year"][y]["vetoed"] < P["fill_f"]["by_year"][y]["kept"] for y in yv) >= 3)
X = res["exit"]["X"]["pooled"]
res["X_better"] = bool(all(X[f"fill_{q}"]["diff"] > 0 and X[f"fill_{q}"]["diff_lb5"] > 0 for q in ("p", "f")) and sum(X["fill_f"]["by_year"].get(y, -1) > 0 for y in (2022, 2023, 2024, 2025)) >= 3)
json.dump(res, open(os.path.join(OUT, "en_result.json"), "w"), indent=1)
print("written en_out/en_result.json | priced", res["priced"], "| drops", drops, "| look-ahead", la_bad, xla, "| pc", pc_changed, "| VC vetoed", P["vetoed"], flush=True)
