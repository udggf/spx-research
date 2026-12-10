"""Cycle 42 (design: CYCLE_LOG_0dte_v1.md, "Cycle 42 design"; committed to git BEFORE the first run). Pure market data, train2, free.
The last documented calendar effect not yet tested: the session before a market holiday. SPY daily bars (dividends included), 2000 - Nov 2026.
H = a session after which the market is closed on at least one weekday (the exchange's holiday schedule is known in advance).
Windows:  PRE-HOL   from the close of the session before H to the close of H (the documented effect: the pre-holiday session itself)   PRIMARY
          OVER-HOL  from the close of H to the close of the next session (held over the holiday)
Control: the same one-day move on all other days, matched by weekday (each event is compared with the average of other days of its weekday).
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle42_pre_holiday_v1.py"""
import json, os, sys
import numpy as np, pandas as pd

H_ = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H_, "mm", "conf_v1", "c37", "data"); sys.path.insert(0, f"{H_}/fwdV")
import fwd_v20_tracker_v1 as trk  # noqa: E402

S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731
D = pd.read_csv(os.path.join(DD, "SPY_daily.csv")); D["date"] = D.date.astype(str).str[:10]; D = D[D.date <= "2026-11-25"].drop_duplicates("date").reset_index(drop=True)
dv = pd.read_csv(os.path.join(DD, "SPY_div.csv")); vxd = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vix = D.date.map(dict(zip(vxd.date.astype(str).str[:10], vxd.close))).to_numpy(float)
G = trk.signals(D, dv, vix); ac = G["ac"]; dt = pd.to_datetime(D.date); DIP = BL(G["A"]) | BL(G["B"]) | BL(G["C"])
ret = (ac / sh(ac, 1) - 1) * 100                                                # the move of each session, close to close
nxt = dt.shift(-1); gap_wd = np.array([np.busday_count(a.date(), b.date()) - 1 if pd.notna(b) else 0 for a, b in zip(dt, nxt)])    # weekdays the market is closed after this session
hol = gap_wd >= 1                                                               # H: the last session before a holiday closure
T = pd.DataFrame(dict(date=D.date, wd=dt.dt.dayofweek, ret=ret, PRE=hol, OVER=np.roll(hol, 1), dip_prev=np.roll(DIP, 1))); T.loc[0, "OVER"] = False
T = T[(T.date >= "2000-02-01") & T.ret.notna()].reset_index(drop=True)          # PRE: this session is H; OVER: the previous session was H
T.to_csv(os.path.join(HERE, "cycle42_sessions_v1.csv"), index=False)
PER = (("2000-2009", "2000", "2009"), ("2010-2015", "2010", "2015"), ("2016-2026", "2016", "2026"))


def stat(X, flag):
    ev = X[X[flag]]; ctl = X[~X.PRE & ~X.OVER]; mu = ctl.groupby("wd").ret.mean(); ex = (ev.ret - ev.wd.map(mu)).to_numpy(float)
    if len(ex) < 3: return dict(n=int(len(ex)))
    t = ex.mean() / (ex.std(ddof=1) / np.sqrt(len(ex))); b = ctl.ret.to_numpy(float); a = ev.ret.to_numpy(float)
    w = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return dict(n=int(len(ex)), mean_pct=round(float(a.mean()), 3), control_mean_pct=round(float(b.mean()), 3), above_same_weekday_pct=round(float(ex.mean()), 3), matched_t=round(float(t), 2), welch_t_all_days=round(float(w), 2),
                win=round(float((a > 0).mean()), 2), without_2_best_above_pct=round(float(np.sort(ex)[:-2].mean()), 3), raw=[float(ex.mean()), float(t)])


res = dict(holiday_sessions=int(T.PRE.sum()), a_year=round(float(T.PRE.sum() / ((pd.Timestamp(T.date.iloc[-1]) - pd.Timestamp(T.date.iloc[0])).days / 365.25)), 1), weekday_of_H=T[T.PRE].wd.value_counts().sort_index().to_dict())
for flag, lab in (("PRE", "PRE-HOL: the pre-holiday session itself"), ("OVER", "OVER-HOL: held over the holiday")):
    r = stat(T, flag); r["by_period"] = {p: {k_: v for k_, v in stat(T[(T.date.str[:4] >= lo) & (T.date.str[:4] <= hi)], flag).items() if k_ in ("n", "above_same_weekday_pct", "matched_t")} for p, lo, hi in PER}
    if flag == "PRE": r["share_entered_on_a_dip_buy_day_pct"] = round(float(T[T.PRE].dip_prev.mean() * 100), 0)
    res[lab] = r; print(lab, {k_: v for k_, v in r.items() if k_ != "raw"}, flush=True)
p = res["PRE-HOL: the pre-holiday session itself"]; recent = p["by_period"]["2016-2026"]
res["verdict"] = "LEAD" if p["raw"][0] > 0 and p["raw"][1] >= 2.5 and recent.get("above_same_weekday_pct", -1) > 0 and recent.get("matched_t", 0) >= 1 else "NO LEAD"
print({k_: v for k_, v in res.items() if k_ in ("holiday_sessions", "a_year", "weekday_of_H", "verdict")}); json.dump(res, open(os.path.join(HERE, "cycle42_results_v1.json"), "w"), indent=1)
