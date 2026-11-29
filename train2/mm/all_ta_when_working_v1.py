"""Every remaining technical indicator, used only when it is working (PREREG_2026-11-26_all-ta-when-working_v1.md).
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


ROWS = []
for j, c in enumerate(cols):
    x = X[:, j].astype(float); fin = np.isfinite(x)
    if fin[fit].mean() < 0.5 or np.nanstd(x[fit]) == 0:
        continue
    med = np.nanmedian(x[fit]); raw = np.where(fin, np.sign(x - med), 0.0)
    for k, y in Y.items():
        okk = np.isfinite(y) & (raw != 0)
        up = (y > 0)
        a_fit = np.mean((raw[okk & fit] > 0) == up[okk & fit]); s = 1.0 if a_fit >= 0.5 else -1.0
        call = raw * s; hit = np.where(okk, ((call > 0) == up).astype(float), np.nan)
        hz = np.nan_to_num(hit); isc = okk.astype(float); cs_h = np.cumsum(hz); cs_n = np.cumsum(isc)
        if k == "close":
            jx = first_row_of_day - 1                                         # outcomes known: earlier days only
        else:
            jx = np.arange(len(R)) - LAG[k]
        jx = np.where(jx >= 0, jx, -1); nN = np.where(jx >= 0, cs_n[np.maximum(jx, 0)], 0)
        p = np.searchsorted(cs_n, nN - 20, side="left")                       # first row where the count reaches nN - 20
        hN = np.where(jx >= 0, cs_h[np.maximum(jx, 0)], 0); hP = np.where(p > 0, cs_h[np.maximum(p - 1, 0)], 0) * (p > 0)
        nP = np.where(p > 0, cs_n[np.maximum(p - 1, 0)], 0) * (p > 0)
        rec = np.where(nN >= 20, (hN - np.where(nN - 20 > 0, hP + (cs_h[np.minimum(p, len(R) - 1)] - hP) * 0, 0)) / 20.0, np.nan)
        # exact: hits among the last 20 calls up to jx = cs_h[jx] - cs_h[q], q = the row holding the (nN-20)-th call
        q = np.searchsorted(cs_n, nN - 20, side="left"); rec = np.where(nN >= 20, (hN - np.where(nN - 20 > 0, cs_h[np.minimum(q, len(R) - 1)], 0)) / 20.0, np.nan)
        G1 = rec >= np.nanquantile(rec[fit & okk], 2 / 3) if np.isfinite(rec[fit & okk]).any() else np.zeros(len(R), bool)
        base_fit = np.nanmean(hit[okk & fit]); base_red = np.nanmean(hit[okk & red])
        for gn, gm in (("ungated", np.ones(len(R), bool)), ("G1 recent record", G1), ("G2 trending day", G2), ("G4 record and trending", G1 & G2)):
            hasrec = np.isfinite(rec) if gn in ("G1 recent record", "G4 record and trending") else np.ones(len(R), bool)
            on = okk & gm & hasrec; off = okk & ~gm & hasrec
            row = dict(indicator=c, family=group_of(c), horizon=k, gate=gn, sign=s, n_on_red=int((on & red).sum()),
                       on_fit=np.nanmean(hit[on & fit]) if (on & fit).any() else np.nan, off_fit=np.nanmean(hit[off & fit]) if (off & fit).any() else np.nan,
                       on_red=np.nanmean(hit[on & red]) if (on & red).any() else np.nan, off_red=np.nanmean(hit[off & red]) if (off & red).any() else np.nan,
                       base_fit=base_fit, base_red=base_red)
            for yy in ("2020", "2021", "2022", "2023"):
                m1, m0 = on & (yrs == yy), off & (yrs == yy)
                row[f"d{yy}"] = (np.nanmean(hit[m1]) - np.nanmean(hit[m0])) if (m1.any() and m0.any()) else (np.nanmean(hit[m1]) - 0.5 if m1.any() else np.nan)
            ROWS.append(row)
    if j % 100 == 0:
        P(f"... {j} of {len(cols)} ({time.time() - T0:.0f}s)")
T = pd.DataFrame(ROWS)
T["stable"] = (T.on_fit > T.off_fit.fillna(0.5)) & (T.on_red > T.off_red.fillna(0.5)) & (T[["d2020", "d2021", "d2022", "d2023"]].gt(0).sum(1) >= 3)
T.loc[T.gate == "ungated", "stable"] = (T.on_fit > 0.5) & (T.on_red > 0.5) & (T[["d2020", "d2021", "d2022", "d2023"]].gt(0).sum(1) >= 3)
cand = T[(T.on_red >= 0.58) & (T.n_on_red >= 1000) & (T.on_fit > T.off_fit.fillna(0.5)) & (T[["d2020", "d2021", "d2022", "d2023"]].gt(0).all(1))]
LEADS = []
for r in cand.itertuples():
    j = cols.index(r.indicator)
    LEADS.append(dict(indicator=r.indicator, horizon=r.horizon, gate=r.gate, on_red=round(r.on_red, 4)))     # bootstrap below only for these few
T.to_csv(os.path.join(OUT, "all_ta_cells.csv.gz"), index=False, compression="gzip")
P(f"\ncells read: {len(T):,} ({T.indicator.nunique()} indicators x 3 horizons x 4 gate settings); candidates reaching 0.58 with the year rule: {len(cand)}")
for k in ("15m", "60m", "close"):
    P(f"\n=== {k}: best stable cell per family on 2020-23 (hit right, ON / OFF; 2016-19 ON / OFF) ===")
    t = T[(T.horizon == k) & T.stable].sort_values("on_red", ascending=False)
    for fam, g in t.groupby("family"):
        r = g.iloc[0]
        P(f"  {fam:36s} {r.gate:24s} {r.indicator[:34]:34s} 2020-23 {r.on_red:.3f} / {r.off_red if r.off_red == r.off_red else float('nan'):.3f} (n {r.n_on_red:,}) | 2016-19 {r.on_fit:.3f} / {r.off_fit if r.off_fit == r.off_fit else float('nan'):.3f}")
    gg = T[T.horizon == k].pivot_table(index="indicator", columns="gate", values="on_red")
    P("  share of indicators where the gate beats ungated on 2020-23: " + ", ".join(f"{g}: {100 * (gg[g] > gg['ungated']).mean():.0f}%" for g in ("G1 recent record", "G2 trending day", "G4 record and trending")))
    P(f"  best ungated: " + "; ".join(f"{r.indicator[:30]} {r.on_red:.3f} (2016-19 {r.on_fit:.3f})" for r in T[(T.horizon == k) & (T.gate == "ungated") & T.stable].sort_values("on_red", ascending=False).head(3).itertuples()))
json.dump(dict(cells=int(len(T)), leads_before_bootstrap=LEADS), open(os.path.join(OUT, "all_ta_summary.json"), "w"), indent=1); P("done")
