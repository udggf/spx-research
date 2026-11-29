"""Anatomy of the sweep's standout signal: L3c_WVp_1m_cA on a trending day (descriptive; PREREG_2026-11-26_all-ta-when-working_v1.md follow-up).
What the day looks like when it fires, how old the underlying event is, time of day, move size, and whether it adds anything beyond the
day's own direction and the 15-minute trend. train2:  nice -n 10 ~/mm/venv/bin/python -I wvp_signal_anatomy_v1.py ~/mm <out json>"""
import json, os, sys
import numpy as np, pandas as pd

MM, OUTJ = sys.argv[1:3]; sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402

YEARS = [str(y) for y in range(2016, 2024)]; P = lambda *a: print(*a, flush=True)  # noqa: E731
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
L1 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L1", f"{y}.parquet"), columns=["L1_state_15m", "L1_state_1h"]) for y in YEARS], ignore_index=True)
L4 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L4", f"{y}.parquet"), columns=["L4_vix_pct252_prev"]) for y in YEARS], ignore_index=True)
L3 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L3c", f"{y}.parquet"), columns=[f"L3c_WVp_1m_{c}" for c in ("age", "c_age", "cA", "pend")]) for y in YEARS], ignore_index=True)
for D_ in (L1, L4, L3):
    for c in D_.columns:
        base[c] = D_[c].values
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
o930 = {d: s.get(571, np.nan) for d, s in CL.items()}
R["since_open_bp"] = [(CL[d_].get(m_) / o930[d_] - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
R["prior60_bp"] = [(CL[d_].get(m_) / CL[d_].get(m_ - 60, np.nan) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
R["to_close_bp"] = [(CL[d_].get(955, np.nan) / CL[d_].get(m_) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
R["next60_bp"] = [(CL[d_].get(m_ + 60, np.nan) / CL[d_].get(m_) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
    ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
R["er"] = ER; R["yr"] = R.date.str[:4]; fit = R.yr <= "2019"
R["trend_day"] = R.er >= np.nanquantile(R.er[fit], 2 / 3)
R["sig"] = R["L3c_WVp_1m_cA"] == 1
R["day_dir"] = np.sign(R.since_open_bp)
OUT = {}


def summ(m, lab):
    g = R[m & np.isfinite(R.to_close_bp)]; red = g[g.yr >= "2020"]; fi = g[g.yr <= "2019"]
    d = dict(rows=int(len(g)), days=int(g.date.nunique()),
             up_close_1619=round(float((fi.to_close_bp > 0).mean()), 4) if len(fi) else None, up_close_2023=round(float((red.to_close_bp > 0).mean()), 4) if len(red) else None,
             mean_close_bp_1619=round(float(fi.to_close_bp.mean()), 2) if len(fi) else None, mean_close_bp_2023=round(float(red.to_close_bp.mean()), 2) if len(red) else None,
             up_60_2023=round(float((red.next60_bp > 0).mean()), 4) if len(red) else None,
             day_vote_2023=round(float((red.groupby("date").to_close_bp.mean() > 0).mean()), 4) if len(red) else None)
    OUT[lab] = d
    P(f"{lab:62s} rows {d['rows']:6,} days {d['days']:5,} | up to close 2016-19 {d['up_close_1619']} ({d['mean_close_bp_1619']:+} bp) | 2020-23 {d['up_close_2023']} "
      f"({d['mean_close_bp_2023']:+} bp), day vote {d['day_vote_2023']} | next 60 min up {d['up_60_2023']}")


P("=== 1. How often, and what the day looks like when it fires (signal = cA 1) ===")
P(f"signal on {100 * R.sig.mean():.1f}% of moments; on trending-day moments {100 * R.sig[R.trend_day].mean():.1f}%")
for lab, m in (("signal", R.sig), ("signal on a trending day", R.sig & R.trend_day)):
    g = R[m]
    P(f"  {lab}: day so far DOWN {100 * (g.day_dir < 0).mean():.0f}% / UP {100 * (g.day_dir > 0).mean():.0f}%; 15m state "
      + str({int(k): round(100 * v, 0) for k, v in g.L1_state_15m.value_counts(normalize=True).sort_index().items()}) + "; 1h state "
      + str({int(k): round(100 * v, 0) for k, v in g.L1_state_1h.value_counts(normalize=True).sort_index().items()}))
    P(f"    minutes since the confirmation (1m bars): median {g.L3c_WVp_1m_c_age.median():.0f}, quartiles {g.L3c_WVp_1m_c_age.quantile(.25):.0f} - {g.L3c_WVp_1m_c_age.quantile(.75):.0f}; "
      f"since the event: median {g.L3c_WVp_1m_age.median():.0f}; SPY since open median {g.since_open_bp.median():+.0f} bp; prior 60 min median {g.prior60_bp.median():+.0f} bp")
P("\n=== 2. The signal against the obvious alternatives (to the close) ===")
summ(np.ones(len(R), bool), "all moments")
summ(R.trend_day, "trending day")
summ(R.trend_day & (R.day_dir < 0), "trending day, DOWN so far")
summ(R.trend_day & (R.day_dir > 0), "trending day, UP so far")
summ(R.sig & R.trend_day, "SIGNAL on a trending day")
summ(R.sig & R.trend_day & (R.day_dir < 0), "SIGNAL, trending day, DOWN so far")
summ(R.sig & R.trend_day & (R.day_dir > 0), "SIGNAL, trending day, UP so far")
summ(~R.sig & R.trend_day & (R.day_dir < 0), "no signal, trending day, DOWN so far")
summ(~R.sig & R.trend_day & (R.day_dir > 0), "no signal, trending day, UP so far")
summ(R.trend_day & (R.L1_state_15m == -2), "trending day, 15m confirmed DOWN")
summ(R.sig & R.trend_day & (R.L1_state_15m == -2), "SIGNAL, trending day, 15m confirmed DOWN")
summ(~R.sig & R.trend_day & (R.L1_state_15m == -2), "no signal, trending day, 15m confirmed DOWN")
summ(R.sig & ~R.trend_day, "SIGNAL on a NON-trending day")
P("\n=== 3. Freshness of the confirmation (signal on a trending day) ===")
for lo_, hi_ in ((0, 15), (15, 60), (60, 120), (120, 999)):
    summ(R.sig & R.trend_day & (R.L3c_WVp_1m_c_age >= lo_) & (R.L3c_WVp_1m_c_age < hi_), f"confirmed {lo_}-{hi_} minutes ago")
P("\n=== 4. Time of day (signal on a trending day) ===")
for lo_, hi_, lab in ((600, 690, "10:00-11:30"), (690, 810, "11:30-13:30"), (810, 901, "13:30-15:00")):
    summ(R.sig & R.trend_day & (R.minute >= lo_) & (R.minute < hi_), lab)
    summ(~R.sig & R.trend_day & (R.day_dir < 0) & (R.minute >= lo_) & (R.minute < hi_), lab + " no signal, trending DOWN day")
P("\n=== 5. VIX rank (signal on a trending day) ===")
for lo_, hi_ in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1.01)):
    summ(R.sig & R.trend_day & (R.L4_vix_pct252_prev >= lo_) & (R.L4_vix_pct252_prev < hi_), f"VIX rank {lo_:.2f}-{hi_:.2f}")
P("\n=== 6. Year by year (signal on a trending day vs trending day without it) ===")
for y in YEARS:
    a = R[R.sig & R.trend_day & (R.yr == y)]; b = R[~R.sig & R.trend_day & (R.yr == y)]
    P(f"  {y}: signal up {100 * (a.to_close_bp > 0).mean():.1f}% ({a.to_close_bp.mean():+.1f} bp, {a.date.nunique()} days) | no signal {100 * (b.to_close_bp > 0).mean():.1f}% ({b.to_close_bp.mean():+.1f} bp)")
g = R[R.sig & R.trend_day & (R.yr >= "2020")]; dd = g.groupby("date").agg(first_min=("minute", "min"), to_close=("to_close_bp", "first"), since_open=("since_open_bp", "first"))
P("\n=== 7. Ten example days, 2020-23 (first signal moment, SPY since open then, SPY from then to the close) ===")
for d_, r in dd.sample(10, random_state=3).sort_index().iterrows():
    P(f"  {d_} first at {int(r.first_min) // 60:02d}:{int(r.first_min) % 60:02d}, since open {r.since_open:+.0f} bp, then to the close {r.to_close:+.0f} bp")
json.dump(OUT, open(OUTJ, "w"), indent=1); P("done")
