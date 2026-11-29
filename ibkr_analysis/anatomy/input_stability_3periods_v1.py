"""Each lean input (and the 12 order-flow inputs, the trend record and day efficiency) scored alone in 2016-19, 2020-23 and 2024-25,
with the sign set on 2016-19 (descriptive; for the owner's review of 26 Nov 2026). train2:
  nice -n 10 ~/mm/venv/bin/python -I input_stability_3periods_v1.py ~/mm/in/lockbox_build <out json>"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd

BD, OUTJ = sys.argv[1:3]; sys.path.insert(0, os.path.expanduser("~/mm"))
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
P = lambda *a: print(*a, flush=True)  # noqa: E731
LEAN = {"L2_PDH_d_bp": "Prior-day high distance", "L2_PDL_d_bp": "Prior-day low distance", "L2_PDC_d_bp": "Prior-day close distance",
        "L2_ORH_d_bp": "Opening-range high distance", "L2_ORL_d_bp": "Opening-range low distance", "L2_POC_d_bp": "Volume point of control distance",
        "L2_sw15m_up1_d_bp": "15m swing high distance", "L2_sw15m_dn1_d_bp": "15m swing low distance", "L1_state_15m": "15m trend state", "L1_state_1h": "1h trend state",
        "L1_rv60_bp": "Last-hour volatility", "L4_vix_pct252_prev": "VIX rank (1 year)", "B_gap_bp": "Opening gap", "L4_B_cumrsi2_prev": "2-day RSI sum (yesterday)",
        "B_minutes_to_close": "Minutes to the close", "REC": "Trend signal's recent record", "ER": "Day's path efficiency (trendiness)"}
FLOWN = {"F_spy_nf_15m": "SPY option flow 15m (contracts)", "F_spy_nf_60m": "SPY option flow 60m (contracts)", "F_spy_nf_sess": "SPY option flow, session (contracts)",
         "F_spy_np_15m": "SPY option flow 15m (premium)", "F_spy_np_60m": "SPY option flow 60m (premium)", "F_spy_np_sess": "SPY option flow, session (premium)",
         "F_spy_pc_sess": "SPY put/call volume, session", "F_spy_act_15m": "SPY option activity 15m", "F_qqq_np_15m": "QQQ option flow 15m", "F_qqq_np_sess": "QQQ option flow, session",
         "F_iwm_np_15m": "IWM option flow 15m", "F_iwm_np_sess": "IWM option flow, session"}
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
base = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet")) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
for blk in ("L1", "L2", "L4"):
    want = sorted({c for c in LEAN if c.startswith(blk + "_")})
    d = pd.concat([pd.read_parquet(os.path.join(BD, blk, f"{y}.parquet"), columns=want) for y in YEARS], ignore_index=True)
    for c in want:
        base[c] = d[c].values
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(EARLY)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
FL = FlowState(pd.read_parquet(os.path.join(BD, "flow_spy_qqq_iwm_2016_2025.parquet")), max_date="2025-10-31").feats(R.date.values, R.minute.values - 570)
for j, c in enumerate(FLOW_COLS):
    R[c] = FL[:, j]
for k, h in (("15m", 15), ("60m", 60), ("close", "close")):
    R[f"r_{k}"] = [float(CL[d_].get(955 if h == "close" else m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) for d_, m_ in zip(R.date, R.minute)]
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
    ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
R["ER"] = ER; R["d"] = np.sign(R.L1_state_15m.values)
hit = np.where(R.d != 0, (R.d * R.r_60m > 0).astype(float), np.nan); rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
for i, (d_, m_, x) in enumerate(zip(R.date.values, R.minute.values, hit)):
    while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + 60 <= m_)):
        past.append(pend.popleft()[2])
    if len(past) == 20:
        rec[i] = np.mean(past)
    if np.isfinite(x):
        pend.append((d_, m_, x))
R["REC"] = rec
yrs = R.date.str[:4].values; PER = {"2016-19": (yrs <= "2019"), "2020-23": (yrs >= "2020") & (yrs <= "2023"), "2024-25": yrs >= "2024"}
OUT = []
for c, nm in {**LEAN, **FLOWN}.items():
    x = R[c].values.astype(float); row = dict(col=c, name=nm, group=("Order flow" if c in FLOWN else "Lean list"))
    for k in ("15m", "60m", "close"):
        y = R[f"r_{k}"].values; okk = np.isfinite(x) & np.isfinite(y)
        a0 = roc_auc_score((y[okk & PER["2016-19"]] > 0), x[okk & PER["2016-19"]]); sgn = 1 if a0 >= 0.5 else -1
        for pn, pm in PER.items():
            m = okk & pm
            row[f"{k}|{pn}"] = round(float(roc_auc_score(y[m] > 0, sgn * x[m])), 4) if m.sum() > 500 else None
        row[f"{k}|sign"] = sgn
    OUT.append(row)
    P(f"{nm:38s} " + " | ".join(f"{k}: " + " / ".join(f"{row[f'{k}|{p}']:.3f}" if row[f'{k}|{p}'] is not None else "-" for p in PER) for k in ("15m", "60m", "close")))
json.dump(dict(periods=list(PER), rows=OUT), open(OUTJ, "w"), indent=1); P("done")
