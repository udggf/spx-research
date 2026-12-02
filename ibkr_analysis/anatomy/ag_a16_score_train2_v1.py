#!/usr/bin/env python3
"""Cycle A16 Step 3 (`ag_a16_score_train2_v1.py`): score arms S / P / E / R / T per symbol, with and without the seed-agreement rule.
Reuses the A15 scorer's functions unchanged (rolling threshold, trade simulation, summary, option pricing).
Bars are read on arm P, SPY rows, with the agreement rule. See PREREG A16 for every rule applied here.
"""
import json, math, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B

DATA_NPZ = os.path.join(HERE, "ag_a16_dataset.npz")
PRED_DIR = os.path.join(HERE, "a16_preds")
OUT_JSON = os.path.join(HERE, "ag_a16_results_v1.json")
SYMS = ["SPY", "QQQ", "IWM", "DIA"]
ARMS = {"S": list(range(101, 113)), "P": list(range(101, 121)), "E": list(range(101, 109)), "R": list(range(101, 109)), "T": list(range(101, 106))}
SHUF_SEEDS = list(range(901, 913))
AGREE = 0.70
QGRID = (0.926, 0.951, 0.970, 0.985)
KEEP = ("n", "trades_per_day", "calls_share_pct", "win_pct", "med_hold_m", "mean_c", "t", "daymean_c", "daymean_t", "vs_mean_c", "vs_t",
        "nodrift_mean_c", "nodrift_t", "wo5_c", "rand_mean_c", "beat_rand_pct", "fixed15_c", "fixed15_t", "sd_c", "thr_val", "by_style")


_LC = {}


def load_fold(arm, fid, seeds, suffix=""):
    key = (arm, fid, tuple(seeds), suffix)
    if key not in _LC:
        _LC[key] = _load_fold(arm, fid, seeds, suffix)
    return _LC[key]


def _load_fold(arm, fid, seeds, suffix=""):
    qv, qt, gt, dr = [], [], [], []
    for s in seeds:
        p = np.load(os.path.join(PRED_DIR, f"{arm}_fold{fid}_seed{s}{suffix}.npz"))
        qv.append(p["q_val"].astype(np.float32) + 25.0 * p["p_val"].astype(np.float32))
        qt.append(p["q_te"].astype(np.float32) + 25.0 * p["p_te"].astype(np.float32))
        gt.append(p["g_te"].astype(np.float32)); dr.append(p["drift_tr"].astype(np.float32))
    return np.stack(qv), np.stack(qt), np.mean(gt, axis=0), np.mean(dr, axis=0)


def ensemble(qs, agree):
    """qs: (seeds, rows, 6). Returns the seed-average score, the tradable score (-inf where the seeds disagree on the side), the action."""
    q = qs.mean(axis=0); act = q.argmax(axis=1); sc = q.max(axis=1)
    if agree and qs.shape[0] > 1:
        share = ((qs.argmax(axis=2) < 3) == (act < 3)[None, :]).mean(axis=0)
        return sc, np.where(share >= AGREE, sc, -np.inf), act
    return sc, sc.copy(), act


def score_fold(D, arm, ft, seeds, sym_id, agree, suffix=""):
    fid, fname, _, v_s, v_e, te_s, te_e = ft
    dt = D["dec_dt"]; tm = D["dec_tm"]; entm = D["dec_entm"]; ymv = D["Y_moves"]; yex = D["Y_exm"]; m15 = D["mv_15m"]; sym = D["dec_sym"]; vol = D["dec_vol"].astype(np.float64)
    mva = (dt >= v_s) & (dt <= v_e); mta = (dt >= te_s) & (dt <= te_e)
    sv = sym[mva] == sym_id; st = sym[mta] == sym_id
    qv, qt, g, drift = load_fold(arm, fid, seeds, suffix)
    qv = qv[:, sv]; qt = qt[:, st]; g = g[st]
    iv = np.where(mva)[0][sv]; it = np.where(mta)[0][st]
    sc_v, sct_v, act_v = ensemble(qv, agree); sc_t, sct_t, act_t = ensemble(qt, agree)
    best_t, q_star = -1e9, 0.960
    for q in QGRID:
        thr_v = B.rolling_thr(dt[iv], sc_v, q)
        df_v, _ = B.sim_trades_on_split(dt[iv], tm[iv], entm[iv], ymv[iv], yex[iv], m15[iv], sct_v, act_v, None, drift, thr_v)
        n_live = int(len(np.unique(dt[iv][np.isfinite(thr_v)])))
        if len(df_v) < max(15, int(0.18 * n_live)):
            continue
        t_v = B.cl_t(df_v["mv_nodrift_c"].to_numpy(), df_v["date"].to_numpy())
        if np.isfinite(t_v) and t_v > best_t:
            best_t, q_star = t_v, q
    thr_t = B.rolling_thr(np.concatenate([dt[iv], dt[it]]), np.concatenate([sc_v, sc_t]), q_star)[len(sc_v):]
    vs = float(np.median(vol[(dt < te_s) & (sym == sym_id)])) / np.maximum(vol[it], 1e-6)
    tr, n_td = B.sim_trades_on_split(dt[it], tm[it], entm[it], ymv[it], yex[it], m15[it], sct_t, act_t, g, drift, thr_t, vs)
    summ = B.summarize_trades(tr, n_td, dt[it], ymv[it], f"{arm}_{SYMS[sym_id]}_fold{fid}")
    summ["thr_val"] = q_star
    return tr, n_td, summ, dt[it], ymv[it]


