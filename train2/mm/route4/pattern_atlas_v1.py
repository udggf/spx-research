"""Pattern atlas (~900 pattern states; PREREG_2026-11-26_pattern-atlas-900_v1.md). Select on 2016-19, check 2020-23 and 2024-25, placebo.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore pattern_atlas_v1.py ~/mm/in/lockbox_build <out json>"""
import json, os, sys
import numpy as np, pandas as pd
import pyarrow.parquet as pq

BD, OUTJ = sys.argv[1:3]
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
base = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}; ND = len(days)
ok = ((~base.date.isin(EARLY)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)).values
idx = np.where(ok)[0]
C = np.full((ND, 390), np.nan); mm = base.minute.values; inn = (mm >= 570) & (mm <= 959); di = base.date.map(dord).values
C[di[inn], mm[inn] - 570] = base.B_close.values[inn]; C = pd.DataFrame(C.T).ffill().values.T
R = base.iloc[idx][["date", "minute"]].reset_index(drop=True); d_i = R.date.map(dord).values; m_i = R.minute.values - 570; N = len(R)
cl = C[d_i, m_i]
Y = {"15m": np.where(m_i + 15 <= 385, C[d_i, np.minimum(m_i + 15, 385)] / cl - 1, np.nan),
     "60m": np.where(m_i + 60 <= 385, C[d_i, np.minimum(m_i + 60, 385)] / cl - 1, np.nan), "close": C[d_i, 385] / cl - 1}
so = cl / C[d_i, 1] - 1
dif = np.abs(np.diff(C, axis=1)); cabs = np.concatenate([np.zeros((ND, 1)), np.cumsum(dif, 1)], 1)
tot = cabs[d_i, m_i] - cabs[d_i, 1]; er = np.where(tot > 0, np.abs(cl - C[d_i, 1]) / tot, np.nan)
yr = R.date.str[:4].values; per = np.where(yr <= "2019", 0, np.where(yr <= "2023", 1, 2)); PN = ["2016-19", "2020-23", "2024-25"]
cut = np.nanquantile(er[per == 0], 2 / 3)
CTX = {"all": np.ones(N, bool), "day up": so > 0, "day down": so < 0, "trending day": er >= cut}
L1s = pd.concat([pd.read_parquet(os.path.join(BD, "L1", f"{y}.parquet"), columns=["L1_state_15m"]) for y in YEARS], ignore_index=True).L1_state_15m.values[idx]
STRAT = (np.sign(so) * 10 + np.sign(np.nan_to_num(L1s))).astype(int) * 3 + per
dayper = np.zeros(ND, int); dayper[d_i] = per
# outcome + matched baseline per (context, horizon)
OUTC = {}
for cx, cm in CTX.items():
    for k, y in Y.items():
        v = cm & np.isfinite(y) & (y != 0); hit = (y > 0).astype(float)
        s = pd.Series(hit[v]).groupby(STRAT[v]).mean(); bm = np.full(N, np.nan); bm[v] = s.reindex(STRAT[v]).values
        OUTC[(cx, k)] = (v, hit - np.nan_to_num(bm))
# pattern states
cols3b = [c for c in pq.ParquetFile(os.path.join(BD, "L3b", "2020.parquet")).schema_arrow.names if c.endswith("_age")]
cols3c = [c for c in pq.ParquetFile(os.path.join(BD, "L3c", "2020.parquet")).schema_arrow.names if c.startswith("L3c_")]
X = {}
for blk, cols in (("L3b", cols3b), ("L3c", cols3c)):
    d = pd.concat([pd.read_parquet(os.path.join(BD, blk, f"{y}.parquet"), columns=cols) for y in YEARS], ignore_index=True)
    for c in cols:
        X[c] = d[c].values[idx].astype(float)
    del d
ST = {}
def tfof(c):
    return c.split("_")[-2] if c.endswith("_age") else None
for c in cols3b:
    tf = tfof(c); a = X[c]; nm = c[4:-4]
    lo, hi = (3, 15) if tf == "1m" else (1, 5)
    ST[("candle", nm, "fresh")] = a <= lo; ST[("candle", nm, "recent")] = (a > lo) & (a <= hi)
VOL = ["SV", "TV", "ST", "STx", "DT", "DTx", "WVm", "WVp", "SOTmh", "SOTml", "SOTph", "SOTpl"]
for code in VOL:
    for tf in ("1m", "15m", "1h", "4h", "daily"):
        g = lambda f: X[f"L3c_{code}_{tf}_{f}"]  # noqa: E731
        lim = 3 if tf == "1m" else 1; nm = f"{code}_{tf}"
        ST[("volume", nm, "fresh")] = g("age") <= lim; ST[("volume", nm, "just confirmed")] = g("c_age") <= lim
        ST[("volume", nm, "waiting")] = g("pend") == 1; ST[("volume", nm, "climax failed")] = g("x_age") <= lim
