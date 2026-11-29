"""Step 1 Condition Map (PREREG_2026-11-22_condition-map_v1.md).
python -I condition_map_v1.py <panel parquet> <spy_daily.csv> <VIX csv> <dividends csv> <out dir> [--labels-only]
Labels from the frozen layers only; outcomes from official closes with real dividends. Cut at 2023-12-31; holdouts sealed."""
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm, spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, N_OF  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PANEL, DAILY, VIXF, DIVF, OUT = sys.argv[1:6]
LABELS_ONLY = "--labels-only" in sys.argv
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
rng = np.random.default_rng(45)
REG = {1: "UP", -1: "DOWN", 0: "SHAKING"}


def rule_a(B, N):
    """frozen Layer 1 Rule A per bar: +1 HH + HL, -1 LH + LL, 0 otherwise (pivots counted once confirmed)."""
    n = B["n"]; ra = np.zeros(n, int); Hs, Ls, jj = [], [], 0; pv = sorted(B["piv"])
    for t in range(n):
        while jj < len(pv) and pv[jj][0] <= t:
            (Hs if pv[jj][2] == "H" else Ls).append(pv[jj][3]); jj += 1
        if len(Hs) >= 2 and len(Ls) >= 2:
            ra[t] = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else (-1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0)
    return ra


def named_levels(P, i):
    """frozen Layer 2 day levels known at the OPEN of day i (same calculations as Panel.day_levels), with names; no ORH / ORL."""
    G = P.G; L = [("PDH", G["high"][i - 1].max()), ("PDL", G["low"][i - 1].min())]
    pw = np.where(P.WEEK < P.WEEK[i])[0]
    if len(pw):
        wd = np.where(P.WEEK == P.WEEK[pw[-1]])[0]
        L += [("PWH", G["high"][wd].max()), ("PWL", G["low"][wd].min())]
        wp = P.profile(list(wd))
        if wp:
            L += [("wPOC", wp[0]), ("wVAH", wp[1]), ("wVAL", wp[2])]
    pm = np.where(P.MONTH < P.MONTH[i])[0]
    if len(pm):
        md = np.where(P.MONTH == P.MONTH[pm[-1]])[0]; L += [("PMH", G["high"][md].max()), ("PML", G["low"][md].min())]
    vp = P.profile([i - 1])
    if vp:
        L += [("POC", vp[0]), ("VAH", vp[1]), ("VAL", vp[2])]
    S = P.swing_levels(); k0 = (i - 1) * 1000 + 389                    # known by the prior close, not broken by it
    m = (S[:, 1] <= k0) & (S[:, 2] > k0) & (S[:, 3] >= 4)              # REVISION 1: DAILY swings only (frozen near_level, daily)
    L += [("swing daily", p) for p in S[m, 0]]
    return L


RANGE = {"PDH", "PDL", "PWH", "PWL", "PMH", "PML", "swing daily"}        # REVISION 1: only range levels can be broken


