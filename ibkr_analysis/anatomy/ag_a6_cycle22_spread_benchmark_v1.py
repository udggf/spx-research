"""Cycle A6: Leave-one-month-out spread benchmark for Cycle 22 (Nov 2025 - Feb 2026).
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 15:41 AEST).
STRICT SEAL: assert max(dates) <= '2026-04-30' — May-Oct 2026 never loaded or touched.
Runs on train2 CPU only (1 worker):
  ~/mm/venv/bin/python -u ~/mm/ag_work/ag_a6_cycle22_spread_benchmark_v1.py
"""
import json, math, os
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm")
NPZ_PATH = os.path.join(MM, "conf_v1", "cycle8_data.npz")
OUT_JSON = os.path.join(MM, "ag_work", "ag_a6_results.json")

FOLD_MONTHS = ["2025-11", "2025-12", "2026-01", "2026-02"]
SIG_E_MIN, SIG_E_MAX = 585, 914  # 09:45 .. 15:14 NY (exact Cycle 22 grid)
HOLD_MIN = 15


def cl_t(vals, dates_arr):
    if len(vals) < 2:
        return float("nan")
    s = pd.Series(vals).groupby(dates_arr).sum()
    if len(s) < 2:
        return float("nan")
    sd = float(s.std(ddof=1))
    return float(s.mean() / (sd / math.sqrt(len(s)))) if sd > 0 else float("nan")


def pick_tradable_day(e_arr, mask):
    idxs = np.nonzero(mask)[0]
    chosen = []
    nxt = -1
    for j in idxs:
        ev = int(e_arr[j])
        if ev < nxt:
            continue
        chosen.append(j)
        nxt = ev + 1 + HOLD_MIN  # entry at e+1, exit at e+16 -> next signal >= e+16
    return chosen


def summarize_trades(df_t, label=""):
    if len(df_t) == 0:
        return {"n": 0, "days": 0, "pos_days": 0, "mean_c": float("nan"), "mean_pct": float("nan"), "t": float("nan")}
    mv = df_t["mv_lag15"].to_numpy()
    dt = df_t["date"].to_numpy()
    dg = df_t.groupby("date")["mv_lag15"].agg(["size", "sum", "mean"]).sort_values("sum", ascending=False)
    mean_c = float(mv.mean())
    res = {
        "n": int(len(df_t)),
        "days": int(len(dg)),
        "pos_days": int((dg["sum"] > 0).sum()),
        "mean_c": mean_c,
        "mean_pct": mean_c / 680.0,  # % of index (cents / 68000 * 100)
        "t": cl_t(mv, dt),
        "med_day_c": float(dg["mean"].median()),
        "top3_days": [
            {"date": str(d), "n": int(r["size"]), "sum_c": float(r["sum"]), "mean_c": float(r["mean"])}
            for d, r in dg.head(3).iterrows()
        ],
    }
    # Without best 3 days (by total daily signed cents)
    if len(dg) > 3:
        keep = set(dg.index[3:])
        sub = df_t[df_t["date"].isin(keep)]
        smv = sub["mv_lag15"].to_numpy()
        sdt = sub["date"].to_numpy()
        res["wo3_n"] = int(len(sub))
        res["wo3_mean_c"] = float(smv.mean())
        res["wo3_mean_pct"] = float(smv.mean() / 680.0)
        res["wo3_t"] = cl_t(smv, sdt)
        tot = float(mv.sum())
        rem = float(dg.head(3)["sum"].sum())
        res["wo3_share_removed_pct"] = (rem / tot * 100.0) if abs(tot) > 1e-9 else float("nan")
    return res


