#!/usr/bin/env python3
"""PREREG_2026-12-05_t-trades-reversal-exit_v1.md: book T's trades (Jan 2022 - Oct 2025) priced as same-day options with
A = T's own exit, B = the owner's reversal sign against the position (or 50% loss cap, or 15:55), C = A or the sign, whichever first.
SPY bars END-labelled (j = m - 571); option bars START-labelled (mi = minutes after 09:30); a decision at the close of SPY bar m trades in option bar mi = m - 570.
Writes rx_out/rx_result.json and rx_out/rx_trades.parquet."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
import v3_opt as V
OUT = os.path.join(HERE, "rx_out"); FEE = V.FEE; CAP = 0.50; LAST_M = 955
T = pd.read_parquet(os.path.join(OUT, "t_trades.parquet")); T = T[HO.keep(T["date_int"].to_numpy())].reset_index(drop=True)
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[r["di"] >= 20220101]
px = LC.Px(r)
O = r.pivot_table(index="di", columns="m", values="open").reindex(index=px.days, columns=range(571, 961)).to_numpy(float); C = px.CM


def sign_at(o, c, j, ent_j, side):
    """Reversal sign against the position at the close of bar j, using bars <= j only."""
    w = c[max(0, j - 19):j + 1]
    if np.isfinite(w).sum() < 10 or not np.isfinite(c[j]): return False
    if not side * (c[j] - np.nanmean(w)) < 0: return False                       # close on the wrong side of the 1-minute middle line
    for b in range(max(ent_j + 1, j - 4), j + 1):
        body = c[b] - o[b]
        if not np.isfinite(body) or not side * body < 0: continue                # a candle against the position
        pb = np.abs(c[max(0, b - 20):b] - o[max(0, b - 20):b])
        if np.isfinite(pb).sum() >= 10 and abs(body) >= 2.0 * np.nanmean(pb): return True
    return False


def money(fin, fout): return (fout - fin - FEE) / fin


rows, drops, mv_bad, rng = [], {}, 0, np.random.default_rng(20261205)
la_cases, la_bad = 0, 0
for t in T.itertuples():
    d, side, em, xm = int(t.date_int), int(t.side), int(t.ent_m), int(t.ex_m)
    if d not in px.row: drops["no_spy_day"] = drops.get("no_spy_day", 0) + 1; continue
    k = px.row[d]; o, c = O[k], C[k]; ej, xj = em - 571, xm - 571
    mv = side * (c[xj] / c[ej] - 1.0) * 68000.0
    if not abs(mv - t.mv_c) < 0.5: mv_bad += 1
    Z = V.day(d)
    if Z is None: drops["no_option_file"] = drops.get("no_option_file", 0) + 1; continue
    mi_in = em - 570; S = float(c[ej]); pk = V.pick(Z, S, side, mi_in)
    if pk is None: drops["no_contract"] = drops.get("no_contract", 0) + 1; continue
    i = pk[0]; K = float(Z["strike"][i]); e = V.entry(Z, i, mi_in)
    if e is None: drops["no_entry_print"] = drops.get("no_entry_print", 0) + 1; continue
    p_in, f_in = e; spy_close = float(c[389])
    xa = V.exit_(Z, i, xm - 570, K, side, spy_close)
    bm, breason, cm = None, "close", None                                       # B: first sign / cap / 15:55; C: first sign or T's exit
    for m in range(em + 1, LAST_M + 1):
        j = m - 571; sg = sign_at(o, c, j, ej, side)
        if cm is None and (sg or m == xm): cm = m
        if bm is None:
            lp = V.last_print(Z, i, m - 570)
            if lp is not None and lp <= CAP * f_in: bm, breason = m, "cap"
            elif sg: bm, breason = m, "reversal"
            elif m == LAST_M: bm, breason = m, "close"
            if bm is not None and la_cases < 300 and rng.random() < 0.3:     # look-ahead test: spoil every price after bar j
                o2, c2 = o.copy(), c.copy(); o2[j + 1:] = np.nan; c2[j + 1:] = np.nan
                for jj in range(max(ej + 1, j - 3), j + 1):
                    la_cases += 1; la_bad += int(sign_at(o, c, jj, ej, side) != sign_at(o2, c2, jj, ej, side))
        if bm is not None and cm is not None: break
    if bm is None: bm, breason = min(em + 1, 959), "close"
    if cm is None: cm = xm
    xb = V.exit_(Z, i, bm - 570, K, side, spy_close); xc = V.exit_(Z, i, cm - 570, K, side, spy_close)
    rows.append(dict(date_int=d, year=d // 10000, side=side, ent_m=em, ex_a=xm, ex_b=bm, ex_c=cm, b_reason=breason,
                     A_p=money(p_in, xa[0]), A_f=money(f_in, xa[1]), B_p=money(p_in, xb[0]), B_f=money(f_in, xb[1]),
                     C_p=money(p_in, xc[0]), C_f=money(f_in, xc[1]), spyA_bp=mv / 6.8, spyB_bp=side * (c[bm - 571] / c[ej] - 1.0) * 1e4, prem=f_in))
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "rx_trades.parquet"))
assert la_bad == 0, f"look-ahead test failed {la_bad} of {la_cases}"


def boot_lb(x, days, n=5000, q=5.0):
    g = pd.Series(x).groupby(days); s, cnt = g.sum().to_numpy(), g.size().to_numpy(); b = np.random.default_rng(7)
    idx = b.integers(0, len(s), size=(n, len(s))); return float(np.percentile(s[idx].sum(1) / cnt[idx].sum(1), q))


res = {"trades_in": int(len(T)), "priced": int(len(R)), "drops": drops, "mv_check_mismatch": mv_bad, "lookahead_cases": la_cases, "lookahead_bad": la_bad,
       "b_reason_share": R["b_reason"].value_counts(normalize=True).round(3).to_dict(),
       "median_hold_A": float((R["ex_a"] - R["ent_m"]).median()), "median_hold_B": float((R["ex_b"] - R["ent_m"]).median()), "median_hold_C": float((R["ex_c"] - R["ent_m"]).median()),
       "median_premium": float(R["prem"].median())}
for f in ("p", "f"):
    dlt = (R[f"B_{f}"] - R[f"A_{f}"]).to_numpy()
    res[f"fill_{f}"] = {"A_mean": float(R[f"A_{f}"].mean()), "B_mean": float(R[f"B_{f}"].mean()), "C_mean": float(R[f"C_{f}"].mean()),
                        "B_minus_A_mean": float(dlt.mean()), "B_minus_A_lb5_dayboot": boot_lb(dlt, R["date_int"].to_numpy()),
                        "by_year": {int(y): {"A": float(g[f"A_{f}"].mean()), "B": float(g[f"B_{f}"].mean()), "C": float(g[f"C_{f}"].mean()), "B_minus_A": float((g[f"B_{f}"] - g[f"A_{f}"]).mean()), "n": int(len(g))} for y, g in R.groupby("year")}}
res["spy_bp"] = {"A": float(R["spyA_bp"].mean()), "B": float(R["spyB_bp"].mean())}
yrs = [res["fill_p"]["by_year"][y]["B_minus_A"] > 0 for y in (2022, 2023, 2024, 2025) if y in res["fill_p"]["by_year"]]
yrs_f = [res["fill_f"]["by_year"][y]["B_minus_A"] > 0 for y in (2022, 2023, 2024, 2025) if y in res["fill_f"]["by_year"]]
res["B_better"] = bool(all(res[f"fill_{f}"]["B_minus_A_mean"] > 0 and res[f"fill_{f}"]["B_minus_A_lb5_dayboot"] > 0 for f in ("p", "f")) and sum(yrs) >= 3 and sum(yrs_f) >= 3)
json.dump(res, open(os.path.join(OUT, "rx_result.json"), "w"), indent=1)
print("written rx_out/rx_result.json; priced", len(R), "of", len(T), "| drops", drops, "| mv mismatches", mv_bad, "| look-ahead", la_bad, "of", la_cases, flush=True)
