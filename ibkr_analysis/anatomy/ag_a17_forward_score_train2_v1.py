#!/usr/bin/env python3
"""Cycle A17 step 4 (`ag_a17_forward_score_train2_v1.py`): score the forward days with the saved frozen model and keep the paper ledger.
  - Same trade rule as the A16 scorer (its functions are imported, not copied): seed-average score, 70% side agreement,
    score >= the rolling quantile of the previous 60 scored days (none before 20 days), one open at a time, at most 2 a day.
  - Scores exist from 2 Nov 2026 (threshold warm-up). Days COUNT from 2 Dec 2026, the first session after the freeze.
  - The ledger is append-only: a day is written once, on the first run after its close. Later runs recompute it and only
    report a difference (`a17_forward_mismatch.log`); they never rewrite it.
"""
import json, math, os, sys, time
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S

FWD = os.path.join(HERE, "a17_fwd")
MODEL_DIR = os.path.join(FWD, "model")
COUNT_FROM = 20261202
DAYS_CSV = os.path.join(FWD, "a17_forward_days.csv")
TRADES_CSV = os.path.join(FWD, "a17_forward_trades.csv")
SUMMARY = os.path.join(FWD, "a17_forward_summary.json")


def main():
    meta = json.load(open(os.path.join(MODEL_DIR, "meta.json")))
    F = np.load(os.path.join(FWD, "fwd_SPY.npz"))
    dt = F["dec_dt"].astype(np.int32); tm = F["dec_tm"]; entm = F["dec_entm"]; gk = F["dec_gk"].astype(np.int64)
    assert int(dt.min()) >= 20261102, "a row before 2 Nov 2026 reached the forward scorer"
    X = np.concatenate([F["Xctx"][:, :48].astype(np.float32), F["X1m"][gk].astype(np.float32), F["X5m"][gk].astype(np.float32)], axis=1)
    qs = np.stack([np.stack([lgb.Booster(model_file=os.path.join(MODEL_DIR, "T_s%d_a%d.txt" % (s, a))).predict(X) for a in range(6)], axis=1) for s in meta["seeds"]]).astype(np.float32)
    sc, sct, act = S.ensemble(qs, True)
    thr = B.rolling_thr(dt, sc, meta["q_star"])
    drift = np.array(meta["drift_raw_cents"], np.float32)
    tr, _ = B.sim_trades_on_split(dt, tm, entm, F["Y_moves"].astype(np.float32), F["Y_exm"], F["mv_15m"], sct, act, None, drift, thr)
    if not len(tr):
        tr = pd.DataFrame(columns=["date_int", "date", "tm", "ent_m", "ex_m", "hold_m", "act", "side", "style", "score", "mv_c", "mv_nodrift_c", "mv_15m_c"])
    tr = tr[["date_int", "date", "tm", "ent_m", "ex_m", "hold_m", "act", "side", "style", "score", "mv_c", "mv_nodrift_c", "mv_15m_c"]].copy()
    tr["counted"] = (tr["date_int"] >= COUNT_FROM).astype(int)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())
    rows = []
    for d in np.unique(dt):
        m = dt == d; t_d = tr[tr["date_int"] == d]
        rows.append(dict(date_int=int(d), decisions=int(m.sum()), threshold=(round(float(thr[m][0]), 3) if np.isfinite(thr[m][0]) else None), top_score=round(float(sc[m].max()), 3),
                         trades=int(len(t_d)), pnl_c=round(float(t_d["mv_c"].sum()), 2), counted=int(d >= COUNT_FROM), recorded_utc=stamp))
    days = pd.DataFrame(rows)
    old = pd.read_csv(DAYS_CSV) if os.path.exists(DAYS_CSV) else days.iloc[:0]
    new_days = days[~days["date_int"].isin(set(old["date_int"]))]
    chk = old.merge(days, on="date_int", suffixes=("_ledger", "_now"))
    bad = chk[(chk["trades_ledger"] != chk["trades_now"]) | ((chk["pnl_c_ledger"] - chk["pnl_c_now"]).abs() > 0.05)]
    if len(bad):
        with open(os.path.join(FWD, "a17_forward_mismatch.log"), "a") as f:
            for _, r in bad.iterrows():
                f.write("%s day %d: ledger %d trades %.2fc, recomputed %d trades %.2fc\n" % (stamp, r["date_int"], r["trades_ledger"], r["pnl_c_ledger"], r["trades_now"], r["pnl_c_now"]))
        print("[A17 score] MISMATCH on %d ledger days (ledger kept; see a17_forward_mismatch.log)" % len(bad), flush=True)
    if len(new_days):
        new_days.to_csv(DAYS_CSV, mode="a", header=not os.path.exists(DAYS_CSV), index=False)
        tr_new = tr[tr["date_int"].isin(set(new_days["date_int"]))]
        if len(tr_new): tr_new.assign(recorded_utc=stamp).to_csv(TRADES_CSV, mode="a", header=not os.path.exists(TRADES_CSV), index=False)
    led_d = pd.read_csv(DAYS_CSV); led_d = led_d[led_d["counted"] == 1]
    led_t = pd.read_csv(TRADES_CSV) if os.path.exists(TRADES_CSV) else tr.iloc[:0]
    led_t = led_t[led_t["counted"] == 1] if len(led_t) else led_t
    v = led_t["mv_c"].to_numpy(float) if len(led_t) else np.array([])
    summ = {"updated_utc": stamp, "counted_from": COUNT_FROM, "counted_days": int(len(led_d)), "last_day": (int(led_d["date_int"].max()) if len(led_d) else None),
            "trades": int(len(v)), "mean_c": (round(float(v.mean()), 2) if len(v) else None), "sd_c": (round(float(v.std(ddof=1)), 1) if len(v) > 1 else None),
            "t_by_day": (round(float(B.cl_t(v, led_t["date"].to_numpy())), 2) if len(v) >= 5 else None), "total_c": round(float(v.sum()), 2) if len(v) else 0.0,
            "calls_share_pct": (round(float((led_t["side"] > 0).mean()) * 100, 1) if len(v) else None), "cost_reference_c": 9.0,
            "quantile": meta["q_star"], "warmup_days_scored": int((np.unique(dt) < COUNT_FROM).sum()), "ledger_mismatch_days": int(len(bad))}
    json.dump(summ, open(SUMMARY, "w"), indent=1)
    print("[A17 score] %s | new days written %s | counted days %d, trades %d, mean %s cents, total %s cents" % (
        stamp, new_days["date_int"].tolist(), summ["counted_days"], summ["trades"], summ["mean_c"], summ["total_c"]), flush=True)


if __name__ == "__main__":
    main()
