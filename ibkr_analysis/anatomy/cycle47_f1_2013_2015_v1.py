"""Cycle 47 (design: CYCLE_LOG_0dte_v1.md, "Cycle 47 design"; committed to git BEFORE any quote is bought). The one lead on years never seen.
Cycle 30's script, unchanged, on 1 Apr 2013 - 31 Dec 2015 (the option quote history starts on 1 Apr 2013). Only these things differ:
  dates, the early closes of those years, the work folder (~/mm/conf_v1/c47), the script's spend cap (US$0.25), SPY daily bars from
  ~/mm/conf_v1/c34/data (the file cycle 30 used starts in 2015), and the signal days, computed with ~/fwdV/fwd_v20_tracker_v1.signals
  (triggers A / B / C, the same function the forward recorder uses; the plan step prints its agreement with cycle 30's list on 2016 - Apr 2022).
In 2013-2015 SPY had Friday expiries only, so the next-session form exists only after Thursday signals. PRIMARY here = cycle 30's second line:
the call of the NEXT LISTED EXPIRY (1 to 5 sessions out), bought at the 16:01 ask on the signal day, sold at the 15:55 bid the next session.
Reading rule (unrounded): SUPPORTS if its mean > 0 and its Welch t against the non-signal days >= 1; CONTRADICTS if the mean <= 0 or the Welch t <= 0;
else UNCLEAR. Pooled with cycle 30's 84 trades of the same form: reported, with the bar t >= 2.5 for "candidate leg".
Steps (train2):  plan  (free)   cost  (free)   pull --approved USD  (only after the owner's yes to the exact amount)   score"""
import json, os, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.join(H, "mm", "conf_v1", "c47"); os.makedirs(HERE, exist_ok=True)
sys.path.insert(0, os.path.join(H, "mm", "conf_v1", "c30")); sys.path.insert(0, os.path.join(H, "mm", "conf_v1")); sys.path.insert(0, f"{H}/fwdV"); sys.path.insert(0, f"{H}/fwdD")
import cycle30_f1_older_spy_v1 as c                                             # noqa: E402

DD = os.path.join(H, "mm", "conf_v1", "c34", "data")
c.T0, c.T1, c.MAX_USD = "2013-04-01", "2015-12-31", 0.25
c.EARLY = {"2013-07-03", "2013-11-29", "2013-12-24", "2014-07-03", "2014-11-28", "2014-12-24", "2015-11-27", "2015-12-24"}
c.QD = os.path.join(HERE, "quotes"); c.J = lambda n: os.path.join(HERE, n)       # noqa: E731
_f2 = c.f2_add; c.f2_add = lambda e: _f2(dict(e, day=e["day"].replace(" c30 ", " c47 "), note="cycle47_f1_2013_2015_v1"))   # noqa: E731


def _spy():
    S = pd.read_csv(os.path.join(DD, "SPY_daily.csv")); S["date"] = S.date.astype(str).str[:10]; return S.drop_duplicates("date").reset_index(drop=True)


def days():
    S = _spy(); d = S.date.tolist(); cl = dict(zip(S.date, S.close)); D = [x for x in d if c.T0 <= x <= c.T1]
    return D, {x: d[d.index(x) + 1] for x in D}, cl


def all_signals():
    import fwd_v20_tracker_v1 as trk
    S = _spy(); dv = pd.read_csv(os.path.join(DD, "SPY_div.csv")); vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vm = dict(zip(vx.date.astype(str).str[:10], vx.close))
    G = trk.signals(S, dv, np.array([vm.get(x, np.nan) for x in S.date.values], float)); B = lambda x: np.nan_to_num(np.asarray(x, float), nan=0).astype(bool)   # noqa: E731
    return {d: ("A" if a else "B" if b else "C") for d, a, b, k in zip(S.date.values, B(G["A"]), B(G["B"]), B(G["C"])) if a or b or k}


def signal_days():
    return {d: t for d, t in all_signals().items() if c.T0 <= d <= c.T1}


c.days, c.signal_days = days, signal_days