def build_labels(P):
    G = P.G; D = P.D
    hi, lo, cl = G["high"].max(1), G["low"].min(1), G["close"][:, -1]
    Bd, B4, B1 = P.bars("daily"), P.bars("4h"), P.bars("1h")
    ra_d, ra_4, ra_1 = rule_a(Bd, N_OF["daily"]), rule_a(B4, N_OF["4h"]), rule_a(B1, N_OF["1h"])
    n1 = len(P.bars("1h")["endm"]) // D
    vol = G["volume"].sum(1); rv = vol / pd.Series(vol).rolling(20).median().shift(1).values
    rows = []
    for i in range(1, D):
        p0 = cl[i - 1]; L = [(nm, px) for nm, px in named_levels(P, i) if abs(px - p0) >= 0.01]
        sup = [(nm, px) for nm, px in L if px < p0]; res = [(nm, px) for nm, px in L if px > p0]
        bu = [(nm, px) for nm, px in res if cl[i] > px and nm in RANGE]; bd = [(nm, px) for nm, px in sup if cl[i] < px and nm in RANGE]
        ts = [(nm, px) for nm, px in sup if lo[i] <= px]; tr_ = [(nm, px) for nm, px in res if hi[i] >= px]
        if bu:
            loc, lv = "BREAK UP", max(bu, key=lambda x: x[1])
        elif bd:
            loc, lv = "BREAK DOWN", min(bd, key=lambda x: x[1])
        elif ts and not tr_:
            loc, lv = "AT SUPPORT", min(ts, key=lambda x: x[1])
        elif tr_ and not ts:
            loc, lv = "AT RESISTANCE", max(tr_, key=lambda x: x[1])
        else:
            loc, lv = "MID", ("both sides" if (ts and tr_) else "none", np.nan)
        part = "HEAVY" if rv[i] >= 1.5 else ("LIGHT" if rv[i] <= 0.7 else ("NORMAL" if np.isfinite(rv[i]) else "n/a"))
        d_, h4, h1 = ra_d[i], ra_4[2 * i + 1], ra_1[n1 * i + n1 - 1]
        # underlying numbers for the learner (no inference): nearest levels above / below today's close, in daily ATR(14)
        a_ = Bd["atr"][i]; up_all = [px for _, px in L if px > cl[i]]; dn_all = [px for _, px in L if px < cl[i]]
        up_rng = [px for nm, px in L if px > cl[i] and nm in RANGE]; dn_rng = [px for nm, px in L if px < cl[i] and nm in RANGE]
        num = dict(atr14_daily=round(a_, 3), d_level_above_atr=round((min(up_all) - cl[i]) / a_, 3) if up_all else None,
                   d_level_below_atr=round((cl[i] - max(dn_all)) / a_, 3) if dn_all else None,
                   d_range_above_atr=round((min(up_rng) - cl[i]) / a_, 3) if up_rng else None,
                   d_range_below_atr=round((cl[i] - max(dn_rng)) / a_, 3) if dn_rng else None,
                   n_support_tested=len(ts), n_resistance_tested=len(tr_), n_range_broken_up=len(bu), n_range_broken_down=len(bd),
                   ruleA_daily_num=int(d_), ruleA_4h_num=int(h4), ruleA_1h_num=int(h1), state_daily=int(Bd["st"][i]))
        rows.append(dict(date=P.DAYS[i], close_1m=round(cl[i], 2), prior_close_1m=round(p0, 2), high=round(hi[i], 2), low=round(lo[i], 2),
                         regime=REG[int(d_)], ruleA_4h=REG[int(h4)], ruleA_1h=REG[int(h1)],
                         tf_agree="ALIGNED" if (h4 == d_ and h1 == d_) else "MIXED", location=loc, location_level=lv[0],
                         location_level_px=round(lv[1], 2) if np.isfinite(lv[1]) else None, n_levels=len(L),
                         rvol=round(rv[i], 2) if np.isfinite(rv[i]) else None, participation=part, ultra=bool(rv[i] >= 2.5), **num))
    return pd.DataFrame(rows)


P = Panel(PANEL)
LB = build_labels(P); LB = LB[LB.date <= "2023-12-31"].reset_index(drop=True); LB["yr"] = LB.date.str[:4]
L = []; PR = L.append
PR("CONDITION MAP v1 - PHASE A (REVISION 1: daily level set; only range levels can be broken): LABEL FREQUENCIES ONLY (no outcomes)")
for col in ("regime", "location", "participation", "tf_agree"):
    for per, yrs in (("2016-19", DES), ("2020-23", CON)):
        vc = LB[LB.yr.isin(yrs)][col].value_counts(normalize=True)
        PR(f"  {col:13s} {per}: " + " | ".join(f"{k} {100 * v:.0f}%" for k, v in vc.items()))
