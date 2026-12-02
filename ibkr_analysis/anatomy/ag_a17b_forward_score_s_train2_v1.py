#!/usr/bin/env python3
"""Cycle A17b step 3 (`ag_a17b_forward_score_s_train2_v1.py`): the forward ledger of arm S (SPY-only network), beside arm T.
Same forward feature file, same trade rule and the same append-only ledger logic as `ag_a17_forward_score_train2_v1.py`
(which is left untouched); only the model differs. Scores from 2 Nov 2026 are warm-up; days count from COUNT_FROM."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17b_net_lib_v1 as N

FWD = os.path.join(HERE, "a17_fwd")
COUNT_FROM = 20261202   # valid only because the 12 model files were saved and their hashes committed before 09:30 New York on 2 Dec 2026
DAYS_CSV = os.path.join(FWD, "a17s_forward_days.csv")
TRADES_CSV = os.path.join(FWD, "a17s_forward_trades.csv")
SUMMARY = os.path.join(FWD, "a17s_forward_summary.json")
COLS = ["date_int", "date", "tm", "ent_m", "ex_m", "hold_m", "act", "side", "style", "score", "mv_c", "mv_nodrift_c", "mv_15m_c"]


def main():
    meta = json.load(open(os.path.join(N.MODEL_DIR, "meta.json")))
    F = np.load(os.path.join(FWD, "fwd_SPY.npz"))
    dt = F["dec_dt"].astype(np.int32); tm = F["dec_tm"]; entm = F["dec_entm"]
    assert int(dt.min()) >= 20261102, "a row before 2 Nov 2026 reached the forward scorer"
    qs = N.score(F, N.load_models(), np.arange(len(dt)))
    sc, sct, act = S.ensemble(qs, True)
    thr = B.rolling_thr(dt, sc, meta["q_star"])
    drift = np.array(meta["drift_raw_cents"], np.float32)
    tr, _ = B.sim_trades_on_split(dt, tm, entm, F["Y_moves"].astype(np.float32), F["Y_exm"], F["mv_15m"], sct, act, None, drift, thr)
    tr = tr[COLS].copy() if len(tr) else pd.DataFrame(columns=COLS)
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
        with open(os.path.join(FWD, "a17s_forward_mismatch.log"), "a") as f:
            for _, r in bad.iterrows():
                f.write("%s day %d: ledger %d trades %.2fc, recomputed %d trades %.2fc\n" % (stamp, r["date_int"], r["trades_ledger"], r["pnl_c_ledger"], r["trades_now"], r["pnl_c_now"]))
        print("[A17b score] MISMATCH on %d ledger days (ledger kept; see a17s_forward_mismatch.log)" % len(bad), flush=True)
    if len(new_days):
        new_days.to_csv(DAYS_CSV, mode="a", header=not os.path.exists(DAYS_CSV), index=False)
        tr_new = tr[tr["date_int"].isin(set(new_days["date_int"]))]
        if len(tr_new): tr_new.assign(recorded_utc=stamp).to_csv(TRADES_CSV, mode="a", header=not os.path.exists(TRADES_CSV), index=False)
    led_d = pd.read_csv(DAYS_CSV); led_d = led_d[led_d["counted"] == 1]
    led_t = pd.read_csv(TRADES_CSV) if os.path.exists(TRADES_CSV) else tr.iloc[:0]
    led_t = led_t[led_t["counted"] == 1] if len(led_t) else led_t
    v = led_t["mv_c"].to_numpy(float) if len(led_t) else np.array([])
    summ = {"book": "arm S (SPY-only network)", "updated_utc": stamp, "counted_from": COUNT_FROM, "counted_days": int(len(led_d)), "last_day": (int(led_d["date_int"].max()) if len(led_d) else None),
            "trades": int(len(v)), "mean_c": (round(float(v.mean()), 2) if len(v) else None), "sd_c": (round(float(v.std(ddof=1)), 1) if len(v) > 1 else None),
            "t_by_day": (round(float(B.cl_t(v, led_t["date"].to_numpy())), 2) if len(v) >= 5 else None), "total_c": round(float(v.sum()), 2) if len(v) else 0.0,
            "calls_share_pct": (round(float((led_t["side"] > 0).mean()) * 100, 1) if len(v) else None), "cost_reference_c": 9.0,
            "quantile": meta["q_star"], "warmup_days_scored": int((np.unique(dt) < COUNT_FROM).sum()), "ledger_mismatch_days": int(len(bad))}
    json.dump(summ, open(SUMMARY, "w"), indent=1)
    print("[A17b score] %s | new days written %s | counted days %d, trades %d, mean %s cents, total %s cents" % (
        stamp, new_days["date_int"].tolist(), summ["counted_days"], summ["trades"], summ["mean_c"], summ["total_c"]), flush=True)


if __name__ == "__main__":
    main()
