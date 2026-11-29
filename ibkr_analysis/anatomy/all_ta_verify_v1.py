"""Verification of the 19 sweep candidates (PREREG_2026-11-26_all-ta-when-working_v1.md): distinct days, day-block intervals, value counts.
train2:  nice -n 10 ~/mm/venv/bin/python -I all_ta_when_working_v1.py ~/mm <flow parquet> <out dir>"""
import json, os, re, sys, time
import numpy as np, pandas as pd

MM, FLOWX, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402
T0 = time.time(); P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2024)]; TFS = ("1m", "5m", "15m", "1h", "4h", "daily")


def group_of(c):
    toks = c.split("_"); p = toks[0]; tf = next((t_ for t_ in toks if t_ in TFS), ""); at = f" @{tf}" if tf else ""
    if p == "BB": return "Bollinger" + at
    if c in FLOW_COLS: return "Order flow"
    if "dalton" in c: return "Market profile (Dalton)"
    if p == "L1": return ("Swing structure" + at) if tf else "Volatility reading"
    if p == "L2":
        m_ = re.search(r"_sw(15m|1h|4h|daily)_", c)
        if m_: return f"Swing levels @{m_.group(1)}"
        if any(x in c for x in ("_PDH_", "_PDL_", "_PDC_")): return "Prior-day levels"
        if any(x in c for x in ("_ORH_", "_ORL_")): return "Opening range"
        if any(x in c for x in ("_PWH_", "_PWL_", "_PMH_", "_PML_")): return "Weekly / monthly levels"
        if any(x in c for x in ("POC_", "VAH_", "VAL_")): return "Volume profile levels"
        return "Other levels"
    if p == "L3a": return "Volume vs normal" + at
    if p == "L3b": return "Candles" + at
    if p == "L3c":
        code = toks[1] if len(toks) > 1 else ""
        return ("Contraction" if (code.startswith(("NR", "ID", "WS")) or re.match(r"^\d+NR", code)) else "Volume sequences") + at
    if p == "L3d": return "Momentum (RSI / MACD / VWAP)" + at
    if p == "L3e": return "Volume flow (OBV / CMF / Weis)" + at
    if p == "AFML": return "Microstructure" + at
    if p == "L4": return "Playbook B inputs" if c.startswith("L4_B_") else "Playbook E inputs" if c.startswith("L4_E_") else "Daily context"
    if p == "L4s": return "Setups" + at
    if p == "B" or c == "t": return "Clock / base"
    return "Other"


base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
ix = np.where(ok.values)[0]; R = base.iloc[ix].reset_index(drop=True)
assert (R.sort_values(["date", "minute"]).index == R.index).all()
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
# Bollinger on completed 15m / 1h bars (continuous across days): position in the band and band width
mins = base[(base.minute >= 570) & (base.minute <= 959)][["date", "minute", "B_close"]].copy()
BB = {}
for tf, L in (("15m", 15), ("1h", 60)):
    b = mins[(mins.minute - 570 + 1) % L == 0].copy()                       # the last minute of each completed bar
    s = b.B_close.astype(float); mu = s.rolling(20).mean(); sd = s.rolling(20).std(ddof=0)
    b[f"BB_pos_{tf}"] = (s - mu) / (2 * sd); b[f"BB_width_{tf}"] = 4 * sd / mu
    b["key"] = list(zip(b.date, b.minute)); BB[tf] = b
for tf, L in (("15m", 15), ("1h", 60)):
    last_done = R.minute.values - ((R.minute.values - 570 + 1) % L)             # the latest completed bar end at or before the decision minute
    last_done = np.where(((R.minute.values - 570 + 1) % L) == 0, R.minute.values, last_done)
    mp = BB[tf].set_index("key")
    for c in (f"BB_pos_{tf}", f"BB_width_{tf}"):
        R[c] = [mp[c].get((d_, int(m_)), np.nan) for d_, m_ in zip(R.date, last_done)]
excl = set(pd.read_csv(f"{MM}/LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv")["column"].astype(str).str.strip())
bad = ("target_", "o30", "o60", "fwd_", "future_", "next_", "outcome")
srcs = [os.path.join(MM, "out", "full", b) for b in ("L1", "L2", "L3a", "L4", "L3c", "L4s")] + [os.path.join(MM, "antigravity_replay", "wave1b_v1"), os.path.join(MM, "antigravity_replay", "wave1b_extra_v1")]
cols, mats, seen = [], [], set()
for src_ in srcs:
    dd = pd.concat([pd.read_parquet(os.path.join(src_, f"{y}.parquet")) for y in YEARS], ignore_index=True)
    keep = [c for c in dd.columns if c not in ("date", "minute", "t", "asof") and c not in seen and c not in excl and not any(t in c.lower() for t in bad)
            and np.issubdtype(dd[c].dtype, np.number) and group_of(c) not in ("Candles", "Clock / base") and not group_of(c).startswith("Candles")]
    seen.update(dd.columns); mats.append(dd[keep].values[ix].astype(np.float32)); cols += keep; del dd
FL = FlowState(FLOWX).feats(R.date.values, R.minute.values - 570).astype(np.float32)
X = np.column_stack(mats + [FL, R[[c for c in R.columns if c.startswith("BB_")]].values.astype(np.float32)]); cols += list(FLOW_COLS) + [c for c in R.columns if c.startswith("BB_")]
del mats; P(f"{X.shape[1]} indicators, {len(R):,} moments ({time.time() - T0:.0f}s)")
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
    ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
