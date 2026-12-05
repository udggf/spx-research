#!/usr/bin/env python3
"""PREREG_2026-12-05_t-trades-reversal-exit_v1.md (+ Amendment 1 after the Qwen / Kimi audits): book T's trades (Jan 2022 - Oct 2025) priced as same-day
options with A = T's own exit, B = the owner's reversal sign against the position (or 50% loss cap, or 15:55), C = A or the sign, whichever first.
SPY bars END-labelled (j = m - 571); option bars START-labelled (mi = minutes after 09:30); a decision at the close of SPY bar m (clock m) trades in
option bar mi = m - 570; option bars known at clock m are mi <= m - 571. Writes rx_out/rx_result.json and rx_out/rx_trades.parquet."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
import v3_opt as V
OUT = os.path.join(HERE, "rx_out"); FEE = V.FEE; CAP = 0.50; LAST_M = 955
T = pd.read_parquet(os.path.join(OUT, "t_trades.parquet")); n_file, mean_file = len(T), float(T["mv_c"].mean())
T = T[HO.keep(T["date_int"].to_numpy()) & (T["date_int"] >= 20220101) & (T["date_int"] <= 20251031)].reset_index(drop=True)
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True); r = r[r["di"] >= 20220101]
assert not r.duplicated(["di", "m"]).any()
px = LC.Px(r)
O = r.pivot(index="di", columns="m", values="open").reindex(index=px.days, columns=range(571, 961)).to_numpy(float); C = px.CM


def sign_at(o, c, j, ent_j, side):
    """Reversal sign against the position at the close of bar j, using bars <= j only."""
    w = c[max(0, j - 19):j + 1]
    if np.isfinite(w).sum() < 10 or not np.isfinite(c[j]): return False
    if not side * (c[j] - np.nanmean(w)) < 0: return False                       # close on the wrong side of the 1-minute middle line
    for b in range(max(ent_j + 1, j - 4), j + 1):
        if b < 20: continue                                                       # the body baseline needs the 20 bars before (Amendment 1)
        body = c[b] - o[b]
        if not np.isfinite(body) or not side * body < 0: continue                # a candle against the position
        pb = np.abs(c[b - 20:b] - o[b - 20:b])
        if np.isfinite(pb).sum() == 20 and abs(body) >= 2.0 * pb.mean(): return True
    return False


def last_px(Zb, i, m, mi_in):
    """Last option price proxy (bar (high+low)/2) known at clock m, from the entry bar on (Amendment 1: no 15-minute window)."""
    for x in range(m - 571, mi_in - 1, -1):
        b = Zb[i, x]
        if np.isfinite(b[1]): return float((b[1] + b[2]) / 2)
    return None


def b_exit(o, c, Zb, i, em, ej, side, mi_in, ref):
    """B: first of loss cap (last price <= CAP * ref), reversal sign, 15:55. Returns (m, reason)."""
    for m in range(em + 1, LAST_M + 1):
        lp = last_px(Zb, i, m, mi_in)
        if lp is not None and lp <= CAP * ref: return m, "cap"
        if sign_at(o, c, m - 571, ej, side): return m, "reversal"
    return LAST_M, "close"


def money(fin, fout): return (fout - fin - FEE) / fin


rows, drops, mv_bad, cand = [], {}, 0, []
def drop(k): drops[k] = drops.get(k, 0) + 1
for t in T.itertuples():
    d, side, em, xm = int(t.date_int), int(t.side), int(t.ent_m), int(t.ex_m)
    if em >= LAST_M or xm <= em: drop("late_or_bad_times"); continue
    if d not in px.row: drop("no_spy_day"); continue
    k = px.row[d]; o, c = O[k], C[k]; ej, xj = em - 571, xm - 571
    mv = side * (c[xj] / c[ej] - 1.0) * 68000.0
    if not abs(mv - t.mv_c) < 0.5: mv_bad += 1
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
    bp_m, bp_r = b_exit(o, c, Zb, i, em, ej, side, mi_in, p_in)                # pessimistic leg: cap against the price paid at the high
    bf_m, bf_r = b_exit(o, c, Zb, i, em, ej, side, mi_in, f_in)                # fair leg: cap against the open
    cm = next((m for m in range(em + 1, xm + 1) if sign_at(o, c, m - 571, ej, side)), xm)
    sign_seen = cm < xm
    xbp = V.exit_(Z, i, bp_m - 570, K, side, spy_close); xbf = V.exit_(Z, i, bf_m - 570, K, side, spy_close); xc = V.exit_(Z, i, cm - 570, K, side, spy_close)
    cand.append((d, k, side, em, ej, mi_in, i, p_in, f_in))
    rows.append(dict(date_int=d, year=d // 10000, side=side, ent_m=em, ex_a=xm, ex_bp=bp_m, ex_bf=bf_m, ex_c=cm, bp_reason=bp_r, bf_reason=bf_r, sign_before_A=sign_seen,
                     A_p=money(p_in, xa[0]), A_f=money(f_in, xa[1]), B_p=money(p_in, xbp[0]), B_f=money(f_in, xbf[1]), C_p=money(p_in, xc[0]), C_f=money(f_in, xc[1]),
                     fillA=xa[3], fillB=xbf[3], lagA=xa[2] - (xm - 570), lagB=xbf[2] - (bf_m - 570),
                     spyA_bp=mv / 6.8, spyB_bp=side * (c[bf_m - 571] / c[ej] - 1.0) * 1e4, prem=f_in))
assert mv_bad == 0, f"mv_c check failed on {mv_bad} trades"
R = pd.DataFrame(rows); R.to_parquet(os.path.join(OUT, "rx_trades.parquet"))

# look-ahead test (Amendment 1): 300 random (trade, decision minute) pairs; spoil every SPY price after bar j and every option bar from mi = m - 570 on;
# the whole decision at m (cap with both references, sign) must be identical
rng = np.random.default_rng(20261205); la, la_bad = 0, 0
while la < 300:
    d, k, side, em, ej, mi_in, i, p_in, f_in = cand[int(rng.integers(len(cand)))]; m = int(rng.integers(em + 1, LAST_M + 1)); j = m - 571
    o, c = O[k], C[k]; Zb = V.day(d)["bars"]
    o2, c2 = o.copy(), c.copy(); o2[j + 1:] = np.nan; c2[j + 1:] = np.nan; Z2 = Zb.copy(); Z2[:, m - 570:, :] = np.nan
    a = (last_px(Zb, i, m, mi_in), sign_at(o, c, j, ej, side)); b = (last_px(Z2, i, m, mi_in), sign_at(o2, c2, j, ej, side))
    la += 1; la_bad += int(a != b)
assert la == 300 and la_bad == 0, f"look-ahead test failed {la_bad} of {la}"


def boot_lb(x, days, n=5000, q=5.0):
    s0 = pd.DataFrame(dict(x=x, d=days)).dropna(); g = s0.groupby("d")["x"]; s, cnt = g.sum().to_numpy(), g.count().to_numpy(); b = np.random.default_rng(7)
    idx = b.integers(0, len(s), size=(n, len(s))); return float(np.percentile(s[idx].sum(1) / cnt[idx].sum(1), q))


res = {"t_file_rows": n_file, "t_file_mean_c": round(mean_file, 2), "trades_in": int(len(T)), "priced": int(len(R)), "date_min": int(R["date_int"].min()), "date_max": int(R["date_int"].max()),
       "drops": drops, "mv_check_mismatch": mv_bad, "lookahead_cases": la, "lookahead_bad": la_bad,
       "bf_reason_share": R["bf_reason"].value_counts(normalize=True).round(3).to_dict(), "bp_reason_share": R["bp_reason"].value_counts(normalize=True).round(3).to_dict(),
       "sign_before_A_share": round(float(R["sign_before_A"].mean()), 3),
       "median_hold_A": float((R["ex_a"] - R["ent_m"]).median()), "median_hold_B_fair": float((R["ex_bf"] - R["ent_m"]).median()), "median_hold_C": float((R["ex_c"] - R["ent_m"]).median()),
       "expiry_value_share_A": round(float((R["fillA"] == "expiry_value").mean()), 3), "expiry_value_share_B": round(float((R["fillB"] == "expiry_value").mean()), 3),
       "median_fill_lag_A": float(R["lagA"].median()), "median_fill_lag_B": float(R["lagB"].median()), "median_premium": float(R["prem"].median())}
yr_ok = {}
for f in ("p", "f"):
    dlt = (R[f"B_{f}"] - R[f"A_{f}"]).to_numpy(); by = {int(y): {"A": float(g[f"A_{f}"].mean()), "B": float(g[f"B_{f}"].mean()), "C": float(g[f"C_{f}"].mean()), "B_minus_A": float((g[f"B_{f}"] - g[f"A_{f}"]).mean()), "n": int(len(g))} for y, g in R.groupby("year")}
    res[f"fill_{f}"] = {"A_mean": float(R[f"A_{f}"].mean()), "B_mean": float(R[f"B_{f}"].mean()), "C_mean": float(R[f"C_{f}"].mean()), "C_minus_A_mean": float((R[f"C_{f}"] - R[f"A_{f}"]).mean()),
                        "B_minus_A_mean": float(np.nanmean(dlt)), "B_minus_A_lb5_dayboot": boot_lb(dlt, R["date_int"].to_numpy()), "by_year": by}
    yr_ok[f] = all(y in by for y in (2022, 2023, 2024, 2025)) and sum(by[y]["B_minus_A"] > 0 for y in (2022, 2023, 2024, 2025)) >= 3
res["spy_bp"] = {"A": float(R["spyA_bp"].mean()), "B_fair": float(R["spyB_bp"].mean())}
res["B_better"] = bool(all(res[f"fill_{f}"]["B_minus_A_mean"] > 0 and res[f"fill_{f}"]["B_minus_A_lb5_dayboot"] > 0 and yr_ok[f] for f in ("p", "f")))
json.dump(res, open(os.path.join(OUT, "rx_result.json"), "w"), indent=1)
print("written rx_out/rx_result.json; priced", len(R), "of", len(T), "| drops", drops, "| mv mismatches", mv_bad, "| look-ahead", la_bad, "of", la, flush=True)
