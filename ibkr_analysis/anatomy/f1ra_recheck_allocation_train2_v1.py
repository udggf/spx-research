#!/usr/bin/env python3
"""PREREG F1-RA (`f1ra_recheck_allocation_train2_v1.py`): re-check of the dip-signal next-day call from the 0DTE session's trade files
(read-only), and stake weighting judged leave-one-period-out. Arithmetic only: no quote is priced, nothing is fitted beyond picking
one of 84 written allocations on two periods and applying it to the third."""
import itertools, json, os
import numpy as np
import pandas as pd

C = os.path.expanduser("~/mm/conf_v1"); HERE = os.path.dirname(os.path.abspath(__file__))
SRC = (("2013-2015 (cycle 47)", C + "/c47/cycle47_sessions_v1.csv", "r1601", 2.75),
       ("2016-Apr 2022 (cycle 30)", C + "/c30/cycle30_sessions_v1.csv", "r1601", 6.33),
       ("May 2022-Nov 2026 (cycle 33 file, 16:01 entry)", C + "/cycle33_sessions_v1.csv", "ATM", 4.57))
# Amendment 1 (after the 0DTE session's note): the 2022-2026 leg is read from cycle33_sessions_v1.csv, rows grp == "DIP", column ATM
# (entry at the 16:01 ask). The cycle 29 file's f1 column was entered at 15:55, before the signal's 16:00 close was known.
rng = np.random.default_rng(20261202); out = {"periods": {}}


def tstat(v):
    v = np.asarray(v, float); return float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))) if len(v) > 1 else float("nan")


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))


T = []
print("PART A  re-check from the trade files (returns in % of the premium paid)")
for pi, (nm, path, col, yrs) in enumerate(SRC):
    d = pd.read_csv(path).sort_values("date").reset_index(drop=True)
    if "grp" in d.columns:                                               # the cycle 33 file: trigger letters live in the cycle 29 file, keyed by the next session
        c29 = pd.read_csv(C + "/cycle29_sessions_v1.csv")[["date", "tg"]].rename(columns={"date": "x"})
        d = d.merge(c29[c29["tg"].notna()], on="x", how="left"); d.loc[d["grp"] != "DIP", "tg"] = np.nan
        assert int((d["grp"] == "DIP").sum()) == int(d["tg"].notna().sum()) == 62, "trigger letters did not match the 62 dip days"
    d["pos"] = np.arange(len(d))
    scale = 1.0 if d[col].abs().max() > 20 else 100.0                      # files hold percent; guard in case one holds fractions
    sig = d[d["tg"].notna() & d[col].notna()].copy(); ctl = d[d["tg"].isna() & d[col].notna()]
    r = sig[col].to_numpy(float) * scale; rc = ctl[col].to_numpy(float) * scale
    srt = np.sort(r)[::-1]
    o = {"trades": int(len(r)), "mean": round(float(r.mean()), 1), "t": round(tstat(r), 2), "winners_pct": round(100 * float((r > 0).mean()), 0), "median": round(float(np.median(r)), 1),
         "without_best_3": round(float(srt[3:].mean()), 1), "control_n": int(len(rc)), "control_mean": round(float(rc.mean()), 1), "welch_t": round(welch(r, rc), 2),
         "by_trigger": {k: [int(len(g)), round(float(g.mean()) * scale, 1)] for k, g in sig.groupby("tg")[col]},
         "by_year": {str(k): [int(len(g)), round(float(g.mean()) * scale, 1)] for k, g in sig.groupby(sig["date"].str[:4])[col]},
         "signal_rows_without_a_price": int((d["tg"].notna() & d[col].isna()).sum())}
    out["periods"][nm] = o
    print("  %-30s n %3d | mean %+6.1f%% (t %5.2f) | winners %2.0f%% | median %+6.1f%% | w/o best 3 %+6.1f%% | other days %+5.1f%% (n %d) | Welch t %5.2f" % (nm, o["trades"], o["mean"], o["t"], o["winners_pct"], o["median"], o["without_best_3"], o["control_mean"], o["control_n"], o["welch_t"]))
    print("  %-30s by trigger %s | by year %s | signal days without a price %d" % ("", o["by_trigger"], o["by_year"], o["signal_rows_without_a_price"]), flush=True)
    allsig = d[d["tg"].notna()].copy(); gap = allsig["pos"].diff().fillna(999); allsig["ep"] = (gap > 5).cumsum(); allsig["first"] = (gap > 5)
    s2 = sig.merge(allsig[["date", "ep", "first"]], on="date")
    for _, x in s2.iterrows():
        T.append((x["date"], pi, x["tg"], bool(x["first"]), "%d-%d" % (pi, x["ep"]), float(x[col]) * scale / 100.0))
