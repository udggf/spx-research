"""Volume pattern explorer (PREREG_2026-11-26_volume-pattern-explorer_v1.md). Descriptive map, three periods, placebo for steadiness.
train2: nice -n 10 ~/mm/venv/bin/python -I volume_pattern_explorer_v1.py ~/mm/in/lockbox_build <out json>"""
import json, os, sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score

BD, OUTJ = sys.argv[1:3]
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
CODES = {"SV": 1, "TV": -1, "ST": 1, "STx": -1, "DT": -1, "DTx": 1, "WVm": -1, "WVp": 1, "SOTmh": -1, "SOTml": -1, "SOTph": 1, "SOTpl": 1}
TFS = ["1m", "15m", "1h", "4h"]
want = [f"L3c_{c}_{t}_{f}" for c in CODES for t in TFS for f in ("age", "c_age", "x_age", "pend")]
base = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_volume", "B_ffill", "B_vwap_hlc3"]) for y in YEARS], ignore_index=True)
L3 = pd.concat([pd.read_parquet(os.path.join(BD, "L3c", f"{y}.parquet"), columns=want) for y in YEARS], ignore_index=True)
assert len(L3) == len(base)
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
full = [d for d in days if d not in EARLY]
# day x minute matrices, minutes 570..959
ND, NM = len(days), 390
C = np.full((ND, NM), np.nan); V = np.zeros((ND, NM))
mm = base.minute.values; inn = (mm >= 570) & (mm <= 959); di = base.date.map(dord).values
C[di[inn], mm[inn] - 570] = base.B_close.values[inn]; V[di[inn], mm[inn] - 570] = np.nan_to_num(base.B_volume.values[inn])
C = pd.DataFrame(C.T).ffill().values.T
VW = np.full((ND, NM), np.nan); VW[di[inn], mm[inn] - 570] = base.B_vwap_hlc3.values[inn]
ok = (~base.date.isin(EARLY)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok][["date", "minute"]].copy(); idx = np.where(ok.values)[0]
for c in want:
    R[c] = L3[c].values[idx]
R = R.reset_index(drop=True); d_i = R.date.map(dord).values; m_i = R.minute.values - 570
cl = C[d_i, m_i]
for k, h in (("15m", 15), ("60m", 60)):
    e = np.minimum(m_i + h, 955 - 570); R["y_" + k] = np.where(m_i + h <= 955 - 570, C[d_i, e] / cl - 1, np.nan)
R["y_close"] = C[d_i, 955 - 570] / cl - 1
so = cl / C[d_i, 1] - 1
dif = np.abs(np.diff(C, axis=1)); cabs = np.concatenate([np.zeros((ND, 1)), np.cumsum(dif, 1)], 1)
tot = cabs[d_i, m_i] - cabs[d_i, 1]; er = np.where(tot > 0, np.abs(cl - C[d_i, 1]) / tot, np.nan)
yr = R.date.str[:4].values
PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}
cut = np.nanquantile(er[PER["2016-19"]], 2 / 3)
CTX = {"all": np.ones(len(R), bool), "day up": so > 0, "day down": so < 0, "trending day": er >= cut}
HZ = ["15m", "60m", "close"]
Y = {k: R["y_" + k].values for k in HZ}
L1s = pd.concat([pd.read_parquet(os.path.join(BD, "L1", f"{y}.parquet"), columns=["L1_state_15m"]) for y in YEARS], ignore_index=True).L1_state_15m.values[idx]
STRAT = (np.sign(so) * 10 + np.sign(np.nan_to_num(L1s))).astype(int)   # direction of the day so far x 15m trend state sign (Amendment 1)
P("rows", len(R), "days", R.date.nunique())


def states(c, t, src):
    lim = 3 if t == "1m" else 1
    g = lambda f: src[f"L3c_{c}_{t}_{f}"]  # noqa: E731
    return {"fresh": g("age") <= lim, "just confirmed": g("c_age") <= lim, "waiting": g("pend") == 1, "climax failed": g("x_age") <= lim}


