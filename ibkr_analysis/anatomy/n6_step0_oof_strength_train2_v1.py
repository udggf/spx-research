#!/usr/bin/env python3
"""Plan N6, step 0 (`n6_step0_oof_strength_train2_v1.py`): which fault was it in N2? The check described in Antigravity's audit, A1.
Descriptive. Inside the training rows of the N2 fold with test year 2025 (Dec 2018 to Jun 2024; no row of 2025 is loaded into any
table), the N2 tree is fitted five times, each time with one contiguous block of days held out (5 sessions purged each side), with the
same stop block as the gate (Jul to Dec 2024). Every SPY row of the training years then has a prediction from a model that did not see
its day. Strength tables are printed for the put-target action alone and for the best-of-eight choice, in bands set causally (the
previous 60 scored sessions, strictly prior, first 20 sessions unscored), with day-clustered errors (small-sample corrected), and the
concentration by day of the strongest 2%. The same tables from one fit on all the training rows are printed beside them.
Run with N1_XMKT=1 N1_OUT=n6_step0_out. The gate code is executed as it stands up to its stage switch."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "n1_fit_train2_v1.py"), encoding="utf-8").read()
sys.argv = [sys.argv[0], "step0"]
exec(compile(src[:src.index('if STAGE in ("null", "backnull"):')], "n1_fit_train2_v1.py", "exec"), globals())
assert XRAW.shape[1] == 112, "run with N1_XMKT=1"

F = FOLDS[3]; m_tr = block(F["tr"][0], F["tr"][1], drop_tail=5); m_st = block(F["st"][0], F["st"][1], drop_tail=F["st_drop"])
assert int(dt[m_tr].max()) <= 20240630 and int(dt[m_st].max()) <= 20241231
sess = np.unique(dt[m_tr]); K = 5; edges = np.linspace(0, len(sess), K + 1).astype(int); PUT_T = ACT.index("put_target")
spy_tr = np.where(m_tr & (sym == SPY))[0]; pos = {int(r): i for i, r in enumerate(spy_tr)}
oof = np.full((len(spy_tr), 8), np.nan); u_oof = np.full(len(spy_tr), np.nan)
for k in range(K):
    held = sess[edges[k]:edges[k + 1]]; lo = max(0, edges[k] - 5); hi = min(len(sess), edges[k + 1] + 5); out_s = sess[lo:hi]
    m_fit = m_tr & ~np.isin(dt, out_s); rows = np.where(m_tr & (sym == SPY) & np.isin(dt, held))[0]
    pc, info, _, _ = fit_block(m_fit, m_st, Y, "oof %d (%d..%d held out)" % (k + 1, held[0], held[-1]))
    p = pc(rows); ix = np.array([pos[int(r)] for r in rows]); oof[ix] = p; u_oof[ix] = vol[rows] / info["median_dec_vol_train"]
    P("[step0] block %d: held out %d sessions %d..%d, fitted on %d rows, trees %s [%.0fs]" % (k + 1, len(held), held[0], held[-1], int(m_fit.sum()), info["trees_median_by_action"], time.time() - T0))
assert np.isfinite(oof).all()
pc_all, info_all, _, _ = fit_block(m_tr, m_st, Y, "all training rows (seen)"); ins = pc_all(spy_tr); u_ins = vol[spy_tr] / info_all["median_dec_vol_train"]

d = dt[spy_tr]; o = np.lexsort((tm[spy_tr], d)); days = np.unique(d)
wk = pd.to_datetime(pd.Series(d).astype(str)).dt.strftime("%G%V").to_numpy()


def cr1(v, g):
    v = np.asarray(v, float); n = len(v)
    if n < 2: return float("nan")
    s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / n * np.sqrt(G / max(G - 1, 1)))


def table(pred, uu, name):
    res = {}
    for label, sc, ac in (("put target alone", pred[:, PUT_T], np.full(len(pred), PUT_T)), ("best of eight", pred.max(axis=1), pred.argmax(axis=1))):
        real = Y[spy_tr, ac]; band = np.full(len(sc), -1); top2 = np.zeros(len(sc), bool); top05 = np.zeros(len(sc), bool)
        byday = {x: np.where(d == x)[0] for x in days}
        for i, x in enumerate(days):
            if i < 20: continue
            prior = np.concatenate([sc[byday[y]] for y in days[max(0, i - 60):i]]); q = np.quantile(prior, [0.5, 0.8, 0.95, 0.98, 0.995]); j = byday[x]
            band[j] = np.searchsorted(q[:3], sc[j], side="right"); top2[j] = sc[j] >= q[3]; top05[j] = sc[j] >= q[4]
        rows_out = {}
        for nm, m in (("B1 weakest half", band == 0), ("B2 50-80", band == 1), ("B3 80-95", band == 2), ("B4 strongest 5%", band == 3), ("strongest 2%", top2), ("strongest 0.5%", top05)):
            if not m.any(): rows_out[nm] = None; continue
            rc = real[m]; ru = rc / uu[m]; sh = pd.Series(1.0, index=d[m]).groupby(level=0).sum(); sh = sh / sh.sum()
            rows_out[nm] = {"rows": int(m.sum()), "days": int(len(sh)), "predicted_c": round(float(sc[m].mean()), 1), "real_c": round(float(rc.mean()), 1), "se_c": round(cr1(rc, d[m]), 1),
                            "real_units": round(float(ru.mean()), 1), "se_units": round(cr1(ru, d[m]), 1), "se_units_by_week": round(cr1(ru, wk[m]), 1),
                            "day_herfindahl": round(float((sh ** 2).sum()), 3), "largest_day_share_pct": round(100 * float(sh.max()), 1), "puts_pct": round(100 * float((ac[m] >= 4).mean()))}
        res[label] = rows_out
        P("\n[step0] %s | %s" % (name, label))
        for nm, r in rows_out.items():
            if r is None: P("   %-18s rows 0" % nm); continue
            P("   %-18s rows %6d days %4d | predicted %6.1f | real %7.1f (se %5.1f) cents | %6.1f (se %4.1f, by week %4.1f) units | day concentration %.3f, largest day %4.1f%% | puts %3d%%"
              % (nm, r["rows"], r["days"], r["predicted_c"], r["real_c"], r["se_c"], r["real_units"], r["se_units"], r["se_units_by_week"], r["day_herfindahl"], r["largest_day_share_pct"], r["puts_pct"]))
    return res


out = {"held_out": table(oof, u_oof, "HELD OUT (each day predicted by a model that did not see it)"), "seen": table(ins, u_ins, "SEEN (one fit on all training rows)")}
# the reading rule, fixed before the run (plan N6, step 0)
verdict = {}
for label in ("put target alone", "best of eight"):
    t = out["held_out"][label]; t2 = t["strongest 2%"]; b3 = t["B3 80-95"]
    verdict[label] = None if (t2 is None or b3 is None) else bool(t2["real_units"] > 0 and t2["real_units"] >= b3["real_units"] - 10.0)
if verdict["put target alone"] is False: reading = "DAY-CLUSTER MEMORISING: the top fails already on held-out training days, for the put-target action alone"
elif verdict["best of eight"] is False: reading = "ACTION CHOICE: put target alone holds on held-out days, the best-of-eight choice does not"
elif verdict["put target alone"] and verdict["best of eight"]: reading = "2025 WAS DIFFERENT: the top holds on held-out training days both ways"
else: reading = "NO READING: a band is empty"
out["top_holds_on_held_out_days"] = verdict; out["reading"] = reading
P("\n[step0] top holds on held-out days: %s" % verdict); P("[step0] READING: %s" % reading)
json.dump(out, open(os.path.join(OUT, "n6_step0_results_v1.json"), "w"), indent=1)
P("STEP0_END [%.0fs]" % (time.time() - T0))