ER = np.array(ER); yrs = R.date.str[:4].values; fit = yrs <= "2019"; red = yrs >= "2020"
G2 = ER >= np.nanquantile(ER[fit], 2 / 3)
dayid = R.date.map(dord).values; first_row_of_day = pd.Series(np.arange(len(R))).groupby(dayid).transform("min").values
Y = {}
for k, h in (("15m", 15), ("60m", 60), ("close", "close")):
    Y[k] = np.array([float(CL[d_].get(955 if h == "close" else m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) for d_, m_ in zip(R.date, R.minute)])
LAG = {"15m": 3, "60m": 12}
rng = np.random.default_rng(26)


def day_boot_hit(hit, msk):
    g = pd.DataFrame(dict(d=dayid[msk], x=hit[msk])).groupby("d").x.agg(["sum", "size"]); A = g.values; idx = rng.integers(0, len(A), (1000, len(A)))
    return np.percentile(A[idx, 0].sum(1) / A[idx, 1].sum(1), [2.5, 97.5])


def diff_boot(hit, on, off):
    a = pd.DataFrame(dict(d=dayid[on], x=hit[on])).groupby("d").x.agg(["sum", "size"]); b = pd.DataFrame(dict(d=dayid[off], x=hit[off])).groupby("d").x.agg(["sum", "size"])
    ud = np.array(sorted(set(a.index) | set(b.index))); A = a.reindex(ud).fillna(0).values; B = b.reindex(ud).fillna(0).values; idx = rng.integers(0, len(ud), (1000, len(ud)))
    return np.percentile(A[idx, 0].sum(1) / np.maximum(A[idx, 1].sum(1), 1) - B[idx, 0].sum(1) / np.maximum(B[idx, 1].sum(1), 1), [2.5, 97.5])



CAND = json.load(open(os.path.join(OUT, "all_ta_summary.json")))["leads_before_bootstrap"]
VER = []
for cd in CAND:
    c, k, gn = cd["indicator"], cd["horizon"], cd["gate"]; j = cols.index(c); x = X[:, j].astype(float); y = Y[k]; fin = np.isfinite(x)
    med = np.nanmedian(x[fit]); raw = np.where(fin, np.sign(x - med), 0.0); okk = np.isfinite(y) & (raw != 0); up = y > 0
    s_ = 1.0 if np.mean((raw[okk & fit] > 0) == up[okk & fit]) >= 0.5 else -1.0; call = raw * s_; hit = np.where(okk, ((call > 0) == up).astype(float), np.nan)
    cs_h = np.cumsum(np.nan_to_num(hit)); cs_n = np.cumsum(okk.astype(float))
    jx = (first_row_of_day - 1) if k == "close" else (np.arange(len(R)) - LAG[k]); jx = np.where(jx >= 0, jx, -1)
    nN = np.where(jx >= 0, cs_n[np.maximum(jx, 0)], 0); hN = np.where(jx >= 0, cs_h[np.maximum(jx, 0)], 0)
    q = np.searchsorted(cs_n, nN - 20, side="left"); rec = np.where(nN >= 20, (hN - np.where(nN - 20 > 0, cs_h[np.minimum(q, len(R) - 1)], 0)) / 20.0, np.nan)
    G1 = rec >= np.nanquantile(rec[fit & okk], 2 / 3)
    gm = {"ungated": np.ones(len(R), bool), "G1 recent record": G1, "G2 trending day": G2, "G4 record and trending": G1 & G2}[gn]
    hasrec = np.isfinite(rec) if gn in ("G1 recent record", "G4 record and trending") else np.ones(len(R), bool)
    on = okk & gm & hasrec & red; off = okk & ~gm & hasrec & red
    vals = pd.Series(x[fin]).value_counts(); ndays = int(len(np.unique(dayid[on])))
    ci = day_boot_hit(hit, on); dci = diff_boot(hit, on, off) if gn != "ungated" else [np.nan, np.nan]
    # one vote per day: the share of days whose ON calls were mostly right
    dd = pd.DataFrame(dict(d=dayid[on], x=hit[on])).groupby("d").x.mean(); dayhit = float((dd > 0.5).mean() + 0.5 * (dd == 0.5).mean())
    VER.append(dict(indicator=c, horizon=k, gate=gn, distinct_values=int(len(vals)), call_share=round(float(okk.mean()), 4), on_rows_2020_23=int(on.sum()), on_days_2020_23=ndays,
                    on_hit=round(float(np.nanmean(hit[on])), 4), ci=[round(float(v), 4) for v in ci], diff_ci=[round(float(v), 4) for v in dci], day_vote_hit=round(dayhit, 4),
                    passes=bool(ci[0] > 0.5 and (gn == "ungated" or dci[0] > 0) and np.nanmean(hit[on]) >= 0.58)))
    P(f"{c[:30]:30s} {k:5s} {gn:24s} values {len(vals):5d} | 2020-23 ON {np.nanmean(hit[on]):.3f} {VER[-1]['ci']} on {on.sum():,} rows / {ndays} days | "
      f"day-vote {dayhit:.3f} | diff {VER[-1]['diff_ci']} -> {'PASS' if VER[-1]['passes'] else 'no'}")
json.dump(VER, open(os.path.join(OUT, "all_ta_verify.json"), "w"), indent=1); P("done")