BASE_UP, BASE_M = {}, {}
for p in PER:
    for cx in CTX:
        for k in HZ:
            v = PER[p] & CTX[cx] & np.isfinite(Y[k]) & (Y[k] != 0)
            BASE_UP[(p, cx, k)] = float(np.mean(Y[k][v] > 0))
            s = pd.Series((Y[k][v] > 0).astype(float)).groupby(STRAT[v]).mean()
            bm = np.full(len(R), np.nan); bm[v] = s.reindex(STRAT[v]).values; BASE_M[(p, cx, k)] = bm


def edges(src, dates):
    """returns (raw, matched): key -> {period: (edge pts, moments, days, day-vote edge)}"""
    out, outm = {}, {}
    for c, sg in CODES.items():
        for t in TFS:
            for sn, st in states(c, t, src).items():
                st = np.asarray(st, bool)
                for cx, cm in CTX.items():
                    for k in HZ:
                        y = Y[k]; v = np.isfinite(y) & (y != 0)
                        row, rowm = {}, {}
                        for p, pm in PER.items():
                            m = st & cm & pm & v
                            n = int(m.sum())
                            if n == 0:
                                row[p] = rowm[p] = (np.nan, 0, 0, np.nan); continue
                            hit = (y[m] > 0).astype(float) if sg > 0 else (y[m] < 0).astype(float)
                            b = BASE_UP[(p, cx, k)] if sg > 0 else 1 - BASE_UP[(p, cx, k)]
                            bm = BASE_M[(p, cx, k)][m]; bm = bm if sg > 0 else 1 - bm
                            dc = dates[m]; cnt = np.bincount(dc); nz = cnt > 0
                            dm = np.bincount(dc, hit)[nz] / cnt[nz]; dmm = np.bincount(dc, hit - bm)[nz] / cnt[nz]
                            row[p] = (100 * (hit.mean() - b), n, len(dm), 100 * (dm.mean() - b))
                            rowm[p] = (100 * np.mean(hit - bm), n, len(dm), 100 * dmm.mean())
                        out[(c, t, sn, cx, k)] = row; outm[(c, t, sn, cx, k)] = rowm
    return out, outm


def steady(E):
    s = []
    for key, row in E.items():
        vals = [row[p] for p in PER]
        if all(v[2] >= 30 for v in vals):
            e = [v[0] for v in vals]
            if all(x >= 2 for x in e) or all(x <= -2 for x in e):
                s.append(key)
    return s


dates = d_i  # integer day codes (bincount day votes)
E, EM = edges(R, dates); S = steady(E); SM = steady(EM)
P("cells", len(E), "readable", sum(all(v[2] >= 30 for v in r.values()) for r in E.values()), "steady raw", len(S), "steady matched", len(SM))
# placebo (Amendment 1): each pattern state moved by decision slot to a random other day of the same period
slot = R.groupby("date").cumcount().values
key = pd.Series(np.arange(len(R)), index=pd.MultiIndex.from_arrays([d_i, slot]))
rng = np.random.default_rng(11); PL, PLM = [], []
for it in range(50):
    src = {}
    tgt = np.full(len(R), -1)
    for p, pm in PER.items():
        dd = np.unique(d_i[pm]); n = len(dd); j = int(rng.integers(1, n)); pos = {d: i for i, d in enumerate(dd)}
        sd = np.array([dd[(pos[d] + j) % n] for d in d_i[pm]])
        look = key.reindex(pd.MultiIndex.from_arrays([sd, slot[pm]])).values
        tgt[np.where(pm)[0]] = np.where(np.isnan(look), -1, look).astype(int)
    for c in want:
        x = R[c].values; src[c] = np.where(tgt >= 0, x[np.clip(tgt, 0, None)], np.nan)
    a, b = edges(src, dates); PL.append(len(steady(a))); PLM.append(len(steady(b))); P("placebo", it, PL[-1], PLM[-1])
# Part B plain volume measures
prev20 = lambda A: pd.DataFrame(A).rolling(20, min_periods=15).mean().shift(1).values  # noqa: E731  # by day, same column
cs = np.cumsum(V, 1)
w15 = cs - np.concatenate([np.zeros((ND, 15)), cs[:, :-15]], 1)
avg15 = prev20(w15); sess = prev20(cs)
up = np.concatenate([np.zeros((ND, 1)), (np.diff(C, axis=1) > 0).astype(float)], 1); uv = np.cumsum(up * V, 1)
def win(A, h):
    return A - np.concatenate([np.zeros((ND, h)), A[:, :-h]], 1)
