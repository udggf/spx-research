#!/usr/bin/env python3
"""Opening the tree, part 2 (`n2_open_calibration_train2_v1.py`), owner 3 Dec 2026: "I need a full analysis".
Descriptive only. Same refit as part 1 (N2, fold with test year 2025, the gate code itself). Question: from its weakest signals to its
strongest, what did the tree predict and what really happened in 2025? All SPY decision rows of 2025 are used (not only the trades),
so outcomes overlap in time: errors are clustered by day. Cents are real cents at $680; "units" are cents at a day of median volatility."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "n1_fit_train2_v1.py"), encoding="utf-8").read()
sys.argv = [sys.argv[0], "open"]
exec(compile(src[:src.index('if STAGE in ("null", "backnull"):')], "n1_fit_train2_v1.py", "exec"), globals())

F = FOLDS[3]; m_tr = block(F["tr"][0], F["tr"][1], drop_tail=5); m_st = block(F["st"][0], F["st"][1], drop_tail=F["st_drop"])
pc, info, models, its = fit_block(m_tr, m_st, Y, "calib 2025")
u = vol / info["median_dec_vol_train"]
BDP = 4      # position of the daily band value in the raw inputs


def table(rows, tag):
    pred = pc(rows); sc = pred.max(axis=1); ac = pred.argmax(axis=1); real = Y[rows, ac]; d = dt[rows]; uu = u[rows]
    days = np.unique(d); byday = {x: np.where(d == x)[0] for x in days}; top = np.zeros(len(rows), bool)       # the 2% bar of the gate: previous 60 sessions, strictly prior
    for i, x in enumerate(days):
        if i < 20: continue
        thr = np.quantile(np.concatenate([sc[byday[y]] for y in days[max(0, i - 60):i]]), 0.98); top[byday[x]] = sc[byday[x]] >= thr
    df = pd.DataFrame({"d": d, "sc": sc, "real": real, "realu": real / uu, "u": uu, "put": ac >= 4, "top": top, "bdp": XRAW[rows, BDP], "apr": (d >= 20250403) & (d <= 20250411)})

    def line(m, name):
        x = df[m]
        if not len(x): P("   %-46s rows 0" % name); return None
        mu = x["real"].mean(); se = float(np.sqrt(((x["real"] - mu).groupby(x["d"]).sum() ** 2).sum()) / len(x))
        r = {"rows": int(len(x)), "days": int(x["d"].nunique()), "predicted_c": round(float(x["sc"].mean()), 1), "real_c": round(float(mu), 1), "se_c": round(se, 1), "real_units": round(float(x["realu"].mean()), 1),
             "volatility_vs_normal": round(float(x["u"].median()), 2), "puts_pct": round(100 * float(x["put"].mean()))}
        P("   %-46s rows %6d days %3d | predicted %6.1f | real %7.1f (se %5.1f) | in units %6.1f | volatility x%.2f | puts %3d%%" % (name, r["rows"], r["days"], r["predicted_c"], r["real_c"], r["se_c"], r["real_units"], r["volatility_vs_normal"], r["puts_pct"]))
        return r

    out = {}; P("\n[calib] %s" % tag)
    q = df["sc"].rank(pct=True)
    for lo, hi, nm in ((0, .5, "weakest half of signals"), (.5, .8, "50th-80th percentile"), (.8, .95, "80th-95th"), (.95, .98, "95th-98th"), (.98, .995, "98th-99.5th"), (.995, 1.01, "strongest 0.5%")):
        out[nm] = line((q > lo) & (q <= hi), nm)
    out["passes the 2% bar"] = line(df["top"], "passes the 2% bar (any size)")
    out["2% bar, predicted 9c or less"] = line(df["top"] & (df["sc"] <= COST), "  of those: predicted 9 cents or less")
    out["2% bar and above 9c (tradable)"] = line(df["top"] & (df["sc"] > COST), "  of those: predicted above 9 cents (tradable)")
    tr = df["top"] & (df["sc"] > COST)
    out["tradable, 3-11 Apr"] = line(tr & df["apr"], "tradable rows, 3-11 Apr")
    out["tradable, rest of the year"] = line(tr & ~df["apr"], "tradable rows, rest of the year")
    out["tradable, SPY low in its daily band"] = line(tr & (df["bdp"] <= -0.5), "tradable, SPY low in its daily band (<= -0.5)")
    out["tradable, SPY mid or high in its daily band"] = line(tr & (df["bdp"] > -0.5), "tradable, SPY mid or high in its daily band")
    out["tradable, volatility under 1.5x normal"] = line(tr & (df["u"] < 1.5), "tradable, volatility under 1.5x normal")
    out["tradable, volatility 1.5x normal or more"] = line(tr & (df["u"] >= 1.5), "tradable, volatility 1.5x normal or more")
    out["tradable puts"] = line(tr & df["put"], "tradable puts"); out["tradable calls"] = line(tr & ~df["put"], "tradable calls")
    P("   share of all rows that are tradable: %.2f%%; share of days with any tradable row: %.0f%%" % (100 * tr.mean(), 100 * df.loc[tr, "d"].nunique() / df["d"].nunique()))
    return out


res = {"test_2025": table(np.where((dt >= F["te"][0]) & (dt <= F["te"][1]) & (sym == SPY) & ROWOK)[0], "SPY, test year 2025 (never seen by this fit)"),
       "train_2019_2024": table(np.where(m_tr & (sym == SPY))[0], "SPY, the training years of this fit (seen: shown only for contrast)")}
json.dump(res, open(os.path.join(OUT, "n2_open_calibration_v1.json"), "w"), indent=1)
P("CALIB_END")
