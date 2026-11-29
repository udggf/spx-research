"""What each input of the LEAN list does: SPY's next move by decile (or state) of the input, and its stand-alone direction score,
2016-2019 and 2020-2023 separately. Descriptive only, nothing is fitted. train2:
  nice -n 10 ~/mm/venv/bin/python -I lean_inputs_profile_v1.py ~/mm <flow parquet> <out json>"""
import json, os, sys
import numpy as np, pandas as pd

MM, FLOWX, OUTJ = sys.argv[1:4]; sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

YEARS = [str(y) for y in range(2016, 2024)]
LEAN = [("L2_PDH_d_bp", "Prior-day high", "distance, bp"), ("L2_PDL_d_bp", "Prior-day low", "distance, bp"), ("L2_PDC_d_bp", "Prior-day close", "distance, bp"),
        ("L2_ORH_d_bp", "Opening-range high", "distance, bp"), ("L2_ORL_d_bp", "Opening-range low", "distance, bp"), ("L2_POC_d_bp", "Volume point of control", "distance, bp"),
        ("L2_sw15m_up1_d_bp", "15m swing high", "distance, bp"), ("L2_sw15m_dn1_d_bp", "15m swing low", "distance, bp"),
        ("L1_state_15m", "15m trend state", "state"), ("L1_state_1h", "1h trend state", "state"),
        ("L1_rv60_bp", "Last-hour volatility", "bp"), ("L4_vix_pct252_prev", "VIX rank (1 year)", "percentile"),
        ("B_gap_bp", "Opening gap", "bp"), ("L4_B_cumrsi2_prev", "2-day RSI sum (yesterday)", "RSI"),
        ("F_spy_nf_15m", "SPY option flow, 15m", "net"), ("B_minutes_to_close", "Minutes to the close", "minutes")]
blocks = {"base": [], "L1": [], "L2": [], "L4": []}
for c, _, _ in LEAN:
    for b in blocks:
        if c.startswith(b + "_") or (b == "base" and c.startswith("B_")):
            blocks[b].append(c); break
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"] + [c for c in blocks["base"] if c != "B_close"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
for b in ("L1", "L2", "L4"):
    if blocks[b]:
        d = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", b, f"{y}.parquet"), columns=blocks[b]) for y in YEARS], ignore_index=True)
        assert len(d) == len(base)
        for c in blocks[b]:
            base[c] = d[c].values
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].reset_index(drop=True)
FS = FlowState(FLOWX); FL = FS.feats(R.date.values, R.minute.values - 570); fc = list(FLOW_COLS)
R["F_spy_nf_15m"] = FL[:, fc.index("F_spy_nf_15m")]


def fwd(d, m, h):
    s = CL[d]; m2 = 955 if h == "close" else m + h
    return float(s.get(m2, np.nan) / s.get(m, np.nan) - 1) * 1e4 if m2 > m else np.nan


H = {"15m": 15, "60m": 60, "close": "close"}
for k, h in H.items():
    R[f"y_{k}"] = [fwd(d, m, h) for d, m in zip(R.date, R.minute)]
yrs = R.date.str[:4]; halves = {"2016-19": yrs <= "2019", "2020-23": yrs >= "2020"}
OUT = dict(rows=int(len(R)), days=int(R.date.nunique()), base_up={k: round(float((R[f'y_{k}'] > 0).mean()), 4) for k in H}, inputs=[])
for c, nm, unit in LEAN:
    x = R[c].astype(float); fin = np.isfinite(x)
    if unit == "state":
        cats = sorted(x[fin].unique()); grp = x; labels = [f"{v:g}" for v in cats]
    else:
        edges = np.unique(np.nanquantile(x[fin], np.linspace(0, 1, 11))); grp = pd.Series(np.searchsorted(edges[1:-1], x, side="right"), index=x.index).where(fin)
        cats = list(range(len(edges) - 1)); labels = [f"{edges[i]:.4g}..{edges[i + 1]:.4g}" for i in cats]
    bins = []
    for cat, lab in zip(cats, labels):
        m = (grp == cat) & fin
        bins.append(dict(label=lab, n=int(m.sum()), **{f"mean_{k}": round(float(R.loc[m, f'y_{k}'].mean()), 3) for k in H},
                         **{f"up_{k}": round(float((R.loc[m, f'y_{k}'] > 0).mean()), 4) for k in H}))
    auc = {}
    for k in H:
        for hn, hm in halves.items():
            mm = fin & hm & np.isfinite(R[f"y_{k}"])
            yy = (R.loc[mm, f"y_{k}"] > 0).astype(int)
            auc[f"{k}|{hn}"] = round(float(roc_auc_score(yy, x[mm])), 4) if yy.nunique() == 2 else None
    OUT["inputs"].append(dict(col=c, name=nm, unit=unit, missing=round(float(1 - fin.mean()), 4), bins=bins, auc=auc))
    print(f"{nm:28s} " + " | ".join(f"{k}: {auc[k + '|2016-19']} -> {auc[k + '|2020-23']}" for k in H), flush=True)
json.dump(OUT, open(OUTJ, "w"), indent=1); print("done", OUT["rows"], "rows")