T = pd.DataFrame(T, columns=["date", "period", "tg", "first", "ep", "r"]).sort_values("date").reset_index(drop=True)
r = T["r"].to_numpy() * 100; ep = T["ep"].to_numpy()
m = r.mean(); se_ep = np.sqrt((pd.Series(r - m).groupby(ep).sum() ** 2).sum()) / len(r); srt = np.sort(r)[::-1]
eps = pd.Series(r).groupby(ep).apply(list); keys = list(eps.index); bm = []
for _ in range(5000):
    pick = rng.integers(0, len(keys), len(keys)); v = np.concatenate([eps[keys[k]] for k in pick]); bm.append(v.mean())
bm = np.array(bm)
out["pooled"] = {"trades": int(len(r)), "episodes": int(len(keys)), "mean": round(float(m), 1), "t_plain": round(tstat(r), 2), "t_by_episode": round(float(m / se_ep), 2),
                 "without_best_5": round(float(srt[5:].mean()), 1), "without_best_10": round(float(srt[10:].mean()), 1), "median": round(float(np.median(r)), 1), "winners_pct": round(100 * float((r > 0).mean()), 0),
                 "share_of_gain_from_best_10_pct": round(100 * float(srt[:10].sum() / r.sum()), 0),
                 "first_signal": [int(T["first"].sum()), round(float(r[T["first"].to_numpy()].mean()), 1)], "later_signals": [int((~T["first"]).sum()), round(float(r[~T["first"].to_numpy()].mean()), 1)],
                 "by_trigger": {k: [int(len(g)), round(float(g.mean()) * 100, 1)] for k, g in T.groupby("tg")["r"]},
                 "resampled_by_episode": {"chance_mean_above_0_pct": round(100 * float((bm > 0).mean()), 1), "chance_mean_above_10_pct": round(100 * float((bm > 10).mean()), 1), "5th_to_95th": [round(float(np.quantile(bm, 0.05)), 1), round(float(np.quantile(bm, 0.95)), 1)]}}
print("\n  POOLED %s" % out["pooled"], flush=True)

# ---------- Part B: stake weighting, leave one period out
BASES = (0.05, 0.075, 0.10, 0.125, 0.15, 0.20, 0.25)
TRIG = {"equal": {"A": 1, "B": 1, "C": 1}, "A doubled": {"A": 2, "B": 1, "C": 1}, "C halved": {"A": 1, "B": 1, "C": 0.5}, "C skipped": {"A": 1, "B": 1, "C": 0}}
EPI = {"equal": (1, 1), "first halved, later 1.5x": (0.5, 1.5), "first skipped": (0, 1)}
GRID = list(itertools.product(BASES, TRIG, EPI)); YRS = [x[3] for x in SRC]
rr = T["r"].to_numpy(); tg = T["tg"].to_numpy(); fi = T["first"].to_numpy(); per = T["period"].to_numpy()


def stakes(a):
    b, tk, ek = a; return np.minimum(0.5, b * np.array([TRIG[tk][x] for x in tg]) * np.where(fi, EPI[ek][0], EPI[ek][1]))


def growth(a, mask):
    s = stakes(a)[mask]; return float(np.log1p(s * np.maximum(rr[mask], -1.0)).sum())


