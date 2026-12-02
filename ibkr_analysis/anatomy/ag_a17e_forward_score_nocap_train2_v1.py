#!/usr/bin/env python3
"""Cycle A17e (`ag_a17e_forward_score_nocap_train2_v1.py`): the four forward books with NO daily trade cap (owner, 2 Dec 2026).
Same models, scores, threshold, entries and exits as the capped scorers (their functions are imported; their files and ledgers
are not touched). Only difference: the third and later qualifying signals of a day are taken. One position at a time and the
10-minute gap after an exit are kept. Ledgers `a17_fwd/a17nc_<book>_forward_*`, append-only.
  no argument: update the uncapped ledgers of every started book.
  `describe`:  from the stored A16 predictions (no outcome read): how often the two-a-day cap was binding, books T and S."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17_final_tree_train2_v1 as T
import ag_a17c_final_tree_gaps_train2_v1 as G
import ag_a17b_net_lib_v1 as N

FWD = os.path.join(HERE, "a17_fwd")
COLS = ["date_int", "date", "tm", "ent_m", "ex_m", "hold_m", "act", "side", "style", "score", "mv_c", "mv_nodrift_c", "mv_15m_c"]


def sim(dt_arr, tm_arr, entm_arr, ymv_arr, yex_arr, m15_arr, score_arr, act_arr, drift_vec, thr, max_per_day=None, gap=10):
    """`ag_a15_score_train2_v1.sim_trades_on_split` with the daily cap as a parameter (None = no cap). Nothing else differs."""
    picks = []
    u_days, st = np.unique(dt_arr, return_index=True); en = np.append(st[1:], len(dt_arr))
    for d_i, s_i, e_i in zip(u_days, st, en):
        nxt_m, taken = -1, 0
        for k in range(s_i, e_i):
            if max_per_day is not None and taken >= max_per_day:
                break
            tm = int(tm_arr[k]); sc = float(score_arr[k])
            if tm < nxt_m or sc < thr[k]:
                continue
            a = int(act_arr[k]); side = 1 if a < 3 else -1; mv = float(ymv_arr[k, a]); ex_m = int(yex_arr[k, a]); ent_m = int(entm_arr[k])
            picks.append(dict(date_int=int(d_i), date=B.dt_str(d_i), tm=tm, ent_m=ent_m, ex_m=ex_m, hold_m=ex_m - ent_m, act=a, side=side, style=a % 3, score=sc,
                              mv_c=mv, mv_nodrift_c=mv - float(drift_vec[a]), mv_15m_c=float(side * m15_arr[k])))
            taken += 1; nxt_m = ex_m + gap
    return pd.DataFrame(picks, columns=COLS)


def book_scores(F, book):
    """(q_star, drift, count_from, seed-average score, tradable score, action) for one book, or None if the book is not started."""
    if book == "T":
        meta = json.load(open(os.path.join(T.MODEL_DIR, "meta.json"))); gk = F["dec_gk"].astype(np.int64)
        X = np.concatenate([F["Xctx"][:, :48].astype(np.float32), F["X1m"][gk].astype(np.float32), F["X5m"][gk].astype(np.float32)], axis=1)
        qs = np.stack([T.predict(X, s, "T") for s in meta["seeds"]]); cf = 20261202
    elif book == "S":
        meta = json.load(open(os.path.join(N.MODEL_DIR, "meta.json"))); qs = N.score(F, N.load_models(), np.arange(len(F["dec_dt"]))); cf = 20261202
    else:
        sp = os.path.join(T.MODEL_DIR, "start_%s.json" % book)
        if not os.path.exists(sp): return None
        meta = json.load(open(os.path.join(T.MODEL_DIR, "meta_%s.json" % book))); cf = int(json.load(open(sp))["count_from"])
        X = G.X_of(F, book); qs = np.stack([T.predict(X, s, book) for s in T.SEEDS])
    sc, sct, act = S.ensemble(qs, True)
    return meta["q_star"], np.array(meta["drift_raw_cents"], np.float32), cf, sc, sct, act


def ledger(book, F, gap=10, tag="nc"):
    r = book_scores(F, book)
    if r is None:
        print("[A17e %s] not started: skipped" % book, flush=True); return
    q_star, drift, COUNT_FROM, sc, sct, act = r
    dt = F["dec_dt"].astype(np.int32); a = (dt, F["dec_tm"], F["dec_entm"], F["Y_moves"].astype(np.float32), F["Y_exm"], F["mv_15m"], sct, act)
    thr = B.rolling_thr(dt, sc, q_star)
    ref, _ = B.sim_trades_on_split(*a, None, drift, thr)
    chk = sim(*a, drift, thr, max_per_day=2)
    same = (len(ref) == len(chk)) and (len(ref) == 0 or (ref[["date_int", "tm", "act"]].to_numpy() == chk[["date_int", "tm", "act"]].to_numpy()).all())
    if not same:
        sys.exit("[A17e %s] STOP: with the cap at 2 this does not reproduce the capped scorer" % book)
    tr = sim(*a, drift, thr, max_per_day=None, gap=gap); tr["counted"] = (tr["date_int"] >= COUNT_FROM).astype(int)
    pre = os.path.join(FWD, "a17%s_%s_forward_" % (tag, book)); DAYS_CSV, TRADES_CSV = pre + "days.csv", pre + "trades.csv"
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()); rows = []
    for d in np.unique(dt):
        t_d = tr[tr["date_int"] == d]; c_d = chk[chk["date_int"] == d]
        rows.append(dict(date_int=int(d), trades=int(len(t_d)), pnl_c=round(float(t_d["mv_c"].sum()), 2), trades_capped=int(len(c_d)), pnl_capped_c=round(float(c_d["mv_c"].sum()), 2), counted=int(d >= COUNT_FROM), recorded_utc=stamp))
    days = pd.DataFrame(rows)
    old = pd.read_csv(DAYS_CSV) if os.path.exists(DAYS_CSV) else days.iloc[:0]
    new_days = days[~days["date_int"].isin(set(old["date_int"]))]
    m = old.merge(days, on="date_int", suffixes=("_ledger", "_now")); bad = m[(m["trades_ledger"] != m["trades_now"]) | ((m["pnl_c_ledger"] - m["pnl_c_now"]).abs() > 0.05)]
    if len(bad):
        with open(pre + "mismatch.log", "a") as f:
            for _, r_ in bad.iterrows(): f.write("%s day %d: ledger %d trades %.2fc, recomputed %d trades %.2fc\n" % (stamp, r_["date_int"], r_["trades_ledger"], r_["pnl_c_ledger"], r_["trades_now"], r_["pnl_c_now"]))
    if len(new_days):
        new_days.to_csv(DAYS_CSV, mode="a", header=not os.path.exists(DAYS_CSV), index=False)
        t_new = tr[tr["date_int"].isin(set(new_days["date_int"]))]
        if len(t_new): t_new.assign(recorded_utc=stamp).to_csv(TRADES_CSV, mode="a", header=not os.path.exists(TRADES_CSV), index=False)
    led = pd.read_csv(DAYS_CSV); led = led[led["counted"] == 1]
    json.dump({"book": book + " (no daily cap, %d-minute gap after an exit)" % gap, "updated_utc": stamp, "counted_from": COUNT_FROM, "counted_days": int(len(led)), "trades": int(led["trades"].sum()), "trades_capped": int(led["trades_capped"].sum()),
               "total_c": round(float(led["pnl_c"].sum()), 2), "total_capped_c": round(float(led["pnl_capped_c"].sum()), 2), "ledger_mismatch_days": int(len(bad))}, open(pre + "summary.json", "w"), indent=1)
    wu = days[days["counted"] == 0]
    print("[A17e %s %s] %s | new days written %d | counted days %d: trades %d uncapped, %d capped | warm-up days: %d uncapped, %d capped | mismatch days %d" % (
        book, tag, stamp, len(new_days), len(led), int(led["trades"].sum()), int(led["trades_capped"].sum()), int(wu["trades"].sum()), int(wu["trades_capped"].sum()), len(bad)), flush=True)


def describe():
    D = np.load(S.DATA_NPZ)
    for arm in ("T", "S"):
        tot = {"days": 0, "capped": 0, "uncapped": 0, "days_cap_bound": 0, "days_3plus": 0}
        for ft in B.FOLDS:
            fid, _, _, v_s, v_e, te_s, te_e = ft
            dt = D["dec_dt"]; sym = D["dec_sym"]
            mva = (dt >= v_s) & (dt <= v_e); mta = (dt >= te_s) & (dt <= te_e); iv = np.where(mva)[0][sym[mva] == 0]; it = np.where(mta)[0][sym[mta] == 0]
            qv, qt, _, drift = S.load_fold(arm, fid, S.ARMS[arm]); sc_v, _, _ = S.ensemble(qv[:, sym[mva] == 0], True); sc_t, sct_t, act_t = S.ensemble(qt[:, sym[mta] == 0], True)
            _, _, summ, _, _ = S.score_fold(D, arm, ft, S.ARMS[arm], 0, True); q = summ["thr_val"]
            thr = B.rolling_thr(np.concatenate([dt[iv], dt[it]]), np.concatenate([sc_v, sc_t]), q)[len(sc_v):]
            a = (dt[it], D["dec_tm"][it], D["dec_entm"][it], D["Y_moves"][it], D["Y_exm"][it], D["mv_15m"][it], sct_t, act_t, drift, thr)
            c = sim(*a, max_per_day=2); u = sim(*a, max_per_day=None)          # only trade COUNTS are used below; no outcome is read
            nc = c.groupby("date_int").size(); nu = u.groupby("date_int").size()
            tot["days"] += int(len(np.unique(dt[it]))); tot["capped"] += int(len(c)); tot["uncapped"] += int(len(u))
            tot["days_cap_bound"] += int((nu > nc.reindex(nu.index).fillna(0)).sum()); tot["days_3plus"] += int((nu >= 3).sum())
        print("[A17e describe] arm %s, 2022 - Apr 2026, %d days: capped %d trades (%.2f a day), uncapped %d (%.2f a day), +%.0f%% | days where the cap blocked a trade: %d (%.1f%% of days) | most in one day uncapped: see ledger" % (
            arm, tot["days"], tot["capped"], tot["capped"] / tot["days"], tot["uncapped"], tot["uncapped"] / tot["days"], 100.0 * (tot["uncapped"] / max(tot["capped"], 1) - 1), tot["days_cap_bound"], 100.0 * tot["days_cap_bound"] / tot["days"]), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "describe":
        describe()
    else:
        F = np.load(os.path.join(FWD, "fwd_SPY.npz"))
        for book in os.environ.get("A17E_BOOKS", "T,S,TS,TQ").split(","):   # owner 3 Dec 2026: the nightly job passes A17E_BOOKS=T
            ledger(book, F, 10, "nc")
            ledger(book, F, 0, "ncg")   # owner 2 Dec: also without the 10-minute gap after an exit (recorded from the first counted day)