def plan():
    A = all_signals(); old = {v["date"] for v in json.load(open(f"{H}/dipq/plan.json")).values() if v["fund"] == "SPY" and "2016-03-24" <= v["date"] <= "2022-04-28"}
    new = {d for d in A if "2016-03-24" <= d <= "2022-04-28"}
    print(f"signal function against cycle 30's list, 24 Mar 2016 - 28 Apr 2022: both {len(old & new)}, only cycle 30's list {len(old - new)}, only the function {len(new - old)}", flush=True)
    sg = signal_days(); print(f"signal days 1 Apr 2013 - 31 Dec 2015: {len(sg)} | by year", {y: sum(d[:4] == y for d in sg) for y in ("2013", "2014", "2015")}, "| by weekday (0 = Monday)", {w: sum(pd.Timestamp(d).weekday() == w for d in sg) for w in range(5)}, flush=True)
    c.plan()
    # amendment 1 (before any quote is bought): until February 2015 the monthly expiry was dated on a SATURDAY (last trade on the Friday), which
    # cycle 30's weekday-only list cannot see, so the sessions of each monthly-expiry week had no expiry. Add it where its last trading day is
    # the next session or later.
    cl = c.client(); D, NX, C = c.days(); P = json.load(open(c.J("plan.json"))); n = 0
    for d in D:
        if P[d]["exp"]: continue
        sat = [e.strftime("%y%m%d") for e in pd.date_range(pd.Timestamp(d) + pd.Timedelta(days=1), pd.Timestamp(d) + pd.Timedelta(days=7)) if e.weekday() == 5 and (e - pd.Timedelta(days=1)).strftime("%Y-%m-%d") >= NX[d]]
        if not sat: continue
        ks = [round(C[d] * 2) / 2 + 0.5 * j for j in range(-8, 9)]; cand = [f"{'SPY':<6s}{e}{r}{int(round(k * 1000)):08d}" for e in sat for k in ks for r in "CP"]
        res = cl.symbology.resolve(dataset=c.DATASET, symbols=cand, stype_in="raw_symbol", stype_out="instrument_id", start_date=d, end_date=(pd.Timestamp(d) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
        live = [x for x in cand if res.get(x)]
        if live: P[d] = dict(x=NX[d], exp=sat[0], syms=live); n += 1
    json.dump(P, open(c.J("plan.json"), "w")); sg = signal_days()
    print(f"amendment 1: Saturday-dated monthly expiry added on {n} sessions; sessions with an expiry now {sum(1 for v in P.values() if v['exp'])} of {len(P)}; signal days with an expiry {sum(1 for x in sg if P[x]['exp'])} of {len(sg)}", flush=True)


def score():
    c.score(); R = pd.read_csv(c.J("cycle30_sessions_v1.csv")); os.replace(c.J("cycle30_sessions_v1.csv"), c.J("cycle47_sessions_v1.csv")); res = json.load(open(c.J("cycle30_results_v1.json"))); os.remove(c.J("cycle30_results_v1.json"))
    res.pop("pooled_2016_2026", None); res.pop("verdict_H1", None); res.pop("verdict_H2_split", None)      # cycle 30's verdict lines do not apply here (its primary was the next-session form)
    a = R[R.tg.notna() & R.next_day.notna()].r1601.dropna().to_numpy(float); b = R[R.tg.isna() & R.next_day.notna()].r1601.dropna().to_numpy(float); w = c.welch(a, b)
    res["cycle47_primary_next_listed_expiry"] = dict(n=int(len(a)), mean_pct=round(float(a.mean()), 1), t=round(c.tstat(a), 2), welch_t_against_other_days=round(w, 2), control_n=int(len(b)), control_mean_pct=round(float(b.mean()), 1),
                                                     without_best_3=round(float(np.sort(a)[:-3].mean()), 1) if len(a) > 5 else None)
    res["cycle47_verdict"] = "SUPPORTS" if a.mean() > 0 and w >= 1 else "CONTRADICTS" if a.mean() <= 0 or w <= 0 else "UNCLEAR"
    o = pd.read_csv(os.path.join(H, "mm", "conf_v1", "c30", "cycle30_sessions_v1.csv")); o = o[o.tg.notna() & o.next_day.notna()].r1601.dropna().to_numpy(float); al = np.concatenate([a, o])
    res["pooled_next_listed_expiry_2013_to_apr_2022"] = dict(n=int(len(al)), mean_pct=round(float(al.mean()), 1), t=round(c.tstat(al), 2), cycle30_alone=[int(len(o)), round(float(o.mean()), 1), round(c.tstat(o), 2)], bar="candidate leg only if t >= 2.5")
    print({k: v for k, v in res.items() if k.startswith("cycle47") or k.startswith("pooled")}); json.dump(res, open(c.J("cycle47_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "pull":
        if len(sys.argv) != 4 or sys.argv[2] != "--approved": sys.exit("pull needs --approved USD (the amount the owner said yes to)")
        c.pull(float(sys.argv[3]))
    else:
        {"plan": plan, "cost": c.cost, "score": score}[step]()