for code in ("NR4", "NR7", "ID", "IDNR4", "2NR", "3NR", "4NR", "8NR", "WS4", "WS7"):
    for tf in ("15m", "1h", "4h", "daily"):
        a = X[f"L3c_{code}_{tf}_age"]; nm = f"{code}_{tf}"
        ST[("crabel", nm, "fresh")] = a <= 1; ST[("crabel", nm, "recent")] = (a > 1) & (a <= 5)
for c, nm in (("L3c_EE1_dir", "EE1"), ("L3c_EE2_dir", "EE2")):
    ST[("crabel", nm + " up", "on")] = X[c] > 0; ST[("crabel", nm + " down", "on")] = X[c] < 0
ST[("crabel", "early-entry failure", "on")] = X["L3c_EEF"] == 1
ST[("crabel", "trend day up", "on")] = X["L3c_TDu"] == 1; ST[("crabel", "trend day down", "on")] = X["L3c_TDd"] == 1
ST = {k: np.asarray(v, bool) for k, v in ST.items() if np.asarray(v, bool).sum() > 0}
del X
P("decisions", N, "days", R.date.nunique(), "pattern states", len(ST), "cells", len(ST) * 12)


def run(states):
    cells = {}
    for key, st in states.items():
        for (cx, k), (v, dh) in OUTC.items():
            m = st & v
            if m.sum() == 0:
                continue
            pm = per[m]; n = np.bincount(pm, minlength=3); s = np.bincount(pm, dh[m], minlength=3)
            ud = np.unique(d_i[m]); nd = np.bincount(dayper[ud], minlength=3)
            e = np.where(n > 0, 100 * s / np.maximum(n, 1), np.nan)
            cells[key + (cx, k)] = (e, nd)
    sel = [c for c, (e, nd) in cells.items() if nd[0] >= 30 and abs(e[0]) >= 3]
    hold = [c for c in sel if (cells[c][1][1:] >= 30).all() and all(np.sign(cells[c][0][j]) == np.sign(cells[c][0][0]) and abs(cells[c][0][j]) >= 2 for j in (1, 2))]
    chk = [c for c in sel if (cells[c][1][1:] >= 30).all()]
    return cells, sel, chk, hold


cells, sel, chk, hold = run(ST)
P(f"real: selected {len(sel)}, checkable {len(chk)}, hold {len(hold)} ({100 * len(hold) / max(len(chk), 1):.1f}%)")
slot = R.groupby("date").cumcount().values
key = pd.Series(np.arange(N), index=pd.MultiIndex.from_arrays([d_i, slot]))
rng = np.random.default_rng(23); PL = []
for it in range(50):
    tgt = np.full(N, -1)
    for p in range(3):
        pm = per == p; dd = np.unique(d_i[pm]); n = len(dd); j = int(rng.integers(1, n)); pos = {d: i for i, d in enumerate(dd)}
        sd = np.array([dd[(pos[d] + j) % n] for d in d_i[pm]])
        look = key.reindex(pd.MultiIndex.from_arrays([sd, slot[pm]])).values
        tgt[np.where(pm)[0]] = np.where(np.isnan(look), -1, look).astype(int)
    sh = {k: np.where(tgt >= 0, v[np.clip(tgt, 0, None)], False) for k, v in ST.items()}
    _, s2, c2, h2 = run(sh); PL.append((len(s2), len(c2), len(h2), 100 * len(h2) / max(len(c2), 1)) + tuple(100 * sum(c[0] == f for c in h2) / max(sum(c[0] == f for c in c2), 1) for f in ("candle", "volume", "crabel"))); P("placebo", it, PL[-1])
share = [x[3] for x in PL]
fam = {}
for f in ("candle", "volume", "crabel"):
    cf = [c for c in chk if c[0] == f]; hf = [c for c in hold if c[0] == f]; fam[f] = (len(cf), len(hf))
FPL = {f: [x[4 + i] for x in PL] for i, f in enumerate(("candle", "volume", "crabel"))}
P("family placebo share mean / 95th:", {f: (round(float(np.mean(v)), 1), round(float(np.percentile(v, 95)), 1)) for f, v in FPL.items()})
J = dict(family_placebo=FPL, selected=len(sel), checkable=len(chk), hold=len(hold), hold_share=100 * len(hold) / max(len(chk), 1), placebo=PL,
         placebo_share_mean=float(np.mean(share)), placebo_share_95=float(np.percentile(share, 95)), by_family=fam,
         holds=[dict(fam=c[0], pattern=c[1], state=c[2], ctx=c[3], hz=c[4], edge=[round(float(x), 1) for x in cells[c][0]], days=cells[c][1].tolist()) for c in hold],
         checked=[dict(fam=c[0], pattern=c[1], state=c[2], ctx=c[3], hz=c[4], edge=[round(float(x), 1) for x in cells[c][0]], days=cells[c][1].tolist()) for c in chk])
json.dump(J, open(OUTJ, "w"))
P(f"hold share real {J['hold_share']:.1f}% vs placebo mean {J['placebo_share_mean']:.1f}%, 95th {J['placebo_share_95']:.1f}%; by family (checkable, hold): {fam}"); P("done")