PR(f"  ultra (rvol >= 2.5) days: {int(LB.ultra.sum())} | median levels in play per day: {LB.n_levels.median():.0f}")
cells = LB.groupby(["regime", "location", "participation"]).size()
PR(f"  cells with >= 20 days in 2016-19 AND 2020-23: "
   f"{int(((LB[LB.yr.isin(DES)].groupby(['regime', 'location', 'participation']).size() >= 20) & (LB[LB.yr.isin(CON)].groupby(['regime', 'location', 'participation']).size() >= 20)).sum())} of 45")
PR("  location-setting level types: " + ", ".join(f"{k} {v}" for k, v in LB.location_level.value_counts().head(12).items()))
txt = "\n".join(L); print(txt)
open(os.path.join(OUT, "condition_map_v1_phaseA.txt"), "w", encoding="utf-8").write(txt)
if LABELS_ONLY:
    sys.exit(0)

# ============================================================== DATASET BUILD (owner: no outcome inference - targets stored only)
S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]; S = S[(S.date >= "2015-01-01") & (S.date <= "2023-12-31")].reset_index(drop=True)
n = len(S); c, o = S.close.values.astype(float), S.open.values.astype(float); Dv = np.zeros(n)
dv = pd.read_csv(DIVF)
for e, a in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(S.date.values, e))
    if k < n and e <= "2023-12-31":
        Dv[k] += a
tr = np.empty(n); tr[0] = c[0]
for k in range(1, n):
    tr[k] = tr[k - 1] * (c[k] + Dv[k]) / c[k - 1]                  # forward total return (dividends known on the day only)
po = pd.Series(P.G["open"][:, 0], index=P.DAYS)                        # real 09:30 opens (the daily file has 25 copied opens)
o_fix = np.array([po.get(d, np.nan) for d in S.date]); o_fix = np.where(np.isfinite(o_fix), o_fix, o)
r1 = np.r_[np.nan, tr[1:] / tr[:-1] - 1]; mu = pd.Series(r1).rolling(252).mean().values
on = np.r_[np.nan, (o_fix[1:] + Dv[1:]) / c[:-1] - 1]; mu_on = pd.Series(on).rolling(252).mean().values
V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vixs = V.set_index("d").CLOSE
idx = {d: k for k, d in enumerate(S.date)}; K = LB.date.map(idx).values.astype(int)
LB["close_official"] = c[K]; LB["vix_close"] = vixs.reindex(LB.date).values
LB["vix_pct_1y"] = pd.Series(vixs.reindex(S.date).ffill().values).rolling(252, min_periods=60).rank(pct=True).values[K]
LB["spy_trailing_252d_mean_daily"] = mu[K]; LB["spy_trailing_252n_mean_overnight"] = mu_on[K]
# TARGETS for the learner (future returns; never used as inputs; not summarised here)
fw = lambda h: np.where(K + h < n, tr[np.minimum(K + h, n - 1)] / tr[K] - 1, np.nan)
LB["target_ret_overnight"] = np.where(K + 1 < n, on[np.minimum(K + 1, n - 1)], np.nan)
for h in (1, 3, 5):
    LB[f"target_ret_{h}d"] = fw(h); LB[f"target_exc_{h}d"] = LB[f"target_ret_{h}d"] - h * mu[K]
LB["target_exc_overnight"] = LB.target_ret_overnight - mu_on[K]