def run(D, arm, seeds, sym_id, agree, quotes=None):
    """All five folds for one arm / symbol. Returns the summary dict and the per-day P&L series (every test day, no trade = 0)."""
    folds, dfs, n14, dts, ys, tr5 = {}, [], 0, [], [], pd.DataFrame()
    day_pnl = {}
    for ft in B.FOLDS:
        tr, n_td, summ, dt_te, y_te = score_fold(D, arm, ft, seeds, sym_id, agree)
        folds[f"fold_{ft[0]}"] = {k: summ.get(k) for k in KEEP}
        days = np.unique(dt_te); s = tr.groupby("date_int")["mv_c"].sum() if len(tr) else pd.Series(dtype=float)
        day_pnl[ft[0]] = s.reindex(days).fillna(0.0)
        if ft[0] <= 4:
            if len(tr): dfs.append(tr)
            n14 += n_td; dts.append(dt_te); ys.append(y_te)
        else:
            tr5 = tr
    pooled_df = pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()
    pooled = B.summarize_trades(pooled_df, n14, np.concatenate(dts), np.concatenate(ys), f"{arm}_{SYMS[sym_id]}_pooled_1_4")
    out = {"folds": folds, "pooled_1_4": {k: pooled.get(k) for k in KEEP}, "pos_folds_of_4": int(sum(1 for k in (1, 2, 3, 4) if (folds[f"fold_{k}"].get("mean_c") or -99) > 0))}
    if quotes is not None:
        for dte, name in ((1, "fold5_opt_1dte"), (0, "fold5_opt_0dte")):
            o = B.price_fold5_options(tr5, quotes, dte, name); out[name] = {k: v for k, v in o.items() if k != "label"}
    return out, day_pnl


def paired(a, b, folds):
    da = pd.concat([a[k] for k in folds]); db = pd.concat([b[k] for k in folds]); d = (da - db).to_numpy()
    return {"days": int(len(d)), "first_cents_a_day": round(float(da.mean()), 2), "second_cents_a_day": round(float(db.mean()), 2), "diff_cents_a_day": round(float(d.mean()), 2),
            "diff_t": round(float(d.mean() / d.std(ddof=1) * math.sqrt(len(d))), 2) if d.std() > 0 else float("nan")}


