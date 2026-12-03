#!/usr/bin/env python3
"""PREREG_2026-12-03_reversal-scorecard-r2-confirmed-turn_v1.md (`r2_confirmed_turn_train2_v1.py`). No model fitted; no reserved period."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L
import r2_bulkowski_patterns_lib as B

P = lambda *a: print(*a, flush=True)  # noqa: E731
COST = 9.0
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "R2"); assert H.keep(dt).all()
X = Z["X1"].astype(np.float64); N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}
b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5)
push = (sym == 0) & (np.abs(b5) >= 1.0) & (s * X[:, N["m_rsi6_5m"]] >= 0.8) & (s * X[:, N["c_body5m"]] > 0) & (tm <= 900)
ev = np.where(push)[0]; ev = ev[np.lexsort((tm[ev], dt[ev]))]; keep = []; last = {}
for r in ev:
    if dt[r] in last and tm[r] - last[dt[r]] < 30: continue
    keep.append(r); last[dt[r]] = tm[r]
ev = np.array(keep); P("events: %d (from %d push decisions)" % (len(ev), int(push.sum())))

rth = L.load_rth("SPY"); rth["di"] = L.date_int(rth["date"]); F = L.stage1_new(rth); S1 = F[:, L.NEW12.index("s_vol_tod5m")]
o, h, l, c = (rth[x].to_numpy(float) for x in ("open", "high", "low", "close")); m = rth["m"].to_numpy(np.int64); di = rth["di"].to_numpy()
g = rth["date"].to_numpy(); ma20 = pd.Series(c).groupby(g).transform(lambda x: x.rolling(20, min_periods=10).mean()).to_numpy()
body = np.abs(c - o); avgb = pd.Series(body).groupby(g).transform(lambda x: x.rolling(20, min_periods=10).mean().shift(1)).to_numpy()
key = di * 1000 + m
pat = {}
for k in (1, 5):
    fb = B.frame_bars(rth, k); bear, bull = B.detect(fb); bk = L.date_int(fb["date"]) * 1000 + fb["m"].to_numpy(np.int64); pat[k] = (bk, bear.any(axis=1), bull.any(axis=1))


def pattern_at(kk, t, sg):
    bk, be, bu = pat[kk]; j = np.searchsorted(bk, t, side="right") - 1
    return j >= 0 and bk[j] // 1000 == t // 1000 and bool(be[j] if sg > 0 else bu[j])


rows = []
for r in ev:
    sg = s[r]; i0 = int(np.searchsorted(key, dt[r] * 1000 + tm[r])); assert key[i0] == dt[r] * 1000 + tm[r]
    ext = h[i0] if sg > 0 else l[i0]; first = None; votes_at = None
    for t in range(1, 16):
        i = i0 + t
        if i + 31 >= len(c) or di[i] != dt[r]: break
        ext_new = (h[i0:i + 1].max() if sg > 0 else l[i0:i + 1].min()); held = (ext_new <= ext) if sg > 0 else (ext_new >= ext)
        v = [pattern_at(1, key[i], sg) or pattern_at(5, key[i], sg),
             (sg * (c[i] - o[i]) < 0) and body[i] > avgb[i] and min(o[i], c[i]) <= min(o[i - 1], c[i - 1]) and max(o[i], c[i]) >= max(o[i - 1], c[i - 1]),
             sum(sg * (c[i - q] - c[i - q - 1]) < 0 for q in range(3)) >= 2,
             sg * (c[i] - ma20[i]) < 0,
             S1[i] >= np.log1p(1.5),
             bool(held)]
        if sum(v) >= 3 and first is None: first = t; votes_at = v
    def fade(t_dec, hold):
        i = i0 + t_dec + 1; j = i + hold
        if j >= len(c) or di[j] != dt[r]: return np.nan
        return -sg * (c[j] - c[i]) / c[i] * 68000.0
    rows.append({"date": int(dt[r]), "tm": int(tm[r]), "push": int(sg), "confirmed_at": first, "votes": votes_at,
                 "conf30": fade(first, 30) if first else np.nan, "conf15": fade(first, 15) if first else np.nan, "ctrl30": fade(5, 30), "ctrl15": fade(5, 15)})
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "n6_out", "r2_confirmed_turn_trades_v1.csv"), index=False)
wk = pd.to_datetime(R["date"].astype(str)).dt.strftime("%G%V").to_numpy()


def cr1(v, g):
    v = np.asarray(v, float); q = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1))) if G > 1 else float("nan")


def boot(m, col):
    v = R[col].to_numpy()[m] - COST; w = wk[m]; ws = pd.Series(v - v.mean()).groupby(w).sum().to_numpy() / len(v)
    return float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(ws))) @ ws) >= v.mean()).mean())


out = {}
for nm, lo, hi in (("look 2019-2020", 0, 20201231), ("check 2022-2024", 20220110, 20241231), ("2025 to 19 Nov", 20250101, 20251119)):
    pm = (R["date"] >= lo) & (R["date"] <= hi); cf = pm & R["conf30"].notna(); ct = pm & R["ctrl30"].notna(); o2 = {"events": int(pm.sum()), "confirmed": int(cf.sum())}
    for lab, mm, col in (("confirmed fade, 30 min", cf, "conf30"), ("confirmed fade, 15 min", cf & R["conf15"].notna(), "conf15"), ("control fade at +6 min, 30 min", ct, "ctrl30"), ("control fade at +6 min, 15 min", pm & R["ctrl15"].notna(), "ctrl15")):
        v = R.loc[mm, col].to_numpy() - COST
        o2[lab] = {"n": int(mm.sum()), "after_cost_c": round(float(v.mean()), 1) if len(v) else None, "se": round(cr1(v, R.loc[mm, "date"].to_numpy()), 1) if len(v) > 1 else None, "win_pct": round(100 * float((v + COST > 0).mean()), 1) if len(v) else None}
    o2["p_confirmed_30"] = boot(cf.to_numpy(), "conf30") if cf.sum() > 1 else None
    out[nm] = o2; P("\n== %s: %d events, %d confirmed (3+ votes within 15 min)" % (nm, o2["events"], o2["confirmed"]))
    for lab in ("confirmed fade, 30 min", "confirmed fade, 15 min", "control fade at +6 min, 30 min", "control fade at +6 min, 15 min"):
        x = o2[lab]; P("   %-32s n %4d | after cost %s +- %s cents | price moved the fade way %s%%" % (lab, x["n"], x["after_cost_c"], x["se"], x["win_pct"]))
    P("   weekly bootstrap one-sided p (confirmed, 30 min, after cost > 0): %s" % o2["p_confirmed_30"])
VN = ["Bulkowski pattern", "engulfing", "follow-through", "middle-line break", "volume", "extreme held"]
cfr = R[R["votes"].notna()]; vs = np.array([v for v in cfr["votes"]]); out["vote_rates_at_confirmation_pct"] = dict(zip(VN, (100 * vs.mean(axis=0)).round(1).tolist()))
P("\nvote rates at the confirming minute: %s" % out["vote_rates_at_confirmation_pct"])
c = out["check 2022-2024"]; l = out["look 2019-2020"]; cc = c["confirmed fade, 30 min"]; ctl = c["control fade at +6 min, 30 min"]
rule = {"check_positive_p005": bool((cc["after_cost_c"] or -1) > 0 and (c["p_confirmed_30"] or 1) <= 0.05), "beats_control": bool((cc["after_cost_c"] or -1e9) > (ctl["after_cost_c"] or 1e9)),
        "at_least_150": bool(cc["n"] >= 150), "look_positive": bool((l["confirmed fade, 30 min"]["after_cost_c"] or -1) > 0)}
rule["pass"] = all(rule.values()); out["rule"] = rule; P("\nRULE: %s -> %s" % (rule, "PASS" if rule["pass"] else "NO PASS"))
json.dump(out, open(os.path.join(HERE, "n6_out", "r2_confirmed_turn_v1.json"), "w"), indent=1, default=str); P("R2_END")