med = pd.DataFrame(V).rolling(20, min_periods=15).median().shift(1).values
spike = V >= 4 * med
sp_age = np.full((ND, NM), np.nan); sp_dir = np.zeros((ND, NM)); ret1 = np.concatenate([np.zeros((ND, 1)), np.sign(np.diff(C, axis=1))], 1)
for d in range(ND):
    last = -1
    for m in range(NM):
        if spike[d, m]:
            last = m
        if last >= 0:
            sp_age[d, m] = m - last; sp_dir[d, m] = ret1[d, last]
B = {
    "Relative volume, last 15 min": w15[d_i, m_i] / avg15[d_i, m_i],
    "Relative volume, session so far": cs[d_i, m_i] / sess[d_i, m_i],
    "Up-volume share, last 15 min": win(uv, 15)[d_i, m_i] / np.maximum(win(cs, 15)[d_i, m_i], 1),
    "Up-volume share, last 60 min": win(uv, 60)[d_i, m_i] / np.maximum(win(cs, 60)[d_i, m_i], 1),
    "Signed volume pressure, 15 min": (win(uv, 15)[d_i, m_i] / np.maximum(win(cs, 15)[d_i, m_i], 1) - 0.5) * w15[d_i, m_i] / avg15[d_i, m_i],
    "Volume trend with the 60-min move": np.where(m_i >= 60, np.log(np.maximum(win(cs, 30)[d_i, m_i], 1) / np.maximum(win(cs, 60)[d_i, m_i] - win(cs, 30)[d_i, m_i], 1)) * np.sign(cl / C[d_i, np.maximum(m_i - 60, 0)] - 1), np.nan),  # from 10:30 only (look-back fix)
    "Distance from session VWAP (bp)": (cl / VW[d_i, m_i] - 1) * 1e4,
    "Last volume spike today, signed": np.where(np.isfinite(sp_age[d_i, m_i]), sp_dir[d_i, m_i] / (1 + sp_age[d_i, m_i] / 15), 0.0),
}
PB = []
for nm, x in B.items():
    row = dict(name=nm)
    for k in HZ:
        y = Y[k]
        for p, pm in PER.items():
            m = pm & np.isfinite(x) & np.isfinite(y) & (y != 0)
            row[f"{k}|{p}"] = round(float(roc_auc_score(y[m] > 0, x[m])), 4)
            q = np.nanquantile(x[m], [0.2, 0.8])
            row[f"{k}|{p}|top"] = round(float(100 * (y[m & (x >= q[1])] > 0).mean()), 1); row[f"{k}|{p}|bot"] = round(float(100 * (y[m & (x <= q[0])] > 0).mean()), 1)
    PB.append(row); P(nm, " | ".join(f"{k}: " + "/".join(f"{row[f'{k}|{p}']:.3f}" for p in PER) for k in HZ))
f = lambda x: None if not np.isfinite(x) else round(float(x), 1)  # noqa: E731
J = dict(periods=list(PER), contexts=list(CTX), horizons=HZ, steady_real=len(S), steady_placebo=PL, steady_matched_real=len(SM), steady_matched_placebo=PLM,
         cells=[dict(code=k[0], tf=k[1], state=k[2], ctx=k[3], hz=k[4], **{p: [f(v[0]), v[1], v[2], f(v[3])] for p, v in r.items()},
                     **{"m|" + p: [f(v[0]), f(v[3])] for p, v in EM[k].items()}) for k, r in E.items()],
         steady=[list(k) for k in S], steady_matched=[list(k) for k in SM], plain=PB)
json.dump(J, open(OUTJ, "w"))
P("steady raw", len(S), "placebo mean", np.mean(PL), "95th", np.percentile(PL, 95), "max", max(PL))
P("steady matched", len(SM), "placebo mean", np.mean(PLM), "95th", np.percentile(PLM, 95), "max", max(PLM)); P("done")