R = []; PR = R.append
PR(""); PR("=" * 120); PR("CONDITION MAP v1 - INPUT DATASET for the A100 learner (owner: prepare information only; no outcome inference)")
inputs = [c_ for c_ in LB.columns if not c_.startswith("target_") and c_ not in ("yr",)]
targets = [c_ for c_ in LB.columns if c_.startswith("target_")]
PR(f"  days {len(LB)} ({LB.date.min()} .. {LB.date.max()}); input columns {len(inputs)}; target columns {len(targets)} (future returns, stored only)")
PR(f"  inputs: {', '.join(inputs)}"); PR(f"  targets: {', '.join(targets)}")
PR(f"  missing values per input (count): " + ", ".join(f"{c_} {int(LB[c_].isna().sum())}" for c_ in inputs if LB[c_].isna().any()))
# look-ahead check on EVERY input column built from the panel
CUT = os.path.join(OUT, "_tmp_panel_cut_2020.parquet")
A_ = pd.read_parquet(PANEL); A_["d"] = A_["d"].astype(str); A_[A_.d <= "2020-12-31"].to_parquet(CUT, index=False)
LB2 = build_labels(Panel(CUT)); os.remove(CUT)
cmp_cols = [c_ for c_ in LB2.columns if c_ != "date"]
m1 = LB[LB.date <= "2020-12-23"].set_index("date")[cmp_cols]; m2 = LB2[LB2.date <= "2020-12-23"].set_index("date")[cmp_cols].reindex(m1.index)
def _neq(a, b):                                                      # fix: empty cells equal (NaN vs None), numbers compared numerically
    an, bn = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
    if an.notna().sum() == a.notna().sum() and a.notna().any():
        return ~((np.isclose(an, bn, rtol=0, atol=1e-9)) | (an.isna() & bn.isna()))
    return a.fillna("").astype(str) != b.fillna("").astype(str)


neq = pd.DataFrame({c_: _neq(m1[c_], m2[c_]) for c_ in cmp_cols}); ndiff = int(neq.any(axis=1).sum())
PR(f"  LOOK-AHEAD CHECK (every panel-built input rebuilt on data cut at 2020-12-31, compared up to 2020-12-23): days differing {ndiff} of "
   f"{len(m1)}; columns differing: {[c_ for c_ in cmp_cols if neq[c_].any()] or 'none'} -> {'PASS' if ndiff == 0 else 'FAIL'}")
PR(""); PR("10 SAMPLE DAYS FOR AN EYE CHECK (1-minute panel prices, unadjusted; inputs only)")
PR(f"  {'date':10s} {'prior cl':>8s} {'low':>8s} {'high':>8s} {'close':>8s} | {'daily':7s} {'4h':7s} {'1h':7s} | {'location':13s} {'set by':12s} {'level $':>8s} | "
   f"{'lvl up ATR':>10s} {'lvl dn ATR':>10s} | {'rvol':>5s} {'part.':7s} {'VIX':>5s}")
for _, r in LB.iloc[np.linspace(10, len(LB) - 10, 10).astype(int)].iterrows():
    lvp = "" if pd.isna(r.location_level_px) else f"{r.location_level_px:8.2f}"
    fmt = lambda x: "" if pd.isna(x) else f"{x:10.2f}"
    PR(f"  {r.date:10s} {r.prior_close_1m:8.2f} {r.low:8.2f} {r.high:8.2f} {r.close_1m:8.2f} | {r.regime:7s} {r.ruleA_4h:7s} {r.ruleA_1h:7s} | "
       f"{r.location:13s} {str(r.location_level):12s} {lvp:>8s} | {fmt(r.d_level_above_atr)} {fmt(r.d_level_below_atr)} | "
       f"{(r.rvol if pd.notna(r.rvol) else float('nan')):5.2f} {r.participation:7s} {r.vix_close:5.1f}")
LB.drop(columns=["yr"]).to_csv(os.path.join(OUT, "condition_map_daily_v1.csv"), index=False)
PR(""); PR(f"  DATASET: {os.path.join(OUT, 'condition_map_daily_v1.csv')}"); PR("  No outcome statistics were computed or shown (owner's instruction).")
txt = "\n".join(R); print(txt)
open(os.path.join(OUT, "condition_map_v1_report.txt"), "w", encoding="utf-8").write(open(os.path.join(OUT, "condition_map_v1_phaseA.txt"), encoding="utf-8").read() + txt)