def main():
    D = np.load(DATA_NPZ); D = {k: D[k] for k in D.files}
    quotes = pd.read_parquet(B.QUOTES_PARQ)
    res = {"arms": {}, "may_oct_2026_sealed": True}
    spy_days = {}
    for arm, seeds in ARMS.items():
        res["arms"][arm] = {}
        for agree in (True, False):
            key = "agree70" if agree else "no_agreement"
            res["arms"][arm][key] = {}
            for si, sym in enumerate(SYMS):
                out, dp = run(D, arm, seeds, si, agree, quotes if si == 0 else None)
                res["arms"][arm][key][sym] = out
                if si == 0 and agree: spy_days[arm] = dp
                p = out["pooled_1_4"]; f5 = out["folds"]["fold_5"]
                print(f"[{arm} {key} {sym}] folds 1-4: n={p.get('n')} mean={p.get('mean_c')}c t={p.get('t')} day-t={p.get('daymean_t')} pos={out['pos_folds_of_4']}/4 rand%={p.get('beat_rand_pct')} | fold 5: n={f5.get('n')} mean={f5.get('mean_c')}c"
                      + (f" | 1DTE {out['fold5_opt_1dte'].get('net_pct')}% (t {out['fold5_opt_1dte'].get('t')})" if si == 0 else ""), flush=True)

    # Seed spread: separate 4-seed groups, SPY rows, agreement rule, folds 1-4 pooled and fold 5
    res["seed_groups"] = {}
    for arm in ("S", "P"):
        rows = []
        for g0 in range(0, len(ARMS[arm]), 4):
            out, _ = run(D, arm, ARMS[arm][g0:g0 + 4], 0, True)
            rows.append({"seeds": ARMS[arm][g0:g0 + 4], "folds14_mean_c": out["pooled_1_4"].get("mean_c"), "folds14_daymean_t": out["pooled_1_4"].get("daymean_t"), "fold5_mean_c": out["folds"]["fold_5"].get("mean_c")})
        v = [r["folds14_mean_c"] for r in rows]
        res["seed_groups"][arm] = {"groups": rows, "range_c": round(max(v) - min(v), 2), "sd_c": round(float(np.std(v, ddof=1)), 2)}
        print(f"[seed groups {arm}] folds 1-4 means {v} | range {res['seed_groups'][arm]['range_c']}c | fold 5 means {[r['fold5_mean_c'] for r in rows]}", flush=True)

    # Shuffled outcomes: arm S, Fold 4; the 12 seeds as one model, and one by one
    ft4 = B.FOLDS[3]
    tr, n_td, summ, _, _ = score_fold(D, "S", ft4, SHUF_SEEDS, 0, True, "_SHUF")
    singles = []
    for s in SHUF_SEEDS:
        _, _, sm, _, _ = score_fold(D, "S", ft4, [s], 0, False, "_SHUF")
        singles.append({"seed": s, "n": sm.get("n"), "mean_c": sm.get("mean_c"), "t": sm.get("t")})
    res["shuffled_fold4"] = {"ensemble": {k: summ.get(k) for k in ("n", "mean_c", "t", "daymean_c", "daymean_t")}, "single_seeds": singles}
    sm_means = [x["mean_c"] for x in singles if x["mean_c"] is not None]
    print(f"[shuffled] 12-seed model: {res['shuffled_fold4']['ensemble']} | single seeds mean_c {sm_means} | their mean {np.mean(sm_means):.2f} sd {np.std(sm_means, ddof=1):.2f}", flush=True)

    # Paired day differences on SPY (agreement rule)
    res["paired_spy"] = {}
    for a, b in (("P", "S"), ("E", "P"), ("R", "P"), ("T", "P")):
        res["paired_spy"][f"{a}_minus_{b}"] = {"folds_1_4": paired(spy_days[a], spy_days[b], (1, 2, 3, 4)), "fold_5": paired(spy_days[a], spy_days[b], (5,))}
    print(f"[paired SPY] {json.dumps(res['paired_spy'])}", flush=True)

    # Bars on arm P, SPY, agreement rule
    P = res["arms"]["P"]["agree70"]["SPY"]; pp = P["pooled_1_4"]; o1 = P["fold5_opt_1dte"]; sh = res["shuffled_fold4"]["ensemble"]
    b1 = bool((sh.get("n") or 0) == 0 or abs(sh.get("mean_c", 99)) < 2.0 or abs(sh.get("t", 99)) < 1.5)
    b2 = bool((pp.get("mean_c") or -99) >= 12.0 and (pp.get("t") or -99) >= 3.0 and P["pos_folds_of_4"] >= 3 and (pp.get("wo5_c") or -99) > 0 and (pp.get("beat_rand_pct") or 0) >= 95.0)
    b3 = bool((pp.get("nodrift_mean_c") or -99) > 6.0 and (pp.get("nodrift_t") or -99) >= 2.2)
    b4 = bool((o1.get("net_pct") or -99) > 0.0 and (o1.get("t") or -99) >= 2.0 and (o1.get("wo3_net_pct") or -99) > 0.0)
    res["bars_armP_SPY_agree70"] = {"b1_shuf": b1, "b2_wf": b2, "b3_nodrift": b3, "b4_opt": b4, "earns_sealed_read": bool(b1 and b2 and b3 and b4)}

    # Freeze rule
    cand = []
    for arm in ARMS:
        x = res["arms"][arm]["agree70"]["SPY"]
        cand.append({"arm": arm, "folds14_daymean_t": x["pooled_1_4"].get("daymean_t"), "fold5_mean_c": x["folds"]["fold_5"].get("mean_c")})
    ok = [c for c in cand if (c["fold5_mean_c"] or -99) > 0 and c["folds14_daymean_t"] is not None]
    res["freeze"] = {"candidates": cand, "frozen_arm": (max(ok, key=lambda c: c["folds14_daymean_t"])["arm"] if ok else None)}
    with open(OUT_JSON, "w") as f:
        json.dump(res, f, indent=1)
    print(f"BARS (arm P, SPY, agreement rule): {res['bars_armP_SPY_agree70']}")
    print(f"FREEZE: {res['freeze']}", flush=True)


if __name__ == "__main__":
    main()
