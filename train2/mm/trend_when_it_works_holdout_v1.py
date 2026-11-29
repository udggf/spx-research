"""HOLDOUT read of the trend gates on 2024-25 (PREREG_2026-11-26_trend-when-it-works_v1.md, amendment of 11:29).
train2:  nice -n 10 ~/mm/venv/bin/python -I trend_when_it_works_v1.py ~/mm <out json>"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd

MM, OUTJ = sys.argv[1:3]; sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402

YEARS = [str(y) for y in range(2016, 2026)]; BD = os.path.expanduser("~/mm/in/lockbox_build")
base = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
base["st15"] = pd.concat([pd.read_parquet(os.path.join(BD, "L1", f"{y}.parquet"), columns=["L1_state_15m"]) for y in YEARS], ignore_index=True).L1_state_15m.values
base["vixr"] = pd.concat([pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_pct252_prev"]) for y in YEARS], ignore_index=True).L4_vix_pct252_prev.values
early = set(NYSE_EARLY_CLOSES) | {"2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}; days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
R["d"] = np.sign(R.st15.values)
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values
    ER.append(abs(seg[-1] - seg[0]) / np.sum(np.abs(np.diff(seg))) if len(seg) > 2 and np.sum(np.abs(np.diff(seg))) > 0 else np.nan)
R["er"] = ER
for h in (15, 60):
    R[f"r{h}"] = [float(CL[d_].get(m_ + h, np.nan) / CL[d_].get(m_, np.nan) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
    R[f"s{h}"] = R.d * R[f"r{h}"]; R[f"hit{h}"] = np.where(R.d != 0, (R[f"s{h}"] > 0).astype(float), np.nan)
    # G1: hit rate of the last 20 calls whose outcome was known at the decision minute
    rec = np.full(len(R), np.nan); past = deque(maxlen=20); pend = deque()
    for i, (d_, m_, hit) in enumerate(zip(R.date.values, R.minute.values, R[f"hit{h}"].values)):
        while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and pend[0][1] + h <= m_)):
            past.append(pend.popleft()[2])
        if len(past) == 20:
            rec[i] = np.mean(past)
        if np.isfinite(hit):
            pend.append((d_, m_, hit))
    R[f"rec{h}"] = rec
yrs = R.date.str[:4].values; fit = yrs <= "2019"; red = yrs >= "2024"
rng = np.random.default_rng(26); OUT = dict(rows=int(len(R)), cells={}); LEADS = []


def stats(m, h):
    x = R.loc[m, f"hit{h}"].dropna(); s = R.loc[m, f"s{h}"].dropna()
    return dict(n=int(len(x)), hit=round(float(x.mean()), 4) if len(x) else None, signed_bp=round(float(s.mean()), 3) if len(s) else None)


def boot(m_on, m_off, h):
    on = R[m_on & R[f"hit{h}"].notna()]; off = R[m_off & R[f"hit{h}"].notna()]
    ga, gb = on.groupby("date")[f"hit{h}"].agg(["sum", "size"]), off.groupby("date")[f"hit{h}"].agg(["sum", "size"])
    ud = np.array(sorted(set(ga.index) | set(gb.index))); A = ga.reindex(ud).fillna(0).values; B = gb.reindex(ud).fillna(0).values
    idx = rng.integers(0, len(ud), (2000, len(ud))); ha = A[idx, 0].sum(1) / A[idx, 1].sum(1); hb = B[idx, 0].sum(1) / B[idx, 1].sum(1)
    return [round(float(v), 4) for v in np.percentile(ha, [2.5, 97.5])], [round(float(v), 4) for v in np.percentile(ha - hb, [2.5, 97.5])]


for h in (15, 60):
    c1 = np.nanquantile(R.loc[fit, f"rec{h}"], 2 / 3); c2 = np.nanquantile(R.loc[fit, "er"], 2 / 3); c3 = np.nanquantile(R.loc[fit, "vixr"], 2 / 3)
    G = {"G1 recent record": R[f"rec{h}"].values >= c1, "G2 trending day": R.er.values >= c2, "G3 high volatility": R.vixr.values >= c3}
    G["G4 record and trending day"] = G["G1 recent record"] & G["G2 trending day"]
    has = np.isfinite(R[f"rec{h}"].values) & np.isfinite(R.er.values)
    for gn, on in G.items():
        on = on & has; off = (~on) & has
        cell = dict(cut=dict(rec=round(float(c1), 3), er=round(float(c2), 3), vixr=round(float(c3), 3)))
        for pn, pm in (("2016-19", fit), ("2024-25", red)):
            cell[pn] = dict(on=stats(on & pm, h), off=stats(off & pm, h))
        ci_on, ci_d = boot(on & red, off & red, h); cell["ci_on_2024_25"] = ci_on; cell["ci_diff_2024_25"] = ci_d
        cell["by_year_on_minus_off"] = {y: round(stats(on & (yrs == y), h)["hit"] - stats(off & (yrs == y), h)["hit"], 4) for y in ("2024", "2025")}
        a, b = cell["2016-19"], cell["2024-25"]
        lead = bool(b["on"]["hit"] >= 0.58 and ci_on[0] > 0.5 and a["on"]["hit"] > a["off"]["hit"] and ci_d[0] > 0 and all(v > 0 for v in cell["by_year_on_minus_off"].values()))
        cell["lead"] = lead; OUT["cells"][f"{gn}|{h}m"] = cell
        print(f"{gn:28s} {h:2d}m | 2016-19 ON {a['on']['hit']:.3f} ({a['on']['n']:,}, {a['on']['signed_bp']:+.2f} bp) OFF {a['off']['hit']:.3f} ({a['off']['signed_bp']:+.2f} bp) | "
              f"2020-23 ON {b['on']['hit']:.3f} {ci_on} ({b['on']['n']:,}, {b['on']['signed_bp']:+.2f} bp) OFF {b['off']['hit']:.3f} ({b['off']['signed_bp']:+.2f} bp) "
              f"diff {ci_d} by year {cell['by_year_on_minus_off']}" + ("  <== LEAD" if lead else ""), flush=True)
        if lead:
            LEADS.append(f"{gn}|{h}m")
    allm = has & (R.d != 0)
    print(f"  all moments {h}m: 2016-19 hit {stats(allm & fit, h)['hit']:.3f}, 2020-23 {stats(allm & red, h)['hit']:.3f}", flush=True)
OUT["leads"] = LEADS; print("LEADS:", LEADS if LEADS else "none")
json.dump(OUT, open(OUTJ, "w"), indent=1); print("done")
