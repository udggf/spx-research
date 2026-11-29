"""Candle patterns only when needed: past-only gates on fresh 15m / 1h candle signals (PREREG_2026-11-26_candles-when-needed_v1.md).
train2:  nice -n 10 ~/mm/venv/bin/python -I candles_when_needed_v1.py ~/mm <out json>"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd

MM, OUTJ = sys.argv[1:3]; sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402

YEARS = [str(y) for y in range(2016, 2024)]
BULL = ["HAM", "BE", "PRC", "MS", "DJS_B", "IH", "HAR_B", "HX_B", "TWB", "BH_B", "3WS", "CA_B", "RW", "R3M", "SL_B", "DD", "TS_B"]
BEAR = ["HM", "SE", "DCC", "ES", "DJS_T", "SS", "HAR_S", "HX_S", "TWT", "BH_S", "UG2C", "3BC", "CA_S", "FW", "F3M", "SL_S", "GD", "TS_T"]
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
LV = ["L2_PDH_d_bp", "L2_PDL_d_bp", "L2_ORH_d_bp", "L2_ORL_d_bp", "L2_POC_d_bp", "L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp"]
d2 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L2", f"{y}.parquet"), columns=LV) for y in YEARS], ignore_index=True)
for c in LV:
    base[c] = d2[c].values
L3 = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "L3b", f"{y}.parquet")) for y in YEARS], ignore_index=True)
assert len(L3) == len(base)
for tf in ("15m", "1h"):
    bu = sum((L3[f"L3b_{c}_{tf}_age"].values == 0).astype(int) for c in BULL if f"L3b_{c}_{tf}_age" in L3)
    be = sum((L3[f"L3b_{c}_{tf}_age"].values == 0).astype(int) for c in BEAR if f"L3b_{c}_{tf}_age" in L3)
    base[f"c{tf}"] = np.sign(bu - be)
del L3
early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
R["prior60"] = [float(CL[d_].get(m_, np.nan) / CL[d_].get(m_ - 60, np.nan) - 1) for d_, m_ in zip(R.date, R.minute)]
for k, h in (("15m", 15), ("60m", 60), ("close", "close")):
    R[f"r_{k}"] = [float(CL[d_].get(955 if h == "close" else m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
sup = np.zeros(len(R), bool); res = np.zeros(len(R), bool)
for c in ("L2_PDL_d_bp", "L2_ORL_d_bp", "L2_POC_d_bp", "L2_sw15m_dn1_d_bp"):
    v = R[c].values; sup |= (v >= -10) & (v <= 15)
for c in ("L2_PDH_d_bp", "L2_ORH_d_bp", "L2_POC_d_bp", "L2_sw15m_up1_d_bp"):
    v = R[c].values; res |= (v >= -15) & (v <= 10)
yrs = R.date.str[:4].values; fit = yrs <= "2019"; red = yrs >= "2020"; rng = np.random.default_rng(26); OUT = dict(cells={}); LEADS = []


def record(dc, r, h):
    hit = np.where(dc != 0, (dc * r > 0).astype(float), np.nan); rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
    hm = 400 if h == "close" else h
    for i, (d_, m_, x) in enumerate(zip(R.date.values, R.minute.values, hit)):
        while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + hm <= m_)):
            past.append(pend.popleft()[2])
        if len(past) == 20:
            rec[i] = np.mean(past)
        if np.isfinite(x):
            pend.append((d_, m_, x))
    return hit, rec


def boot(on, off, hit):
    a = pd.DataFrame(dict(date=R.date.values[on], x=hit[on])).groupby("date").x.agg(["sum", "size"]); b = pd.DataFrame(dict(date=R.date.values[off], x=hit[off])).groupby("date").x.agg(["sum", "size"])
    ud = np.array(sorted(set(a.index) | set(b.index))); A = a.reindex(ud).fillna(0).values; B = b.reindex(ud).fillna(0).values
    idx = rng.integers(0, len(ud), (2000, len(ud))); ha = A[idx, 0].sum(1) / np.maximum(A[idx, 1].sum(1), 1); hb = B[idx, 0].sum(1) / np.maximum(B[idx, 1].sum(1), 1)
    return [round(float(v), 4) for v in np.percentile(ha, [2.5, 97.5])], [round(float(v), 4) for v in np.percentile(ha - hb, [2.5, 97.5])]


for fam, hzs in (("15m", ("15m", "60m")), ("1h", ("60m", "close"))):
    dc = R[f"c{fam}"].values; call = dc != 0
    print(f"family {fam}: fresh calls on {100 * call.mean():.1f}% of moments ({int(call.sum()):,}); bullish {int((dc > 0).sum()):,}, bearish {int((dc < 0).sum()):,}", flush=True)
    for k in hzs:
        r = R[f"r_{k}"].values; hit, rec = record(dc, r, 15 if k == "15m" else (60 if k == "60m" else "close"))
        fin = np.isfinite(hit); c1 = np.nanquantile(rec[fit & call], 2 / 3)
        g2 = ((dc > 0) & sup) | ((dc < 0) & res); g3 = ((dc > 0) & (R.prior60.values < 0)) | ((dc < 0) & (R.prior60.values > 0)); g1 = rec >= c1
        G = {"G1 recent record": g1, "G2 at a level": g2, "G3 after a move": g3, "G4 level and move": g2 & g3, "G5 record and move": g1 & g3}
        base_hit = {p: round(float(np.nanmean(hit[call & fin & pm])), 4) for p, pm in (("2016-19", fit), ("2020-23", red))}
        print(f"  {fam} candles, {k}: all calls right {base_hit}", flush=True)
        for gn, gm in G.items():
            on = call & fin & gm & np.isfinite(rec); off = call & fin & ~gm & np.isfinite(rec); s = R[f"r_{k}"].values * dc
            cell = {}
            for p, pm in (("2016-19", fit), ("2020-23", red)):
                cell[p] = dict(on_n=int((on & pm).sum()), on_hit=round(float(np.nanmean(hit[on & pm])), 4), on_bp=round(float(np.nanmean(s[on & pm])), 2),
                               off_hit=round(float(np.nanmean(hit[off & pm])), 4), off_bp=round(float(np.nanmean(s[off & pm])), 2))
            ci_on, ci_d = boot(on & red, off & red, hit)
            by = {y: round(float(np.nanmean(hit[on & (yrs == y)]) - np.nanmean(hit[off & (yrs == y)])), 4) for y in ("2020", "2021", "2022", "2023")}
            a, b = cell["2016-19"], cell["2020-23"]
            lead = bool(b["on_n"] >= 300 and b["on_hit"] >= 0.58 and ci_on[0] > 0.5 and ci_d[0] > 0 and a["on_hit"] > a["off_hit"] and all(v > 0 for v in by.values()))
            cell.update(ci_on=ci_on, ci_diff=ci_d, by_year=by, lead=lead); OUT["cells"][f"{fam}|{k}|{gn}"] = cell
            print(f"    {gn:20s} 2016-19 ON {a['on_hit']:.3f} ({a['on_n']:,}, {a['on_bp']:+.2f} bp) OFF {a['off_hit']:.3f} | 2020-23 ON {b['on_hit']:.3f} {ci_on} ({b['on_n']:,}, {b['on_bp']:+.2f} bp) "
                  f"OFF {b['off_hit']:.3f} diff {ci_d} by year {by}" + ("  <== LEAD" if lead else ""), flush=True)
            if lead:
                LEADS.append(f"{fam}|{k}|{gn}")
OUT["leads"] = LEADS; print("LEADS:", LEADS if LEADS else "none"); json.dump(OUT, open(OUTJ, "w"), indent=1)
