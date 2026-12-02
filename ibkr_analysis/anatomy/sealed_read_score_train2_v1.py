#!/usr/bin/env python3
"""Sealed read, step 2 (plan: PREREG_2026-12-02_sealed-read-may-oct-2026_v1.md; committed BEFORE any sealed row was built).
The four frozen forward books on 1 May - 31 Oct 2026, read ONCE. Models, scores, threshold and trade simulation are the forward scorers'
own functions (imported, not copied): ag_a17e.book_scores / sim, ag_a15.rolling_thr / cl_t / price_fold5_options.
Ledgers per book: capped (2 a day, 10-minute gap), nc (no cap, gap kept), ncg (no cap, no gap = JUDGED, owner 2 Dec 19:01 AEST).
Reading rule per book on ncg: PASS = trades >= 120, mean >= +12 cents, day-by-day t >= 2.0 (T) / 2.5 (S, TS, TQ), mean > 0 without the
5 best days, real next-day option net > 0.  FAIL = mean <= 0 or real next-day option net <= 0.  Otherwise UNCLEAR.
Usage (train2, from ~/mm/ag_work/sealed_read):  python -I -W ignore sealed_read_score_train2_v1.py check   (inputs only: counts and dates, NO outcome)
                                                python -I -W ignore sealed_read_score_train2_v1.py read    (the one read)"""
import glob, json, math, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); AGW = os.path.dirname(HERE); sys.path.insert(0, AGW)
FIRST_ROW, FIRST, LAST, COST = 20260202, 20260501, 20261031, 9.0
BOOKS = ("T", "S", "TS", "TQ"); T_BAR = {"T": 2.0, "S": 2.5, "TS": 2.5, "TQ": 2.5}; LEDGERS = (("capped", 2, 10), ("nc", None, 10), ("ncg", None, 0))


def load():
    F = np.load(os.path.join(HERE, "sealed_SPY.npz")); dt = F["dec_dt"].astype(np.int32)
    assert int(dt.min()) >= FIRST_ROW and int(dt.max()) <= LAST, "a row outside 2 Feb - 31 Oct 2026 reached the sealed scorer"
    assert (np.diff(dt) >= 0).all(), "rows are not in day order"
    u = np.unique(dt); assert int((u < FIRST).sum()) >= 60, "fewer than 60 warm-up days before 1 May"; assert int((u >= FIRST).sum()) == 127, "counted days are not the 127 sessions of 1 May - 30 Oct 2026"
    return F, dt


def prepare(F, dt, B, E):
    """Everything that can fail, for all four books and the benchmark, BEFORE any trade is simulated (review fix 2). No outcome is read here."""
    P = {}
    for book in BOOKS:
        r = E.book_scores(F, book); assert r is not None, "book %s has no start file" % book
        q_star, drift, _, sc, sct, act = r; thr = B.rolling_thr(dt, sc, q_star); assert np.isfinite(thr[dt >= FIRST]).all(), "no threshold on a counted day (%s)" % book
        assert len(sc) == len(dt) and np.isfinite(sc).all(), "bad scores (%s)" % book
        P[book] = (q_star, drift, sc, sct, act, thr)
    return P


