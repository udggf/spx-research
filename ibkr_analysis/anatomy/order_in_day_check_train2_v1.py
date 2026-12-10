#!/usr/bin/env python3
"""Replication check (design: CYCLE_LOG_0dte_v1.md, "Order-in-day check: design"; committed BEFORE the run). Owner, 2 Dec 2026: "figure out
is no gap in the number of trade going to help improve those model by any chance?"
The six-month read (May - Oct 2026) showed, in all four books: the first trade of a day loses, later trades and quick re-entries win, and
the ledger with no cap and no gap beats the capped one. That was seen AFTER the fact on one sample. This checks the same three statements
on different data: the stored A16 walk-forward predictions of arms T and S on SPY, test folds 1-5 (2022 - Apr 2026), where each fold's
model had not seen its test window. Trades are rebuilt exactly as `ag_a17e_forward_score_nocap_train2_v1.describe()` does.
  H1  per day, (no cap, no gap) minus (capped at 2, 10-minute gap) > 0
  H2  trades entered within 10 minutes of the previous exit have a higher mean than all other trades (no cap, no gap ledger)
  H3  the first trade of a day has a lower mean than later trades (no cap, no gap ledger)
REPLICATES = stated sign with t >= 2.0 on arm T (the frozen design). Arm S is shown beside it.
Usage (train2, from ~/mm/ag_work/sealed_read): python -I -W ignore order_in_day_check_train2_v1.py"""
import json, math, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); AGW = os.path.dirname(HERE); sys.path.insert(0, AGW)
import ag_a15_score_train2_v1 as B                                               # noqa: E402
import ag_a16_score_train2_v1 as S                                               # noqa: E402
import ag_a17e_forward_score_nocap_train2_v1 as E                                # noqa: E402


def t_(x):
    x = np.asarray(x, float); return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 and x.std() > 0 else float("nan")


def welch_days(a, b):
    """difference of per-trade means, with day-clustered errors (cluster sums around each group's mean)"""
    def part(d):
        m = d.mv_c.mean(); dev = (d.mv_c - m).groupby(d.date_int).sum().to_numpy(); return m, float(np.sum(dev ** 2)) / len(d) ** 2
    (ma, va), (mb, vb) = part(a), part(b); return float(ma - mb), float((ma - mb) / math.sqrt(va + vb)) if va + vb > 0 else float("nan")


def main():
    D = np.load(S.DATA_NPZ); out = {}
    for arm in ("T", "S"):
        L = {"capped": [], "nc": [], "ncg": []}; ndays = 0; n_ref = 0
        for ft in B.FOLDS:
            fid, _, _, v_s, v_e, te_s, te_e = ft; dt = D["dec_dt"]; sym = D["dec_sym"]
            mva = (dt >= v_s) & (dt <= v_e); mta = (dt >= te_s) & (dt <= te_e); iv = np.where(mva)[0][sym[mva] == 0]; it = np.where(mta)[0][sym[mta] == 0]
            qv, qt, _, drift = S.load_fold(arm, fid, S.ARMS[arm]); sc_v, _, _ = S.ensemble(qv[:, sym[mva] == 0], True); sc_t, sct_t, act_t = S.ensemble(qt[:, sym[mta] == 0], True)
            _, _, summ, _, _ = S.score_fold(D, arm, ft, S.ARMS[arm], 0, True); q = summ["thr_val"]; n_ref += int(summ.get("n", 0))
            thr = B.rolling_thr(np.concatenate([dt[iv], dt[it]]), np.concatenate([sc_v, sc_t]), q)[len(sc_v):]
            a = (dt[it], D["dec_tm"][it], D["dec_entm"][it], D["Y_moves"][it], D["Y_exm"][it], D["mv_15m"][it], sct_t, act_t, drift, thr)
            L["capped"].append(E.sim(*a, max_per_day=2, gap=10).assign(fold=fid)); L["nc"].append(E.sim(*a, max_per_day=None, gap=10).assign(fold=fid)); L["ncg"].append(E.sim(*a, max_per_day=None, gap=0).assign(fold=fid))
            ndays += int(len(np.unique(dt[it])))
        L = {k: pd.concat(v, ignore_index=True) for k, v in L.items()}
        assert len(L["capped"]) == n_ref, "arm %s: the rebuilt capped trades (%d) do not match the A16 scorer's count (%d)" % (arm, len(L["capped"]), n_ref)
        g = L["ncg"].sort_values(["date_int", "ent_m"]).copy(); g["k"] = g.groupby("date_int").cumcount() + 1; g["re"] = (g.ent_m - g.groupby("date_int").ex_m.shift(1)) < 10
        tot = {k: v.groupby("date_int").mv_c.sum() for k, v in L.items()}; idx = sorted(set(tot["ncg"].index) | set(tot["capped"].index))
        d = np.r_[(tot["ncg"].reindex(idx).fillna(0) - tot["capped"].reindex(idx).fillna(0)).to_numpy(), np.zeros(ndays - len(idx))]
        h2 = welch_days(g[g.re], g[~g.re]); h3 = welch_days(g[g.k == 1], g[g.k > 1])
        o = dict(days=ndays, per_trade={k: [int(len(v)), round(float(v.mv_c.mean()), 2), round(B.cl_t(v.mv_c.to_numpy(), v.date.to_numpy()), 2)] for k, v in L.items()},
                 by_order_in_day={str(k): [int(len(x)), round(float(x.mv_c.mean()), 1), round(float((x.mv_c > 0).mean() * 100))] for k, x in g.assign(kk=g.k.clip(upper=4)).groupby("kk")},
                 reentry_within_10m=[int(g.re.sum()), round(float(g[g.re].mv_c.mean()), 1)], all_other_trades=[int((~g.re).sum()), round(float(g[~g.re].mv_c.mean()), 1)],
                 H1_per_day_ncg_minus_capped=[round(float(d.mean()), 2), round(t_(d), 2)], H2_reentry_minus_other=[round(h2[0], 1), round(h2[1], 2)], H3_first_minus_later=[round(h3[0], 1), round(h3[1], 2)],
                 by_fold_ncg={str(f): [int(len(x)), round(float(x.mv_c.mean()), 1), round(float(x[x.k == 1].mv_c.mean()), 1), round(float(x[x.k > 1].mv_c.mean()), 1) if (x.k > 1).any() else None, round(float(x[x.re].mv_c.mean()), 1) if x.re.any() else None] for f, x in g.groupby("fold")})
        o["verdicts"] = dict(H1="REPLICATES" if d.mean() > 0 and t_(d) >= 2.0 else "NOT REPLICATED", H2="REPLICATES" if h2[0] > 0 and h2[1] >= 2.0 else "NOT REPLICATED", H3="REPLICATES" if h3[0] < 0 and h3[1] <= -2.0 else "NOT REPLICATED")
        out[arm] = o; print(arm, json.dumps(o, indent=1), flush=True)
    json.dump(out, open(os.path.join(HERE, "order_in_day_check_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
