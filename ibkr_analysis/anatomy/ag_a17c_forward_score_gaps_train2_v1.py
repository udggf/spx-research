#!/usr/bin/env python3
"""Cycle A17c step 2 (`ag_a17c_forward_score_gaps_train2_v1.py`): the forward ledgers of books TS (SPY-only tree) and TQ (tree with
the bar sequences). Same forward feature file, trade rule and append-only ledger logic as books T and S (their scripts are untouched).
  no argument: score both books and update their ledgers.
  `parity`:    the feed check (Yahoo bars against moomoo bars on 20-25 Nov, no outcome read); below 0.99 = that book does not start."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17_final_tree_train2_v1 as T
import ag_a17c_final_tree_gaps_train2_v1 as G

FWD = os.path.join(HERE, "a17_fwd")
# A book runs only once it is STARTED: `model/start_<book>.json` holds its first counted day, written when its model hash and
# feed-parity result are committed (audit of 2 Dec 2026: no shared constant, and a book held back must not break the others).
def started(tag):
    p = os.path.join(T.MODEL_DIR, "start_%s.json" % tag)
    return int(json.load(open(p))["count_from"]) if os.path.exists(p) else None
COLS = ["date_int", "date", "tm", "ent_m", "ex_m", "hold_m", "act", "side", "style", "score", "mv_c", "mv_nodrift_c", "mv_15m_c"]


def scores(F, tag, rows=None):
    X = G.X_of(F, tag, rows)
    return S.ensemble(np.stack([T.predict(X, s, tag) for s in T.SEEDS]), True)


def ledger(tag, F):
    COUNT_FROM = started(tag)
    if COUNT_FROM is None:
        print("[A17c %s] not started (no start file): skipped" % tag, flush=True); return
    meta = json.load(open(os.path.join(T.MODEL_DIR, "meta_%s.json" % tag)))
    pre = os.path.join(FWD, "a17%s_forward_" % tag.lower()); DAYS_CSV, TRADES_CSV = pre + "days.csv", pre + "trades.csv"
    dt = F["dec_dt"].astype(np.int32)
    assert int(dt.min()) >= 20261102, "a row before 2 Nov 2026 reached the forward scorer"
    sc, sct, act = scores(F, tag)
    thr = B.rolling_thr(dt, sc, meta["q_star"])
    tr, _ = B.sim_trades_on_split(dt, F["dec_tm"], F["dec_entm"], F["Y_moves"].astype(np.float32), F["Y_exm"], F["mv_15m"], sct, act, None, np.array(meta["drift_raw_cents"], np.float32), thr)
    tr = tr[COLS].copy() if len(tr) else pd.DataFrame(columns=COLS)
    tr["counted"] = (tr["date_int"] >= COUNT_FROM).astype(int)
    stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()); rows = []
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
        with open(pre + "mismatch.log", "a") as f:
            for _, r in bad.iterrows():
                f.write("%s day %d: ledger %d trades %.2fc, recomputed %d trades %.2fc\n" % (stamp, r["date_int"], r["trades_ledger"], r["pnl_c_ledger"], r["trades_now"], r["pnl_c_now"]))
        print("[A17c %s] MISMATCH on %d ledger days (ledger kept)" % (tag, len(bad)), flush=True)
    if len(new_days):
        new_days.to_csv(DAYS_CSV, mode="a", header=not os.path.exists(DAYS_CSV), index=False)
        tr_new = tr[tr["date_int"].isin(set(new_days["date_int"]))]
        if len(tr_new): tr_new.assign(recorded_utc=stamp).to_csv(TRADES_CSV, mode="a", header=not os.path.exists(TRADES_CSV), index=False)
    led_d = pd.read_csv(DAYS_CSV); led_d = led_d[led_d["counted"] == 1]
    led_t = pd.read_csv(TRADES_CSV) if os.path.exists(TRADES_CSV) else tr.iloc[:0]
    led_t = led_t[led_t["counted"] == 1] if len(led_t) else led_t
    v = led_t["mv_c"].to_numpy(float) if len(led_t) else np.array([])
    summ = {"book": tag, "updated_utc": stamp, "counted_from": COUNT_FROM, "counted_days": int(len(led_d)), "last_day": (int(led_d["date_int"].max()) if len(led_d) else None),
            "trades": int(len(v)), "mean_c": (round(float(v.mean()), 2) if len(v) else None), "sd_c": (round(float(v.std(ddof=1)), 1) if len(v) > 1 else None),
            "t_by_day": (round(float(B.cl_t(v, led_t["date"].to_numpy())), 2) if len(v) >= 5 else None), "total_c": round(float(v.sum()), 2) if len(v) else 0.0,
            "calls_share_pct": (round(float((led_t["side"] > 0).mean()) * 100, 1) if len(v) else None), "cost_reference_c": 9.0,
            "quantile": meta["q_star"], "warmup_days_scored": int((np.unique(dt) < COUNT_FROM).sum()), "ledger_mismatch_days": int(len(bad))}
    json.dump(summ, open(pre + "summary.json", "w"), indent=1)
    print("[A17c %s] %s | new days written %s | counted days %d, trades %d, mean %s cents, total %s cents" % (
        tag, stamp, new_days["date_int"].tolist(), summ["counted_days"], summ["trades"], summ["mean_c"], summ["total_c"]), flush=True)


def parity(tag):
    lvl = json.load(open(os.path.join(T.MODEL_DIR, "meta_%s.json" % tag)))["val_score_level_at_q_star"]
    def load(name):
        F = np.load(os.path.join(FWD, name)); rows = np.where((F["dec_dt"] >= 20261120) & (F["dec_dt"] <= 20261125))[0]
        return (F["dec_dt"][rows].astype(np.int64) * 10000 + F["dec_tm"][rows],) + scores(F, tag, rows)
    k0, sc0, sct0, a0 = load("fwd_SPY.npz")
    for name in ("raw", "clean"):
        k1, sc1, sct1, a1 = load("parity_%s.npz" % name)
        assert (k0 == k1).all(), "row keys differ"
        corr = float(np.corrcoef(sc0, sc1)[0, 1])
        print("[%s] Yahoo, %s volume: score correlation %.4f, mean |diff| %.0f%% of the score sd | same action %.1f%% | same side of the trade level %.1f%% (above it: moomoo %d, Yahoo %d, both %d)" % (
            tag, name, corr, 100 * float(np.abs(sc1 - sc0).mean() / sc0.std()), 100 * float((a0 == a1).mean()), 100 * float(((sct0 >= lvl) == (sct1 >= lvl)).mean()),
            int((sct0 >= lvl).sum()), int((sct1 >= lvl).sum()), int(((sct0 >= lvl) & (sct1 >= lvl)).sum())), flush=True)
        if name == "clean":
            print("[%s] FEED PARITY CHECK:" % tag, "OK" if corr >= 0.99 else "STOP, correlation below 0.99", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "parity":
        for tag in G.BOOKS: parity(tag)
    else:
        F = np.load(os.path.join(FWD, "fwd_SPY.npz"))
        for tag in G.BOOKS: ledger(tag, F)