def check():
    F, dt = load(); u = np.unique(dt); c = u[u >= FIRST]; per = pd.Series(dt).value_counts()
    print("[sealed check] rows", len(dt), "| days", len(u), int(u[0]), int(u[-1]), "| warm-up days", int((u < FIRST).sum()), "| counted days", len(c), int(c[0]), int(c[-1]),
          "| rows a day: min", int(per.min()), "median", int(per.median()), "max", int(per.max()), "| arrays", {k: F[k].shape for k in ("Xctx", "X1m", "X5m", "Y_moves")}, flush=True)
    q = pd.read_parquet(os.path.join(HERE, "sealed_atm_quotes.parquet")); qd = set(q[q.dte == 1].date); cd = {"%d-%02d-%02d" % (x // 10000, x // 100 % 100, x % 100) for x in c}
    print("[sealed check] counted days with next-day option quotes:", len(cd & qd), "of", len(cd), "| without:", sorted(cd - qd), flush=True)
    vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_History_ext.csv")); vd = pd.to_datetime(vx["DATE"], format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int); have = set(vd)
    print("[sealed check] VIX file: last date", int(vd.max()), "| input days (2 Feb - 30 Oct) missing from it:", [int(x) for x in u if int(x) not in have], flush=True)
    import ag_a15_score_train2_v1 as B
    import ag_a17e_forward_score_nocap_train2_v1 as E
    P = prepare(F, dt, B, E); bm = benchmark(B)
    print("[sealed check] all four books load and score; thresholds exist on every counted day; quantiles", {k: v[0] for k, v in P.items()}, "| benchmark builds:", bool(len(bm) >= 0), "(no outcome printed)", flush=True)


def stats(tr, n_days, quotes, B):
    if not len(tr): return dict(n=0, market_days=n_days)
    mv = tr["mv_c"].to_numpy(float); d = tr["date"].to_numpy(); dm = pd.Series(mv).groupby(d).mean(); ds = pd.Series(mv).groupby(d).sum().sort_values(ascending=False)
    wo5 = float(mv[~np.isin(d, list(ds.head(5).index))].mean()) if len(ds) > 5 else float("nan"); h1 = (tr["date_int"] < 20260801).to_numpy()
    day_t = float(dm.mean() / dm.std() * math.sqrt(len(dm))) if len(dm) > 2 and dm.std() > 0 else float("nan")
    o1 = B.price_fold5_options(tr, quotes, 1, "1DTE"); o0 = B.price_fold5_options(tr, quotes, 0, "0DTE")
    return dict(n=int(len(tr)), market_days=n_days, days_with_a_trade=int(len(ds)), trades_per_day=round(len(tr) / n_days, 2), calls_pct=round(float((tr["side"] > 0).mean() * 100), 1),
                win_pct=round(float((mv > 0).mean() * 100), 1), med_hold_m=round(float(tr["hold_m"].median()), 1), mean_c=round(float(mv.mean()), 2), t=round(B.cl_t(mv, d), 2),
                day_by_day_mean_c=round(float(dm.mean()), 2), day_by_day_t=round(day_t, 2), sd_c=round(float(mv.std()), 1), without_5_best_days_c=round(wo5, 2),
                may_jul=[int(h1.sum()), round(float(mv[h1].mean()), 2) if h1.any() else None], aug_oct=[int((~h1).sum()), round(float(mv[~h1].mean()), 2) if (~h1).any() else None],
                total_c=round(float(mv.sum()), 1), mean_after_9c_cost=round(float(mv.mean() - COST), 2), nodrift_mean_c=round(float(tr["mv_nodrift_c"].mean()), 2),
                real_quotes_1dte={k: v for k, v in o1.items() if k != "label"}, real_quotes_0dte={k: v for k, v in o0.items() if k != "label"},
                _raw=dict(mean=float(mv.mean()), day_t=day_t, wo5=wo5, o1=float(o1.get("net_pct", float("nan")))))


def benchmark(B):
    """A17d's plain-reversal rule on the same moomoo bars (Feb - Oct 2026; counted from 1 May)."""
    fs = [f for f in sorted(glob.glob(os.path.expanduser("~/mm/in/moomoo/1m/SPY/*.parquet"))) if "2026-01" <= os.path.basename(f)[:7] <= "2026-10"]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw["time_key"].astype(str))
    raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = ts.dt.hour * 60 + ts.dt.minute
    b = raw[(raw["date"] >= "2026-02-02") & (raw["date"] <= "2026-10-31") & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"])
    o = {(d, int(m)): v for d, m, v in zip(b["date"], b["m"], b["open"])}; c = {(d, int(m)): v for d, m, v in zip(b["date"], b["m"], b["close"])}; rows = []
    for d in sorted(b["date"].unique()):
        for m in range(585, 931, 15):
            if all(k in c for k in ((d, m), (d, m + 1), (d, m + 16))) and (d, m - 14) in o:
                rows.append((int(d.replace("-", "")), d, m, -(c[(d, m)] / o[(d, m - 14)] - 1.0), (c[(d, m + 16)] / c[(d, m + 1)] - 1.0) * 68000.0))
    R = pd.DataFrame(rows, columns=["date_int", "date", "m", "score", "fwd_c"]); dt = R["date_int"].to_numpy(); sc = R["score"].to_numpy(); thr = B.rolling_thr(dt, np.abs(sc), 0.90); tr, cur, busy = [], None, -1
    for i in range(len(R)):
        if dt[i] != cur: cur, busy = dt[i], -1
        if abs(sc[i]) >= thr[i] and sc[i] != 0 and R["m"].iat[i] > busy:
            tr.append(dict(date_int=int(dt[i]), date=R["date"].iat[i], mv_c=round(float(np.sign(sc[i]) * R["fwd_c"].iat[i]), 2))); busy = R["m"].iat[i] + 16
    T = pd.DataFrame(tr, columns=["date_int", "date", "mv_c"]); return T[T["date_int"] >= FIRST]


def read():
    import ag_a15_score_train2_v1 as B
    import ag_a17e_forward_score_nocap_train2_v1 as E
    F, dt = load(); quotes = pd.read_parquet(os.path.join(HERE, "sealed_atm_quotes.parquet")); days = np.unique(dt[dt >= FIRST]); n_days = len(days)
    P = prepare(F, dt, B, E); ctl = benchmark(B); ctl = ctl[ctl["date_int"].isin(set(days.tolist()))]            # everything that can fail runs before the first simulated trade
    a0 = (dt, F["dec_tm"], F["dec_entm"], F["Y_moves"].astype(np.float32), F["Y_exm"], F["mv_15m"])
    cd = ctl.groupby("date_int")["mv_c"].agg(["sum", "count"]).reindex(days).fillna(0.0); ctl_net = (cd["sum"] - COST * cd["count"]).to_numpy()
    res = dict(plan="PREREG_2026-12-02_sealed-read-may-oct-2026_v1.md", counted_days=[int(days[0]), int(days[-1]), n_days],
               benchmark=dict(n=int(len(ctl)), mean_c=round(float(ctl["mv_c"].mean()), 2), t=round(B.cl_t(ctl["mv_c"].to_numpy(), ctl["date"].to_numpy()), 2), mean_after_9c_cost=round(float(ctl["mv_c"].mean() - COST), 2)), books={})
    for book in BOOKS:
        q_star, drift, sc, sct, act, thr = P[book]
        out = dict(quantile=q_star)
        for tag, cap, gap in LEDGERS:
            tr = E.sim(*a0, sct, act, drift, thr, max_per_day=cap, gap=gap); tr = tr[tr["date_int"] >= FIRST].reset_index(drop=True)
            tr.to_csv(os.path.join(HERE, "sealed_trades_%s_%s.csv" % (book, tag)), index=False); s = stats(tr, n_days, quotes, B)
            if len(tr):
                bd = tr.groupby("date_int")["mv_c"].agg(["sum", "count"]).reindex(days).fillna(0.0); diff = (bd["sum"] - COST * bd["count"]).to_numpy() - ctl_net
                s["minus_benchmark_after_cost_c_per_day"] = round(float(diff.mean()), 2); s["minus_benchmark_t"] = round(float(diff.mean() / (diff.std(ddof=1) / math.sqrt(len(diff)))), 2)
            out[tag] = s
        j = out["ncg"]; w = j.get("_raw")
        if not w or j["n"] < 1: verdict = "UNCLEAR (no trades)"
        elif w["mean"] <= 0 or (np.isfinite(w["o1"]) and w["o1"] <= 0): verdict = "FAIL"
        elif j["n"] >= 120 and w["mean"] >= 12.0 and np.isfinite(w["day_t"]) and w["day_t"] >= T_BAR[book] and np.isfinite(w["wo5"]) and w["wo5"] > 0 and np.isfinite(w["o1"]) and w["o1"] > 0: verdict = "PASS"
        else: verdict = "UNCLEAR"
        if w and np.isfinite(w["o1"]) and abs(w["o1"]) < 0.005: verdict += " (option net within 0.005% of zero: the pricing function rounds to 0.01, read the trades file)"
        for tag, _, _ in LEDGERS: out[tag].pop("_raw", None)
        out["verdict_on_the_judged_ledger"] = verdict; res["books"][book] = out
    json.dump(res, open(os.path.join(HERE, "sealed_read_results_v1.json"), "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"check": check, "read": read}[sys.argv[1]]()