def main():
    Z = np.load(NPZ_PATH, allow_pickle=False)
    dates_all = np.array([str(x) for x in Z["dates"]])
    keep_idx = np.nonzero(dates_all <= "2026-04-30")[0]
    dates = dates_all[keep_idx]
    assert max(dates) <= "2026-04-30", "SEAL BREACH!"
    yms = np.array([d[:7] for d in dates])

    dbid = Z["dbid"][keep_idx].astype(np.int64)
    sprc = Z["sprc"][keep_idx].astype(np.int64)
    bid_raw = np.cumsum(dbid, axis=1) / 100.0
    D, S = bid_raw.shape

    # Clean mid (carrying forward spr > $0.20, matching cycle19_checks_v1.py)
    bid_cl = bid_raw.copy()
    spr_cl = sprc / 100.0
    for i in range(D):
        bad = spr_cl[i] > 0.20
        if bad.any():
            idx = np.where(~bad, np.arange(S), 0)
            np.maximum.accumulate(idx, out=idx)
            bid_cl[i] = bid_cl[i][idx]
            spr_cl[i] = spr_cl[i][idx]
    mid_cl = bid_cl + 0.5 * spr_cl
    spr_cs = np.cumsum(sprc, axis=1)

    # Precompute signal-grid arrays for e = 585..930 (so we can compare 585..914 vs 585..930 cutoffs)
    e_all = np.arange(585, 931, dtype=np.int64)
    s_all = (e_all - 570) * 60
    E_len = len(e_all)

    spr_600 = np.empty((D, E_len), dtype=np.float64)
    ret_5m = np.empty((D, E_len), dtype=np.float64)
    mv_lag15 = np.empty((D, E_len), dtype=np.float64)

    for j, s in enumerate(s_all):
        spr_600[:, j] = (spr_cs[:, s] - spr_cs[:, s - 600]) / 600.0
        ret_5m[:, j] = (mid_cl[:, s] / mid_cl[:, s - 300] - 1.0) * 68000.0
        s1 = min(s + 60, S - 1)
        s2 = min(s + 960, S - 1)
        mv_lag15[:, j] = (mid_cl[:, s2] / mid_cl[:, s1] - 1.0) * 68000.0

    sig_cols = np.nonzero((e_all >= SIG_E_MIN) & (e_all <= SIG_E_MAX))[0]
    e_sig = e_all[sig_cols]

    print(f"=== CYCLE A6: LEAVE-ONE-MONTH-OUT SPREAD BENCHMARK FOR CYCLE 22 (<= 2026-04-30, D={D} days) ===")
    print(f"  Held-out folds: {FOLD_MONTHS} | Signal grid: 09:45-15:14 NY (e={SIG_E_MIN}..{SIG_E_MAX}) | Entry: +1m, Hold: 15m, Long only\n")

    rules = ["spr95_e914", "spr95_e930", "wide_dip_fixed", "wide_dip_fold80"]
    trades_by_rule = {r: [] for r in rules}
    fold_meta = {}

    for fm in FOLD_MONTHS:
        tr_d = np.nonzero(yms != fm)[0]
        va_d = np.nonzero(yms == fm)[0]
        cut95_914 = float(np.quantile(spr_600[np.ix_(tr_d, sig_cols)], 0.95))
        cut95_930 = float(np.quantile(spr_600[tr_d, :], 0.95))
        cut80_914 = float(np.quantile(spr_600[np.ix_(tr_d, sig_cols)], 0.80))
        fold_meta[fm] = {
            "tr_days": int(len(tr_d)), "va_days": int(len(va_d)),
            "cut95_e914": cut95_914, "cut95_e930": cut95_930, "cut80_e914": cut80_914,
        }

        for di in va_d:
            dstr = dates[di]
            sp = spr_600[di, sig_cols]
            r5 = ret_5m[di, sig_cols]
            mv = mv_lag15[di, sig_cols]

            masks = {
                "spr95_e914": sp >= cut95_914,
                "spr95_e930": sp >= cut95_930,
                "wide_dip_fixed": (sp >= 4.0) & (r5 <= -30.0),
                "wide_dip_fold80": (sp >= cut80_914) & (r5 <= -30.0),
            }
            for rname, m in masks.items():
                picks = pick_tradable_day(e_sig, m)
                for p in picks:
                    trades_by_rule[rname].append({
                        "fold": fm, "date": dstr, "e": int(e_sig[p]),
                        "spr_600": float(sp[p]), "ret_5m": float(r5[p]), "mv_lag15": float(mv[p]),
                    })

    results = {"fold_meta": fold_meta, "rules": {}}
    labels = {
        "spr95_e914": "Rule 1 (PRIMARY): spr_600 >= fold_TR_95% (e<=914), LONG",
        "spr95_e930": "Rule 1b (sens):   spr_600 >= fold_TR_95% (e<=930), LONG",
        "wide_dip_fixed": "Rule 2a (audit):  spr_600 >= 4.0c & ret_5m <= -30c, LONG",
        "wide_dip_fold80": "Rule 2b (fold80): spr_600 >= fold_TR_80% & ret_5m <= -30c, LONG",
    }

    for rname in rules:
        df_r = pd.DataFrame(trades_by_rule[rname])
        print(f"--- {labels[rname]} ---")
        r_out = {"by_month": {}}
        for fm in FOLD_MONTHS:
            sub = df_r[df_r["fold"] == fm] if len(df_r) else df_r
            st = summarize_trades(sub)
            r_out["by_month"][fm] = st
            meta = fold_meta[fm]
            cut_show = meta["cut95_e914"] if rname == "spr95_e914" else (
                meta["cut95_e930"] if rname == "spr95_e930" else (
                4.00 if rname == "wide_dip_fixed" else meta["cut80_e914"]))
            print(f"  {fm} (tr={meta['tr_days']}d, va={meta['va_days']}d, cut={cut_show:.2f}c): "
                  f"n={st['n']:3d}, days={st['days']:2d} ({st['pos_days']:2d}>0) | "
                  f"{st['mean_c']:+6.2f}c ({st['mean_pct']:+.4f}%) | t={st['t']:+5.2f}")
        pooled = summarize_trades(df_r)
        r_out["pooled"] = pooled
        pos_months = sum(1 for fm in FOLD_MONTHS if r_out["by_month"][fm]["n"] > 0 and r_out["by_month"][fm]["mean_c"] > 0)
        r_out["pos_months"] = pos_months
        print(f"  POOLED (4 folds, {pos_months}/4 months > 0): n={pooled['n']:3d}, days={pooled['days']:2d} ({pooled['pos_days']:2d}>0) | "
              f"{pooled['mean_c']:+6.2f}c ({pooled['mean_pct']:+.4f}%) | t={pooled['t']:+5.2f}")
        if "wo3_n" in pooled:
            print(f"  W/O BEST 3 DAYS: n={pooled['wo3_n']:3d} | {pooled['wo3_mean_c']:+6.2f}c ({pooled['wo3_mean_pct']:+.4f}%) | t={pooled['wo3_t']:+5.2f}")
            top3_str = ", ".join(f"{x['date']}(n={x['n']}, sum={x['sum_c']:+.0f}c)" for x in pooled["top3_days"])
            print(f"  Top 3 days: {top3_str}")
        print()
        results["rules"][rname] = r_out

    with open(OUT_JSON, "w") as f:
        json.dump(results, f, indent=2)
    print(f"Saved {OUT_JSON}")


if __name__ == "__main__":
    main()