def drop(a, mask):
    w = np.exp(np.cumsum(np.log1p(stakes(a)[mask] * np.maximum(rr[mask], -1.0)))); return float((w / np.maximum.accumulate(np.maximum(w, 1.0)) - 1).min())


BASE = (0.10, "equal", "equal"); res = {"folds": []}; tot = {"picked": 0.0, "base": 0.0, "stake_only": 0.0}; wins = 0
print("\nPART B  stake weighting, leave one period out (growth = log of the account multiple; yearly growth in brackets)")
for h in range(3):
    tr = per != h; te = per == h
    pick = max(GRID, key=lambda a: growth(a, tr)); pick_s = max([(b, "equal", "equal") for b in BASES], key=lambda a: growth(a, tr))
    gp, gb, gs = growth(pick, te), growth(BASE, te), growth(pick_s, te); best_h = max(GRID, key=lambda a: growth(a, te))
    ann = lambda g: round(100 * (np.exp(g / YRS[h]) - 1), 1)  # noqa: E731
    res["folds"].append({"held_out": SRC[h][0], "picked_on_the_other_two": list(pick), "held_out_growth_picked": round(gp, 3), "yearly_pct_picked": ann(gp), "worst_drop_picked_pct": round(100 * drop(pick, te), 0),
                         "held_out_growth_flat_10pct": round(gb, 3), "yearly_pct_flat": ann(gb), "worst_drop_flat_pct": round(100 * drop(BASE, te), 0),
                         "stake_only_pick": pick_s[0], "held_out_growth_stake_only": round(gs, 3), "yearly_pct_stake_only": ann(gs),
                         "best_in_hindsight_on_held_out": list(best_h), "its_growth": round(growth(best_h, te), 3)})
    tot["picked"] += gp; tot["base"] += gb; tot["stake_only"] += gs; wins += gp > gb
    f = res["folds"][-1]
    print("  held out %-30s picked %-48s -> %+.3f (%+.1f%% a year, worst drop %d%%) | flat 10%% %+.3f (%+.1f%%, %d%%) | stake only %.1f%% -> %+.3f (%+.1f%%) | hindsight best %s %+.3f" % (
        SRC[h][0], str(pick), gp, f["yearly_pct_picked"], f["worst_drop_picked_pct"], gb, f["yearly_pct_flat"], f["worst_drop_flat_pct"], 100 * pick_s[0], gs, f["yearly_pct_stake_only"], str(best_h), f["its_growth"]), flush=True)
allm = np.ones(len(rr), bool); best_all = max(GRID, key=lambda a: growth(a, allm)); ytot = sum(YRS)
res["totals"] = {k: round(v, 3) for k, v in tot.items()}; res["folds_where_picked_beats_flat"] = int(wins)
res["weighting_helps"] = bool(wins >= 2 and tot["picked"] > tot["base"])
res["all_180_at_once_flattered"] = {"best": list(best_all), "growth": round(growth(best_all, allm), 3), "yearly_pct": round(100 * (np.exp(growth(best_all, allm) / ytot) - 1), 1), "worst_drop_pct": round(100 * drop(best_all, allm), 0),
                                    "flat_10pct_growth": round(growth(BASE, allm), 3), "flat_10pct_yearly_pct": round(100 * (np.exp(growth(BASE, allm) / ytot) - 1), 1), "flat_10pct_worst_drop_pct": round(100 * drop(BASE, allm), 0),
                                    "flat_by_stake_yearly_pct": {str(b): round(100 * (np.exp(growth((b, "equal", "equal"), allm) / ytot) - 1), 1) for b in BASES}}
print("  totals over the three held-out periods: picked %+.3f | flat 10%% %+.3f | stake only %+.3f | picked beats flat in %d of 3 -> WEIGHTING HELPS: %s" % (tot["picked"], tot["base"], tot["stake_only"], wins, res["weighting_helps"]))
print("  all 180 at once (flattered): %s" % res["all_180_at_once_flattered"], flush=True)
out["allocation"] = res
json.dump(out, open(os.path.join(HERE, "f1ra_results_v1.json"), "w"), indent=1)
print("F1RA_END", flush=True)
