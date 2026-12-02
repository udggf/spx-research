"""Cycle 41, stage 1 (design: CYCLE_LOG_0dte_v1.md, "Cycle 41 design"; committed to git BEFORE the first run). Pure market data, train2, free.
A kind of input not used so far: the calendar. The documented case is the upward drift ahead of a Federal Reserve decision (8 scheduled
decisions a year, statement at 14:00 New York). Does SPY drift up from the close of the day before (D) into the decision (F), in 2016-2026?
Decision days: the scheduled meetings already on train2 (2016-2023 from ~/mm/zdte_price_map_v1.py, 2021-2026 from the Fed's own calendar page in
~/mm/gex/cal/macro_2021_2026.json; unscheduled meetings excluded).
Windows, all starting at D's close:
  PRE   to 13:55 on F (before the statement)   1-minute bars, December 2018 - April 2026 only (later SPY minutes stay sealed)      PRIMARY
  ON    to F's open                             daily bars, 2016 - November 2026
  DAY   to F's close                            daily bars, 2016 - November 2026 (includes the reaction to the statement)
Control: the same windows on every other day of the same span. Information only: the eve of CPI and of the jobs report (2021-2026, same windows).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle41_fomc_eve_v1.py"""
import glob, json, os, re, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, "mm", "conf_v1", "c37", "data"); sys.path.insert(0, f"{H}/fwdV")
import fwd_v20_tracker_v1 as trk  # noqa: E402

S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731
src = open(os.path.join(H, "mm", "zdte_price_map_v1.py")).read(); F1 = set(re.search(r'FOMC = set\("""(.*?)"""', src, re.S).group(1).split())
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); EVT = {k: {e["date"] for e in MAC if e["kind"] == k} for k in ("FOMC", "CPI", "NFP")}
both = {d for d in F1 if d >= "2021"} ^ {d for d in EVT["FOMC"] if d <= max(F1)}; FOMC = F1 | EVT["FOMC"]
print(f"decision days: {len(FOMC)} ({min(FOMC)} .. {max(FOMC)}); the two sources disagree on {sorted(both)} in their overlap", flush=True)

D = pd.read_csv(os.path.join(DD, "SPY_daily.csv")); D["date"] = D.date.astype(str).str[:10]; D = D[(D.date <= "2026-11-25")].drop_duplicates("date").reset_index(drop=True)
dv = pd.read_csv(os.path.join(DD, "SPY_div.csv")); vxd = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vix = D.date.map(dict(zip(vxd.date.astype(str).str[:10], vxd.close))).to_numpy(float)
G = trk.signals(D, dv, vix); ac = G["ac"]; f_ = ac / D.close.to_numpy(float); o = D.open.to_numpy(float); d = D.date.to_numpy()
day = (sh(ac, -1) / ac - 1) * 100; on = (sh(o * f_, -1) / ac - 1) * 100; nxt = sh(d, -1); DIP = BL(G["A"]) | BL(G["B"]) | BL(G["C"])
T = pd.DataFrame(dict(date=d, nxt=nxt, DAY=day, ON=on, dip=DIP)); T = T[(T.date >= "2016-01-01") & T.DAY.notna()].copy()

# PRE: D's last regular bar (time_key 16:00) to the bar that ends 13:55 on the next session; files up to 2026-04 only
M = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in sorted(glob.glob(os.path.join(H, "mm", "in", "moomoo", "1m", "SPY", "*.parquet"))) if os.path.basename(f)[:7] <= "2026-04"], ignore_index=True)
tk = pd.to_datetime(M.time_key); M["date"] = tk.dt.strftime("%Y-%m-%d"); M["hm"] = tk.dt.strftime("%H:%M"); M["close"] = pd.to_numeric(M.close, errors="coerce")
c16 = M[M.hm == "16:00"].drop_duplicates("date").set_index("date").close; c1355 = M[M.hm == "13:55"].drop_duplicates("date").set_index("date").close
T["PRE"] = (T.nxt.map(c1355) / T.date.map(c16) - 1).to_numpy(float) * 100
for k in ("FOMC", "CPI", "NFP"): T[k] = T.nxt.isin(FOMC if k == "FOMC" else EVT[k])
T.to_csv(os.path.join(HERE, "cycle41_sessions_v1.csv"), index=False)


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean_pct=round(float(a.mean()), 3), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2), median_pct=round(float(np.median(a)), 3),
                                    without_2_best_pct=round(float(np.sort(a)[:-2].mean()), 3))


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


res = dict(decision_days=len(FOMC))
for ev in ("FOMC", "CPI", "NFP"):
    X = T[T.date >= "2021-01-01"] if ev != "FOMC" else T; res[ev] = {}
    for w in ("PRE", "ON", "DAY"):
        a, b = X[X[ev]][w], X[~X[ev]][w]; r = st(a); r["control_mean_pct"] = round(float(np.nanmean(b)), 3); r["minus_control_pct"] = round(float(np.nanmean(a) - np.nanmean(b)), 3); r["welch_t_vs_control"] = round(welch(a, b), 2); r["raw_welch"] = welch(a, b)
        if ev == "FOMC":
            r["by_period"] = {lab: [int(q.notna().sum()), round(float(q.mean()), 3)] for lab, q in ((p, X[X[ev] & (X.date.str[:4] >= lo) & (X.date.str[:4] <= hi)][w]) for p, lo, hi in (("2016-2019", "2016", "2019"), ("2020-2022", "2020", "2022"), ("2023-2026", "2023", "2026")))}
            r["not_on_dip_buy_days"] = st(X[X[ev] & ~X.dip][w]); r["share_on_dip_buy_days_pct"] = round(float(X[X[ev]].dip.mean() * 100), 0)
        res[ev][w] = r
    print("\n== eve of " + ev, flush=True); [print("  ", w, {k_: v for k_, v in r.items() if k_ != "raw_welch"}, flush=True) for w, r in res[ev].items()]
p = res["FOMC"]["PRE"]; res["verdict_stage1"] = "LEAD" if p.get("minus_control_pct", 0) > 0 and p["raw_welch"] >= 2 else "NO LEAD"
print("verdict (eve of a decision, close to 13:55 next day, against all other days):", res["verdict_stage1"]); json.dump(res, open(os.path.join(HERE, "cycle41_results_v1.json"), "w"), indent=1)
