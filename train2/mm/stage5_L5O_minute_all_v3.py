"""Stage 5 L5-O v3: every minute with ALL layer inputs (PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md; otherwise v2).
Generated from stage5_L5O_minute_v2.py by make_l5o_v3.py. v2 header follows:
Stage 5 L5-O v2: the model ASSESSES EVERY MINUTE (PREREG_STAGE5_L5O_v2_every-minute.md; otherwise v1,
PREREG_STAGE5_L5O_options-model-chooses_v1.md). Generated from stage5_L5O_options_v1.py by make_l5o_v2.py.
208 trade types (13 instruments x 4 holds x 4 exits) scored at every 30-minute decision point; entries / exits at real bid / ask
(Databento OPRA cbbo-1m), 1 minute of latency, $0.70 a contract a side. Model, weights, scaling and validation are L5-M v2's (P2).
python -I stage5_L5O_minute_all_v3.py <mm dir> <flow extract (NY dates <= 2023-12-31)> <option quote dir> <out dir>
L5O_MODE=check : build quotes / paths / labels / inputs from the files on disk and print coverage only (no outcome statistics).
L5O_MODE=smoke : synthetic random paths and inputs, 6 trade types: exercises the whole code path without touching a real outcome.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json
import math
from multiprocessing import Pool
import sys
import time

import numpy as np
import pandas as pd

MM, FLOWX, OPTD, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
MODE = os.environ.get("L5O_MODE", "full")
assert MODE in ("full", "check", "smoke")
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from antigravity_replay.a100_run_wave1 import build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

np.seterr(all="ignore")
import warnings  # noqa: E402
warnings.filterwarnings("ignore")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2024)]
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
assert len(FIXED) == 41
REGIME = ["R_volratio", "R_er_30", "R_er_60", "R_range_pos"]
OPT = ["O_std_bp", "O_std_sqrt", "O_std_vs_rv", "O_std_chg30", "O_skew1", "O_wings2", "O_spread", "O_parity", "O_c_chg15", "O_p_chg15",
       "O_c_szimb", "O_p_szimb"]
BASE_IN = FIXED + FLOW_COLS + REGIME
assert len(BASE_IN) == 57
INPUTS = BASE_IN + OPT
NB = len(BASE_IN)

COMM = 0.007          # $ a share per leg per side ($0.70 a contract)
LAT = 1               # minutes between the decision and the fill
WIDTH = 2.0           # strike distance of the verticals / wings
MINPX = 0.05
KMAX = 120
NS = 392              # quote stamps 09:30 .. 16:01 (index = minute of day - 570)
C_, P_ = 0, 1
INST = {  # legs: (call / put, strike offset from ATM, +1 long / -1 short); credit flag
    "C0": ([(C_, 0, 1)], False), "C1": ([(C_, 1, 1)], False), "C2": ([(C_, 2, 1)], False),
    "P0": ([(P_, 0, 1)], False), "P1": ([(P_, -1, 1)], False), "P2": ([(P_, -2, 1)], False),
    "STD": ([(C_, 0, 1), (P_, 0, 1)], False), "STG": ([(C_, 1, 1), (P_, -1, 1)], False),
    "CV": ([(C_, 0, 1), (C_, 2, -1)], False), "PV": ([(P_, 0, 1), (P_, -2, -1)], False),
    "CCV": ([(C_, 0, -1), (C_, 2, 1)], True), "PCV": ([(P_, 0, -1), (P_, -2, 1)], True),
    "IFLY": ([(C_, 0, -1), (P_, 0, -1), (C_, 2, 1), (P_, -2, 1)], True),
}
INAMES = list(INST)
HOLDS = (15, 30, 60, 120); EXITS = ("T", "TP", "SL", "TPSL")
HEADS = [(i, h, e) for i in INAMES for h in HOLDS for e in EXITS]
assert len(HEADS) == 208
HN = lambda i, h, e: f"{i}_H{h}_{e}"  # noqa: E731
LEVEL = 1 - 0.05 / 208
NBOOT = 2000
if MODE == "smoke":
    HEADS = [("C0", 30, "T"), ("C0", 30, "TPSL"), ("STD", 60, "T"), ("IFLY", 120, "SL"), ("P0", 15, "T"), ("CCV", 60, "TP")]
    NBOOT = 200
NAMES = [HN(*h) for h in HEADS]
HIDX = {nm: j for j, nm in enumerate(NAMES)}


def load(block, cols):
    parts = [pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols) for y in YEARS]
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar"])
F = base[["date", "minute", "t", "B_minutes_to_close", "B_gap_bp", "B_ffill"]].copy()
for blk in ("L1", "L2", "L3a", "L4"):
    cols = [c for c in FIXED if c.startswith(blk + "_")]
    d = load(blk, cols)
    assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all()
    F = pd.concat([F, d[cols]], axis=1)
for c in ("B_close", "B_hi_sofar", "B_lo_sofar"):
    F[c] = base[c].values
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, _ = build_k8_paths()
early = set(NYSE_EARLY_CLOSES)
FS = FlowState(FLOWX)
PLAN = json.load(open(os.path.join(OPTD, "plan_pad2.json")))
PLAN_DATES = {p["date"] for p in PLAN}
assert max(PLAN_DATES) <= "2023-12-31", "SEAL"
if MODE == "smoke":
    HAVE = set(sorted(PLAN_DATES)[::6])               # smoke: every 6th day keeps it quick
else:
    HAVE = {d for d in PLAN_DATES if os.path.exists(os.path.join(OPTD, f"{d}.parquet"))}
P(f"data loaded; option days planned {len(PLAN_DATES)}, on disk {len(HAVE)} (mode {MODE}) ({time.time() - T0:.0f}s)")

# ---------------- decision rows (L5-M's, kept on days with option quotes) and the intraday regime inputs
F["key"] = list(zip(F.date.values, F.minute.values.astype(int)))
pos_of = dict(zip(F["key"], range(len(F))))
ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
STEP = 1                                              # v2: a decision every minute, 10:00 .. 15:00
ROWS_FULL, ROWS_EARLY = list(range(599, 900, STEP)), list(range(599, 720, STEP))
recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0 or W.panel_idx[t] < 0 or not np.isfinite(W.atr14_adj[t - 1]) or d not in HAVE:
        continue
    for m in (ROWS_EARLY if d in early else ROWS_FULL):
        if (d, m) in pos_of and (d, m) not in ff and (d, m + 1) not in ff:
            recs.append((t, d, m))
R = pd.DataFrame(recs, columns=["day_idx", "date", "minute"])
ix = np.array([pos_of[(d, m)] for d, m in zip(R.date, R.minute)])
G = F.iloc[ix].reset_index(drop=True)
pv = F[F.minute.isin(ROWS_FULL)].pivot_table(index="date", columns="minute", values="L1_rv60_bp")
med = pv.copy() * np.nan
for col in pv.columns:
    s = pv[col].dropna(); med.loc[s.index, col] = s.shift(1).rolling(20, min_periods=20).median().values
R["R_volratio"] = G.L1_rv60_bp.values / np.array([med.at[d, m] if (d in med.index and m in med.columns) else np.nan for d, m in zip(R.date, R.minute)])


def eff(t, m, w):
    c = np.asarray(W.m_close[int(W.panel_idx[t])], float); k = m - 570; k0 = max(k - w, 0)
    seg = c[k0:k + 1]; den = np.nansum(np.abs(np.diff(seg)))
    return abs(seg[-1] - seg[0]) / den if den > 0 else 0.0


R["R_er_30"] = [eff(t, m, 30) for t, m in zip(R.day_idx, R.minute)]
R["R_er_60"] = [eff(t, m, 60) for t, m in zip(R.day_idx, R.minute)]
rng_ = (G.B_hi_sofar - G.B_lo_sofar).values
R["R_range_pos"] = np.where(rng_ > 0, (G.B_close.values - G.B_lo_sofar.values) / np.where(rng_ > 0, rng_, 1.0), 0.5)
FL = FS.feats(R.date.values, R.minute.values - 570)
n = len(R)
dates = R.date.values; day_idx = R.day_idx.values.astype(int); yrs = np.array([d[:4] for d in dates]); mins = R.minute.values.astype(int)
SPOT = np.array([float(np.asarray(W.m_close[int(W.panel_idx[t])], float)[m - 570]) for t, m in zip(day_idx, mins)])
K0 = np.floor(SPOT + 0.5).astype(int)
S0 = mins + 1 - 570                                   # quote index stamped at the decision time T
ROWS_BY_DATE = {}
for i_, d_ in enumerate(dates):
    ROWS_BY_DATE.setdefault(d_, []).append(i_)
P(f"{n:,} decision rows on {len(ROWS_BY_DATE)} days ({time.time() - T0:.0f}s)")


# ---------------- option quotes: per day, bid / ask / sizes by call-put x strike x minute stamp
def load_day(date):
    d = pd.read_parquet(os.path.join(OPTD, f"{date}.parquet"), columns=["bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00", "symbol"])
    if len(d) == 0:
        return None
    ts = d.index.tz_convert("America/New_York")
    assert str(ts.max().date()) == date and str(ts.min().date()) == date, f"quote dates do not match {date}"
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    out = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00"), ("BS", "bid_sz_00"), ("AS", "ask_sz_00")):
        arr = np.full((2, len(K), NS), np.nan, np.float32)
        arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(np.float32)
        out[nm] = arr
    return out


def valid(b, a):
    return np.isfinite(b) & np.isfinite(a) & (a > 0) & (a >= b) & (b >= 0)


def build_paths(store, lat):
    """PATH[inst][row, k-1] = return r if the trade entered at stamp T + lat is closed k minutes later; RISK = $ a share at risk."""
    PATH = {i: np.full((n, KMAX), np.nan, np.float32) for i in INAMES}
    RISK = {i: np.full(n, np.nan, np.float32) for i in INAMES}
    for date, idxs in ROWS_BY_DATE.items():
        st = store.get(date)
        if st is None:
            continue
        K, B, A = st["K"], st["B"], st["A"]
        for i in idxs:
            e = int(S0[i]) + lat
            if e >= NS:
                continue
            for name, (legs, credit) in INST.items():
                entry = 0.0; exitv = np.zeros(KMAX); good = True
                for ty, off, sg in legs:
                    j = int(np.searchsorted(K, K0[i] + off))
                    if j >= len(K) or K[j] != K0[i] + off:
                        good = False; break
                    b, a = B[ty, j], A[ty, j]
                    if not valid(b[e], a[e]):
                        good = False; break
                    entry += float(a[e]) if sg > 0 else -float(b[e])
                    sb, sa = b[e + 1:e + 1 + KMAX], a[e + 1:e + 1 + KMAX]
                    v = np.where(valid(sb, sa), sb if sg > 0 else -sa, np.nan)
                    exitv[:len(v)] += v; exitv[len(v):] = np.nan
                if not good:
                    continue
                if credit:
                    risk = WIDTH + entry                      # entry is negative: the credit received
                    if -entry < MINPX or risk < MINPX:
                        continue
                else:
                    risk = entry
                    if entry < MINPX:
                        continue
                PATH[name][i] = (exitv - entry - 2 * len(legs) * COMM) / risk
                RISK[name][i] = risk
    return PATH, RISK


def head_label(PATH, inst, h, ex):
    """Return r and the exit index (minutes after entry - 1) of one trade type; NaN unless the time exit could be filled."""
    pth = PATH[inst][:, :h]; rT = pth[:, h - 1]
    kx = np.full(n, h - 1)
    if ex != "T":
        z = np.nan_to_num(pth, nan=0.0); hit = np.zeros(pth.shape, bool)
        if "TP" in ex:
            hit |= z >= 0.5
        if "SL" in ex:
            hit |= z <= -0.5
        kx = np.where(hit.any(1), hit.argmax(1), h - 1)
    r = pth[np.arange(n), kx].astype(float)
    return np.where(np.isfinite(rT), r, np.nan), kx.astype(np.int16)


def opt_inputs(store):
    X = np.full((n, len(OPT)), np.nan)
    rv60 = G.L1_rv60_bp.values.astype(float); mleft = np.maximum(G.B_minutes_to_close.values.astype(float), 1.0)
    for date, idxs in ROWS_BY_DATE.items():
        st = store.get(date)
        if st is None:
            continue
        K, B, A, BS, AS = st["K"], st["B"], st["A"], st["BS"], st["AS"]

        def q(ty, strike, s):
            j = int(np.searchsorted(K, strike))
            if j >= len(K) or K[j] != strike or s < 0 or s >= NS or not valid(B[ty, j, s], A[ty, j, s]):
                return np.nan, np.nan, np.nan, np.nan
            return float(B[ty, j, s]), float(A[ty, j, s]), float(BS[ty, j, s]), float(AS[ty, j, s])
        mid = lambda ty, strike, s: (lambda b, a, *_: (a + b) / 2)(*q(ty, strike, s))  # noqa: E731
        for i in idxs:
            s, k, S = int(S0[i]), int(K0[i]), SPOT[i]
            cb, ca, cbs, cas = q(C_, k, s); pb, pa, pbs, pas = q(P_, k, s)
            c0, p0 = (ca + cb) / 2, (pa + pb) / 2; std = c0 + p0
            if not (np.isfinite(std) and std > 0):
                continue
            bp = std / S * 1e4
            X[i, 0] = bp
            X[i, 1] = bp / math.sqrt(mleft[i] / 390.0)
            X[i, 2] = bp / (rv60[i] * math.sqrt(mleft[i] / 60.0)) if (np.isfinite(rv60[i]) and rv60[i] > 0) else np.nan
            std30 = mid(C_, k, s - 30) + mid(P_, k, s - 30)
            X[i, 3] = math.log(std / std30) if (np.isfinite(std30) and std30 > 0) else np.nan
            X[i, 4] = (mid(P_, k - 1, s) - mid(C_, k + 1, s)) / std
            X[i, 5] = (mid(C_, k + 2, s) + mid(P_, k - 2, s)) / std
            X[i, 6] = ((ca - cb) + (pa - pb)) / std
            X[i, 7] = (c0 - p0) - (S - k)
            c15, p15 = mid(C_, k, s - 15), mid(P_, k, s - 15)
            X[i, 8] = math.log(c0 / c15) if (np.isfinite(c15) and c15 > 0 and c0 > 0) else np.nan
            X[i, 9] = math.log(p0 / p15) if (np.isfinite(p15) and p15 > 0 and p0 > 0) else np.nan
            X[i, 10] = (cbs - cas) / (cbs + cas) if (np.isfinite(cbs + cas) and cbs + cas > 0) else np.nan
            X[i, 11] = (pbs - pas) / (pbs + pas) if (np.isfinite(pbs + pas) and pbs + pas > 0) else np.nan
    return X


if MODE == "smoke":                                    # synthetic: random-walk return paths and random inputs, no real outcome
    rs = np.random.default_rng(123)
    PATH = {i: np.cumsum(rs.normal(0, 0.06, (n, KMAX)), axis=1).astype(np.float32) - 0.03 for i in INAMES}
    RISK = {i: np.full(n, 1.5, np.float32) for i in INAMES}
    for i in INAMES:
        PATH[i][rs.random(n) < 0.05] = np.nan
    PATH0 = {i: PATH[i] + 0.01 for i in INAMES}
    XO = rs.normal(size=(n, len(OPT)))
else:
    STORE = {}
    for d_ in sorted(ROWS_BY_DATE):
        STORE[d_] = load_day(d_)
    P(f"option quotes loaded: {sum(v is not None for v in STORE.values())} days with data, {sum(v is None for v in STORE.values())} empty ({time.time() - T0:.0f}s)")
    PATH, RISK = build_paths(STORE, LAT)
    PATH0, _ = build_paths(STORE, 0)
    XO = opt_inputs(STORE)
    del STORE
def load_full_matrix(rows_ix):
    """All usable columns of the full minute matrix (the Stage 2 learner set: 1,000 audited features minus the 74 date proxies)."""
    excl = set(pd.read_csv(f"{MM}/LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv")["column"].astype(str).str.strip())
    bad = ("target_", "o30", "o60", "fwd_", "future_", "next_", "outcome")
    srcs = [os.path.join(MM, "out", "full", b) for b in ("base", "L1", "L2", "L3a", "L4", "L3b", "L3c", "L4s")]
    srcs += [os.path.join(MM, "antigravity_replay", "wave1b_v1"), os.path.join(MM, "antigravity_replay", "wave1b_extra_v1")]
    cols, mats, seen = [], [], set()
    for src_ in srcs:
        d = pd.concat([pd.read_parquet(os.path.join(src_, f"{y}.parquet")) for y in YEARS], ignore_index=True)
        assert len(d) == len(F) and (d["minute"].values.astype(int) == F["minute"].values.astype(int)).all() \
            and (d["date"].astype(str).str[:10].values == F["date"].values).all(), f"row order differs in {src_}"
        keep = [c for c in d.columns if c not in ("date", "minute", "t", "asof") and c not in seen and c not in excl
                and not any(tok in c.lower() for tok in bad) and np.issubdtype(d[c].dtype, np.number)]
        seen.update(d.columns)
        mats.append(d[keep].values[rows_ix].astype(np.float32)); cols += keep
        del d
    return cols, np.column_stack(mats)


ALLCOLS, XM = load_full_matrix(ix)
EXTRA = [c for c in FIXED if c not in ALLCOLS]
INPUTS = ALLCOLS + EXTRA + FLOW_COLS + REGIME + OPT
XA = np.column_stack([XM] + [G[c].values.astype(np.float32) for c in EXTRA] + [FL.astype(np.float32)] + [R[c].values.astype(np.float32) for c in REGIME]
                     + [np.asarray(XO, np.float32)])
del XM
IDX69 = np.array([INPUTS.index(c) for c in FIXED + FLOW_COLS + REGIME + OPT])
assert XA.shape[1] == len(INPUTS) and len(IDX69) == 69 and len(set(INPUTS)) == len(INPUTS)
P(f"full matrix loaded: {len(ALLCOLS)} usable matrix columns + {len(EXTRA)} + {len(FLOW_COLS)} flow + {len(REGIME)} regime + {len(OPT)} option = {XA.shape[1]} inputs ({time.time() - T0:.0f}s)")


def bollinger_inputs():
    """Price against the 20-bar band of each timeframe (completed bars only): z, band width (bp), width / its 100-bar median."""
    days = [t for t in range(W.n) if W.panel_idx[t] >= 0]
    close = {t: np.asarray(W.m_close[int(W.panel_idx[t])], float) for t in days}
    ends_of = {"1m": np.arange(390), "5m": np.arange(4, 390, 5), "15m": np.arange(14, 390, 15), "1h": np.r_[np.arange(59, 360, 60), 389]}
    names, cols = [], []
    for tf in ("1m", "5m", "15m", "1h", "daily"):
        start, ends, series = {}, {}, []
        for t in days:
            c = close[t]
            if tf == "daily":
                fin = np.where(np.isfinite(c))[0]; e = fin[-1:] if len(fin) else np.zeros(0, int)
            else:
                e = ends_of[tf]; e = e[(e < len(c))]; e = e[np.isfinite(c[e])]
            start[t] = len(series); ends[t] = e; series.extend(c[e].tolist())
        s_ = pd.Series(series, dtype=float)
        ma = s_.rolling(20, min_periods=20).mean().values; sd = s_.rolling(20, min_periods=20).std().values
        bw = np.where(ma > 0, 4.0 * sd / ma * 1e4, np.nan); bwmed = pd.Series(bw).rolling(100, min_periods=30).median().values
        z = np.full(n, np.nan); w_ = np.full(n, np.nan); wr = np.full(n, np.nan)
        for i in range(n):
            t = int(day_idx[i]); k = int(mins[i]) - 570
            cnt = 0 if tf == "daily" else int(np.searchsorted(ends[t], k, side="right"))      # bars completed today by the decision
            j = start[t] + cnt - 1                                                           # daily: yesterday's close is the last completed bar
            if j < 0 or not np.isfinite(ma[j]) or not (sd[j] > 0):
                continue
            px_ = close[t][k]
            z[i] = (px_ - ma[j]) / sd[j]; w_[i] = bw[j]; wr[i] = bw[j] / bwmed[j] if (np.isfinite(bwmed[j]) and bwmed[j] > 0) else np.nan
        names += [f"BB_z_{tf}", f"BB_bw_{tf}", f"BB_bwrel_{tf}"]; cols += [z, w_, wr]
    return names, np.column_stack(cols).astype(np.float32)


BBN, XB = bollinger_inputs()                           # Amendment 1 (owner: "we never included Bollinger band?"), before any result
INPUTS = INPUTS + BBN
XA = np.column_stack([XA, XB]); del XB
assert XA.shape[1] == len(INPUTS)
P(f"Bollinger inputs added: {len(BBN)} (1m / 5m / 15m / 1h / daily); inputs now {XA.shape[1]} ({time.time() - T0:.0f}s)")
LAB, KX = {}, {}
for inst, h, ex in HEADS:
    LAB[HN(inst, h, ex)], KX[HN(inst, h, ex)] = head_label(PATH, inst, h, ex)
cov = {i: round(float(np.isfinite(RISK[i]).mean()), 3) for i in INAMES}
P(f"paths and labels built: {len(HEADS)} trade types; inputs {XA.shape[1]} (option-quote inputs missing share {np.round(np.isnan(XO).mean(0), 3).tolist()})")
P(f"share of decision rows where each instrument can be entered: {cov}")
P(f"share of rows with a label, by hold (time exit, mean over instruments): "
  f"{ {h: round(float(np.mean([np.isfinite(head_label(PATH, i, h, 'T')[0]).mean() for i in INAMES])), 3) for h in HOLDS} } ({time.time() - T0:.0f}s)")
if MODE == "check":
    P("check mode: coverage only, no outcome statistics; stopping here"); sys.exit(0)


def robust(Xtr, Xte):
    med_ = np.nanmedian(Xtr, axis=0); q75, q25 = np.nanpercentile(Xtr, 75, axis=0), np.nanpercentile(Xtr, 25, axis=0)
    iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0); med_ = np.where(np.isfinite(med_), med_, 0.0)
    z = lambda M_: np.nan_to_num(np.clip((M_ - med_) / iqr, -4, 4), nan=0.0)  # noqa: E731
    return z(Xtr), z(Xte)


def fit_models(Ztr, ytr, wtr, seed):
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, random_state=seed, verbose=-1, n_jobs=1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    return lr, gb


def predict(lr, gb, Z):
    return 0.5 * (lr.predict_proba(Z)[:, 1] + gb.predict_proba(Z)[:, 1])


def train_weights(r, y, mm_):
    a = np.abs(r); pos = a[np.isfinite(a) & (a > 0)]
    med_ = float(np.median(pos)) if len(pos) else 1.0
    w = np.minimum(a / med_, 3.0)
    w = np.where(np.isfinite(w) & (w > 0), w, 1.0)
    nn = len(w); um, mi = np.unique(mm_, return_inverse=True)
    for _ in range(20):
        w = w * ((nn / len(um)) / np.bincount(mi, weights=w, minlength=len(um)))[mi]
        w = w * ((nn / 2.0) / np.bincount(y, weights=w, minlength=2))[y]
    return w * nn / w.sum()


ud, inv = np.unique(dates, return_inverse=True)
order = np.argsort(inv, kind="stable"); st_ = np.searchsorted(inv[order], np.arange(len(ud))); en_ = np.r_[st_[1:], len(inv)]
BOOT_DAYS = np.random.default_rng(7).integers(0, len(ud), (NBOOT, len(ud)))


def safe_auc(y, p):
    return float(roc_auc_score(y, p)) if (len(y) > 1 and len(np.unique(y)) == 2) else float("nan")


MULT = np.zeros((NBOOT, len(ud)), np.float32)
for b_ in range(NBOOT):
    MULT[b_] = np.bincount(BOOT_DAYS[b_], minlength=len(ud))
NBIN = 1000


def boot_auc(y, p, msk):
    """AUC of every day-resample, from 1,000-bin score histograms per day (ties inside a bin count half)."""
    pp, yy, dd = p[msk], y[msk], inv[msk]
    edges = np.unique(np.quantile(pp, np.linspace(0, 1, NBIN + 1)[1:-1]))
    bi = np.searchsorted(edges, pp, side="right"); nb = len(edges) + 1
    H1 = np.zeros((len(ud), nb), np.float32); H0 = np.zeros((len(ud), nb), np.float32)
    np.add.at(H1, (dd[yy == 1], bi[yy == 1]), 1.0); np.add.at(H0, (dd[yy == 0], bi[yy == 0]), 1.0)
    P1 = MULT @ H1; P0 = MULT @ H0
    num = (P1 * (np.cumsum(P0, axis=1) - 0.5 * P0)).sum(1); den = P1.sum(1) * P0.sum(1)
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


def judge(y, p, msk, level=LEVEL):
    bs = boot_auc(y, p, msk); bs = bs[np.isfinite(bs)]
    q = [100 * (1 - level) / 2, 100 * (1 + level) / 2]
    per = {k: round(safe_auc(y[msk & (yrs == k)], p[msk & (yrs == k)]), 4) for k in YEARS}
    return dict(auc_oos=round(safe_auc(y[msk], p[msk]), 4), ci=[round(float(v), 4) for v in np.percentile(bs, q)] if len(bs) else [float("nan")] * 2,
                ci_level=round(level, 5), years_above_half=int(sum(v > 0.5 for v in per.values() if np.isfinite(v))), auc_by_year=per, n=int(msk.sum()))


def run_head(job):
    """One trade type, one input set ('ALL' = 57 + option inputs, 'NOOPT' = the 57). Returns scores, calibrated EV and the judgment."""
    name, variant = job
    r = LAB[name]; ok = np.isfinite(r); y = (r > 0).astype(int)
    cols_ = None if variant == "ALL" else IDX69
    T1 = day_idx.copy()
    preds = np.full((n, len(SPLITS)), np.nan); evs = np.full((n, len(SPLITS)), np.nan)
    res = dict(variant=variant, n=int(ok.sum()), base_rate=round(float(y[ok].mean()), 4) if ok.any() else None, scored=False)
    if ok.sum() < 1500 or min(y[ok].sum(), (1 - y[ok]).sum()) < 150:
        res["note"] = "too few labelled rows or one class too rare: not scored"
        return name, variant, None, None, res
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, T1, sp, year_bounds)
        tr &= ok & TRAIN_GRID; te &= ok
        tri, tei = np.where(tr)[0], np.where(te)[0]
        if len(tei) == 0 or min(y[tri].sum(), (1 - y[tri]).sum()) < 50:
            continue
        Ztr, Zte = scaled(tri, s_i, cols_), scaled(tei, s_i, cols_)
        lr, gb = fit_models(Ztr, y[tri], train_weights(r[tri], y[tri], mins[tri]), 42 + s_i)
        p = np.clip(predict(lr, gb, Zte), 1e-6, 1 - 1e-6)
        pi = float(y[tri].mean()); gain = float(r[tri][y[tri] == 1].mean()); loss = float(-r[tri][y[tri] == 0].mean())
        pc = 1.0 / (1.0 + (1 - p) / p * (1 - pi) / pi)                # prior-corrected probability (L5-M Amendment 2)
        preds[tei, s_i] = p; evs[tei, s_i] = pc * gain - (1 - pc) * loss
    got = np.isfinite(preds).sum(1)
    if not (got[ok] == 7).all():
        res["note"] = f"{int((got[ok] != 7).sum())} labelled rows without 7 out-of-sample scores: not scored"
        return name, variant, None, None, res
    pr, ev = np.nanmean(preds, axis=1), np.nanmean(evs, axis=1)
    ins = np.where(ok & TRAIN_GRID)[0]; Zall = scaled(ins, len(SPLITS), cols_)
    lr, gb = fit_models(Zall, y[ins], train_weights(r[ins], y[ins], mins[ins]), 42)
    res.update(judge(y, pr, ok))
    res["auc_in_sample"] = round(safe_auc(y[ins], predict(lr, gb, Zall)), 4); res["is_oos_gap"] = round(res["auc_in_sample"] - res["auc_oos"], 4)
    res.update(scored=True, mean_r=round(float(np.nanmean(r)), 4), median_r=round(float(np.nanmedian(r)), 4))
    res["PASS"] = bool(res["auc_oos"] >= 0.60 and res["ci"][0] > 0.5 and res["years_above_half"] >= 7 and res["is_oos_gap"] <= 0.05)
    print(f"{name} [{variant}]: OOS {res['auc_oos']} {res['ci']} | {res['years_above_half']}/8 | in-sample {res['auc_in_sample']} (gap {res['is_oos_gap']}) | "
          f"n {res['n']} | base {res['base_rate']} | mean r {res['mean_r']} | PASS {res['PASS']} ({time.time() - T0:.0f}s)", flush=True)
    return name, variant, pr, ev, res


FAM = {}
for c in INPUTS:
    p_ = c.split("_")[0]
    FAM[c] = ("option quotes" if p_ == "O" else "order flow" if c in FLOW_COLS else "regime" if p_ == "R" else
              {"L1": "L1 regime", "L2": "L2 levels", "L3a": "L3 volume", "L3b": "L3 candles", "L3c": "L3 sequences-momentum", "L4": "L4 daily context",
               "L4s": "L4 setups", "B": "base", "BB": "Bollinger"}.get(p_, "base" if c == "t" else "antigravity"))
FAMS = sorted(set(FAM.values()))


def explain_head(job):
    """Refits one trade type per split (same seeds) and returns, for the given rows, the mean log-odds contribution of every input."""
    name, rows = job
    r = LAB[name]; ok = np.isfinite(r); y = (r > 0).astype(int); want = np.zeros(n, bool); want[rows] = True
    rows = np.asarray(rows, int); pos_ = {int(r_): k for k, r_ in enumerate(rows)}
    acc = np.zeros((len(rows), XA.shape[1]), np.float32); cnt = np.zeros(len(rows))
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx.copy(), sp, year_bounds)
        tr &= ok & TRAIN_GRID; te &= ok & want
        tri, tei = np.where(tr)[0], np.where(te)[0]
        if len(tei) == 0 or min(y[tri].sum(), (1 - y[tri]).sum()) < 50:
            continue
        Ztr, Zte = scaled(tri, s_i), scaled(tei, s_i)
        lr, gb = fit_models(Ztr, y[tri], train_weights(r[tri], y[tri], mins[tri]), 42 + s_i)
        c_lr = Zte * lr.coef_[0]
        c_gb = gb.booster_.predict(Zte, pred_contrib=True)[:, :-1]
        kk = np.array([pos_[int(t_)] for t_ in tei], int)
        acc[kk] += 0.5 * (c_lr + c_gb); cnt[kk] += 1
    good = cnt > 0
    return name, rows[good], acc[good] / cnt[good][:, None]


# ---------------- v3: training on a rotating 5-minute grid; scaling statistics per split from the training rows
TRAIN_GRID = ((mins - 599 - (day_idx % 5)) % 5) == 0
SC_MED = np.zeros((len(SPLITS) + 1, XA.shape[1]), np.float32); SC_IQR = np.ones((len(SPLITS) + 1, XA.shape[1]), np.float32)
for s_i in range(len(SPLITS) + 1):
    if s_i < len(SPLITS):
        tr_, _, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx.copy(), SPLITS[s_i], year_bounds)
        rows_ = np.where(tr_ & TRAIN_GRID)[0]
    else:
        rows_ = np.where(TRAIN_GRID)[0]                    # the in-sample fit
    Xs_ = XA[rows_]
    m_ = np.nanmedian(Xs_, axis=0); q75_, q25_ = np.nanpercentile(Xs_, 75, axis=0), np.nanpercentile(Xs_, 25, axis=0)
    SC_IQR[s_i] = np.where((q75_ - q25_) > 1e-12, q75_ - q25_, 1.0); SC_MED[s_i] = np.where(np.isfinite(m_), m_, 0.0)
    del Xs_
P(f"training grid: {int(TRAIN_GRID.sum()):,} of {n:,} rows; scaling statistics for {len(SPLITS)} splits ready ({time.time() - T0:.0f}s)")


def scaled(rows, s_i, cols_=None):
    X_ = XA[rows] if cols_ is None else XA[np.ix_(rows, cols_)]
    m_, q_ = (SC_MED[s_i], SC_IQR[s_i]) if cols_ is None else (SC_MED[s_i][cols_], SC_IQR[s_i][cols_])
    return np.nan_to_num(np.clip((X_ - m_) / q_, -4, 4), nan=0.0)


# ---------------- score every trade type
JOBS = [(nm, "ALL") for nm in NAMES] + [(HN(i_, h_, "T"), "B69") for i_ in ("C0", "C1", "C2", "P0", "P1", "P2") for h_ in HOLDS if HN(i_, h_, "T") in HIDX]
RES, RESB, PRED, EV, PREDB = {}, {}, {}, {}, {}
with Pool(7) as pool:
    for name, variant, pr, ev, res in pool.imap_unordered(run_head, JOBS):
        if variant == "ALL":
            RES[name] = res
            if pr is not None:
                PRED[name] = pr; EV[name] = ev
        else:
            RESB[name] = res
            if pr is not None:
                PREDB[name] = pr
scored = [nm for nm in NAMES if nm in EV]
passed = [nm for nm in scored if RES[nm].get("PASS")]
P(f"scored {len(scored)} of {len(NAMES)} trade types; PASS (AUC >= 0.60 and the three other conditions): {len(passed)} {passed[:20]} ({time.time() - T0:.0f}s)")

both = [nm for nm in PREDB if nm in PRED]
cmp_ = dict(heads=len(both))
if both:
    D_ = []
    for nm in both:
        okk = np.isfinite(LAB[nm]); yy = (LAB[nm] > 0).astype(int)
        D_.append(boot_auc(yy, PRED[nm], okk) - boot_auc(yy, PREDB[nm], okk))
    D_ = np.nanmean(np.array(D_), axis=0); D_ = D_[np.isfinite(D_)]
    dif_ = {nm: RES[nm]["auc_oos"] - RESB[nm]["auc_oos"] for nm in both}
    cmp_.update(mean_auc_all_inputs=round(float(np.mean([RES[nm]["auc_oos"] for nm in both])), 4), mean_auc_69_inputs=round(float(np.mean([RESB[nm]["auc_oos"] for nm in both])), 4),
                mean_diff=round(float(np.mean(list(dif_.values()))), 4), ci95=[round(float(v), 4) for v in np.percentile(D_, [2.5, 97.5])] if len(D_) else None,
                heads_better_with_all=int(sum(v > 0 for v in dif_.values())),
                mean_gap_all=round(float(np.mean([RES[nm]["is_oos_gap"] for nm in both])), 4), mean_gap_69=round(float(np.mean([RESB[nm]["is_oos_gap"] for nm in both])), 4))
P(f"MATCHED COMPARISON (all inputs vs the 69, same training rows; single-option time-exit trade types): {json.dumps(cmp_)}")
if MODE == "smoke":                                    # check the fast bootstrap against the exact one on one trade type
    nm0 = scored[0]; ok0 = np.isfinite(LAB[nm0]); y0 = (LAB[nm0] > 0).astype(int); keep0 = np.zeros(n, bool); keep0[np.where(ok0)[0]] = True
    fast = boot_auc(y0, PRED[nm0], ok0)[:40]; slow = []
    for rdraw in BOOT_DAYS[:40]:
        idx = np.concatenate([order[st_[k]:en_[k]] for k in rdraw]); idx = idx[keep0[idx]]
        slow.append(safe_auc(y0[idx], PRED[nm0][idx]))
    P(f"fast vs exact bootstrap AUC on {nm0}: max abs difference {float(np.nanmax(np.abs(fast - np.array(slow)))):.5f}")

# ---------------- the backtest on the every-minute assessment: S (signal), T1 (strict trader), T2 (patient trader)
LABM = np.column_stack([LAB[nm] for nm in NAMES]).astype(np.float32)
EVM = np.column_stack([EV[nm] if nm in EV else np.full(n, np.nan) for nm in NAMES]).astype(np.float32)
EVM = np.where(np.isfinite(LABM) & np.isfinite(EVM), EVM, -np.inf).astype(np.float32)
KXM = np.column_stack([KX[nm] for nm in NAMES])
RISKI = np.column_stack([RISK[i] for i in INAMES]).astype(np.float32)
INST_OF = np.array([INAMES.index(h[0]) for h in HEADS])
H_NAME = np.array(NAMES); H_INST = np.array([h[0] for h in HEADS]); H_HOLD = np.array([h[1] for h in HEADS]); H_EXIT = np.array([h[2] for h in HEADS])
best = EVM.argmax(1); best_ev = EVM[np.arange(n), best]; take = np.isfinite(best_ev) & (best_ev > 0)
AVAIL = np.isfinite(EVM)
EVI = np.full((n, len(INAMES)), -np.inf, np.float32)
for j in range(len(HEADS)):
    EVI[:, INST_OF[j]] = np.maximum(EVI[:, INST_OF[j]], EVM[:, j])
LIKES = EVI > 0
DATES_SORTED = sorted(ROWS_BY_DATE)
P(f"the model wants to trade at {take.mean():.3f} of {n:,} decision minutes ({time.time() - T0:.0f}s)")


def frame(i0, hh, r, kx, early):
    return pd.DataFrame(dict(date=dates[i0], minute=mins[i0], head=H_NAME[hh], inst=H_INST[hh], hold=H_HOLD[hh], exit=H_EXIT[hh], r=np.asarray(r, float),
                             risk=RISKI[i0, INST_OF[hh]].astype(float), minutes=np.asarray(kx, int) + 1, why=np.where(np.asarray(early) > 0, "sold early", "own exit")))


def table_S(choice, tk, labm=None, kxm=None):
    labm = LABM if labm is None else labm; kxm = KXM if kxm is None else kxm
    ii = np.where(tk)[0]; hh = choice[ii]
    T = frame(ii, hh, labm[ii, hh], kxm[ii, hh], np.zeros(len(ii)))
    return T[np.isfinite(T.r)].reset_index(drop=True)


def sim_trader(choice, tk, patient, likes):
    """One position at a time, assessed every minute; a sale is filled at the quotes stamped T + LAT."""
    out = []; S0l = S0.tolist(); ch = choice.tolist(); tkl = tk.tolist(); io = INST_OF.tolist()
    for date in DATES_SORTED:
        pos = None                                     # (row entered, trade type, own exit index, entry stamp index)
        for i in ROWS_BY_DATE[date]:
            now = S0l[i] + LAT
            if pos is not None and pos[3] + pos[2] + 1 <= now:
                out.append((pos[0], pos[1], pos[2], float(LABM[pos[0], pos[1]]), 0)); pos = None
            want = ch[i] if tkl[i] else -1
            if pos is not None:
                keep = bool(likes[i, io[pos[1]]]) if patient else (want >= 0 and io[want] == io[pos[1]])
                if keep:
                    continue
                k = now - pos[3]
                r = PATH[HEADS[pos[1]][0]][pos[0], k - 1] if 1 <= k <= KMAX else np.nan
                if not np.isfinite(r):
                    continue                           # no usable quote to sell at now: it runs on
                out.append((pos[0], pos[1], k - 1, float(r), 1)); pos = None
            if want >= 0:
                pos = (i, want, int(KXM[i, want]), S0l[i] + LAT)
        if pos is not None:
            out.append((pos[0], pos[1], pos[2], float(LABM[pos[0], pos[1]]), 0))
    if not out:
        return frame(np.zeros(0, int), np.zeros(0, int), [], [], [])
    a = np.array(out, float)
    return frame(a[:, 0].astype(int), a[:, 1].astype(int), a[:, 3], a[:, 2], a[:, 4])


def trade_stats(T):
    if len(T) == 0:
        return dict(trades=0)
    T = T.copy(); T["usd"] = T.r * T.risk * 100.0; yr = T.date.str[:4]
    by = {y_: round(float(T.usd[yr == y_].sum()), 0) for y_ in YEARS}
    return dict(trades=int(len(T)), win_rate=round(float((T.r > 0).mean()), 4), mean_r=round(float(T.r.mean()), 4), median_r=round(float(T.r.median()), 4),
                usd_per_trade=round(float(T.usd.mean()), 2), usd_total=round(float(T.usd.sum()), 0), usd_by_year=by, positive_years=int(sum(v > 0 for v in by.values())),
                trades_by_year={y_: int((yr == y_).sum()) for y_ in YEARS}, mean_minutes_held=round(float(T.minutes.mean()), 1),
                mean_risk_usd=round(float((T.risk * 100).mean()), 0), sold_early_share=round(float((T.why == "sold early").mean()), 3),
                instruments={k: round(float(v), 3) for k, v in T.inst.value_counts(normalize=True).items()},
                holds={str(k): round(float(v), 3) for k, v in T.hold.value_counts(normalize=True).items()},
                exits={k: round(float(v), 3) for k, v in T["exit"].value_counts(normalize=True).items()},
                top_trade_types={k: round(float(v), 3) for k, v in T["head"].value_counts(normalize=True).head(12).items()})


TS = table_S(best, take); TT1 = sim_trader(best, take, False, LIKES); TT2 = sim_trader(best, take, True, LIKES)
STATS = {"S": trade_stats(TS), "T1": trade_stats(TT1), "T2": trade_stats(TT2)}
P(f"policies simulated ({time.time() - T0:.0f}s)")
share, qlike = float(take.mean()), LIKES.mean(0)
ctrl = {"S": [], "T1": [], "T2": []}
for sd in range(100):
    rng = np.random.default_rng(1000 + sd)
    sc = rng.random((n, len(HEADS)), dtype=np.float32); sc[~AVAIL] = -1.0
    ch_r = sc.argmax(1); tk_r = (sc.max(1) >= 0) & (rng.random(n) < share); del sc
    lk_r = rng.random((n, len(INAMES)), dtype=np.float32) < qlike[None, :]
    for tag, T_ in (("S", table_S(ch_r, tk_r)), ("T1", sim_trader(ch_r, tk_r, False, lk_r)), ("T2", sim_trader(ch_r, tk_r, True, lk_r))):
        ctrl[tag].append((T_.r.mean() if len(T_) else 0.0, (T_.r * T_.risk * 100).sum() if len(T_) else 0.0))
for tag in ctrl:
    c_ = np.array(ctrl[tag]); S_ = STATS[tag]
    S_["random_control"] = dict(mean_r=round(float(c_[:, 0].mean()), 4), p95_mean_r=round(float(np.percentile(c_[:, 0], 95)), 4),
                                mean_usd_total=round(float(c_[:, 1].mean()), 0), p95_usd_total=round(float(np.percentile(c_[:, 1], 95)), 0))
    S_["beats_random_p95"] = bool(S_.get("trades", 0) > 0 and S_["mean_r"] > S_["random_control"]["p95_mean_r"])
P(f"random controls done ({time.time() - T0:.0f}s)")
# sensitivity: S's choices filled with no latency
LAB0 = np.column_stack([head_label(PATH0, i, h, e)[0] for i, h, e in HEADS]).astype(np.float32)
KX0 = np.column_stack([head_label(PATH0, i, h, e)[1] for i, h, e in HEADS])
T0S = table_S(best, take, LAB0, KX0)
sens = dict(trades=int(len(T0S)), mean_r=round(float(T0S.r.mean()), 4) if len(T0S) else None, win_rate=round(float((T0S.r > 0).mean()), 4) if len(T0S) else None)
del LAB0, KX0
every = {i: dict(n=int(np.isfinite(LAB[HN(i, 30, 'T')]).sum()) if HN(i, 30, 'T') in LAB else 0,
                 **{f"H{h}": round(float(np.nanmean(LAB[HN(i, h, 'T')])), 4) for h in HOLDS if HN(i, h, 'T') in LAB}) for i in INAMES}
chosen_pass = sorted(set(TS["head"]) & set(passed)) if len(TS) else []
verdict = {}
for tag, S_ in STATS.items():
    okm = bool(len(chosen_pass) > 0 and S_.get("beats_random_p95") and S_.get("positive_years", 0) >= 6)
    verdict[tag] = "money result" if okm else "no edge shown"
P(f"POLICY S (signal quality, overlapping): {json.dumps(STATS['S'])}")
P(f"POLICY T1 (strict trader): {json.dumps(STATS['T1'])}")
P(f"POLICY T2 (patient trader): {json.dumps(STATS['T2'])}")
P(f"SENSITIVITY (no latency, S choices): {json.dumps(sens)}")
P(f"TAKE-IT-EVERY-TIME mean r by instrument and hold (time exit): {json.dumps(every)}")
P(f"VERDICT by the pre-registered rule: {verdict} (trade types passing the 0.60 bar: {len(passed)}; of them chosen: {len(chosen_pass)})")

# ---------------- Amendment 1 (owner, 23 Nov 23:58 AEST, before any result): the same policies choosing ONLY among single long calls / puts
SINGLE = np.array([h[0] in ("C0", "C1", "C2", "P0", "P1", "P2") for h in HEADS])
EVS = np.where(SINGLE[None, :], EVM, -np.inf)
best_s = EVS.argmax(1); bev_s = EVS[np.arange(n), best_s]; take_s = np.isfinite(bev_s) & (bev_s > 0)
AVS = np.isfinite(EVS)
pass_s = [nm for nm in passed if SINGLE[HIDX[nm]]]
top_s = sorted(((RES[nm]["auc_oos"], nm) for nm in scored if SINGLE[HIDX[nm]]), reverse=True)[:12]
TSs = table_S(best_s, take_s); T1s = sim_trader(best_s, take_s, False, LIKES); T2s = sim_trader(best_s, take_s, True, LIKES)
STS = {"S": trade_stats(TSs), "T1": trade_stats(T1s), "T2": trade_stats(T2s)}
share_s = float(take_s.mean()); cs = {"S": [], "T1": [], "T2": []}
for sd in range(100):
    rng = np.random.default_rng(5000 + sd)
    sc = rng.random((n, len(HEADS)), dtype=np.float32); sc[~AVS] = -1.0
    ch_r = sc.argmax(1); tk_r = (sc.max(1) >= 0) & (rng.random(n) < share_s); del sc
    lk_r = rng.random((n, len(INAMES)), dtype=np.float32) < qlike[None, :]
    for tag, T_ in (("S", table_S(ch_r, tk_r)), ("T1", sim_trader(ch_r, tk_r, False, lk_r)), ("T2", sim_trader(ch_r, tk_r, True, lk_r))):
        cs[tag].append((T_.r.mean() if len(T_) else 0.0, (T_.r * T_.risk * 100).sum() if len(T_) else 0.0))
verdict_s = {}
for tag in cs:
    c_ = np.array(cs[tag]); S_ = STS[tag]
    S_["random_control"] = dict(mean_r=round(float(c_[:, 0].mean()), 4), p95_mean_r=round(float(np.percentile(c_[:, 0], 95)), 4),
                                mean_usd_total=round(float(c_[:, 1].mean()), 0), p95_usd_total=round(float(np.percentile(c_[:, 1], 95)), 0))
    S_["beats_random_p95"] = bool(S_.get("trades", 0) > 0 and S_["mean_r"] > S_["random_control"]["p95_mean_r"])
    cp = sorted(set(TSs["head"]) & set(pass_s)) if len(TSs) else []
    verdict_s[tag] = "money result" if (len(cp) > 0 and S_["beats_random_p95"] and S_.get("positive_years", 0) >= 6) else "no edge shown"
SINGLES = dict(trade_types=int(SINGLE.sum()), scored=int(sum(SINGLE[HIDX[nm]] for nm in scored)), passed=pass_s, top12_auc=top_s, want_to_trade_share=round(share_s, 4),
               policies=STS, verdict=verdict_s)
P(f"SINGLES ONLY (long call or long put): {int(SINGLE.sum())} trade types, {SINGLES['scored']} scored, passing the 0.60 bar: {len(pass_s)}; "
  f"the model wants a single at {share_s:.3f} of minutes; top by AUC: {top_s}")
P(f"SINGLES POLICY S (signal quality): {json.dumps(STS['S'])}")
P(f"SINGLES POLICY T1 (strict trader): {json.dumps(STS['T1'])}")
P(f"SINGLES POLICY T2 (patient trader): {json.dumps(STS['T2'])}")
P(f"SINGLES VERDICT by the pre-registered rule: {verdict_s} ({time.time() - T0:.0f}s)")
T1s.to_csv(os.path.join(OUT, "L5OA_trades_singles_T1_v3.csv"), index=False); T2s.to_csv(os.path.join(OUT, "L5OA_trades_singles_T2_v3.csv"), index=False)

# ---------------- explanation logging: S trades in trade types with >= 1% of them, a 1-in-20 sample per trade type
EXPL = pd.DataFrame()
if len(TS):
    vc = TS["head"].value_counts(); big = [h for h, c in vc.items() if c >= max(1, 0.01 * len(TS))]
    row_of = {(d, m): i for i, (d, m) in enumerate(zip(dates, mins))}
    jobs = []
    for h in big:
        sub = TS[TS["head"] == h].iloc[::20]
        jobs.append((h, np.array([row_of[(d, m)] for d, m in zip(sub.date, sub.minute)], int)))
    parts = []
    with Pool(7) as pool:
        for name, rows, C in pool.imap_unordered(explain_head, jobs):
            if len(rows) == 0:
                continue
            fam = {f"fam_{f}": C[:, [j for j, c in enumerate(INPUTS) if FAM[c] == f]].sum(1) for f in FAMS}
            top = np.argsort(-np.abs(C), axis=1)[:, :5]
            d = pd.DataFrame(dict(date=dates[rows], minute=mins[rows], head=name, **fam))
            for q_ in range(5):
                d[f"top{q_ + 1}"] = [INPUTS[j] for j in top[:, q_]]; d[f"top{q_ + 1}_v"] = C[np.arange(len(rows)), top[:, q_]]
            parts.append(d)
    if parts:
        EXPL = pd.concat(parts, ignore_index=True)
        EXPL.to_parquet(os.path.join(OUT, "L5OA_explain_v3.parquet"))
        famabs = {f: round(float(EXPL[f"fam_{f}"].abs().mean()), 4) for f in FAMS}
        P(f"EXPLANATION ({len(EXPL)} sampled S trades in {len(big)} trade types): mean |contribution| by input family {famabs}; most frequent top-1 inputs "
          f"{EXPL.top1.value_counts().head(8).to_dict()}")

TS.to_parquet(os.path.join(OUT, "L5OA_trades_S_v3.parquet")); TT1.to_csv(os.path.join(OUT, "L5OA_trades_T1_v3.csv"), index=False)
TT2.to_csv(os.path.join(OUT, "L5OA_trades_T2_v3.csv"), index=False)
top = sorted(((RES[nm]["auc_oos"], nm) for nm in scored), reverse=True)[:15]
json.dump(dict(prereg="PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md", inputs=int(XA.shape[1]), matched_all_vs_69=cmp_, mode=MODE, decision_rows=int(n), days=len(ROWS_BY_DATE), want_to_trade_share=round(float(take.mean()), 4),
               heads=RES, passed=passed, top15_auc=top, policies=STATS, sensitivity_no_latency=sens, take_every_time=every, instrument_entry_coverage=cov, verdict=verdict,
               singles_only=SINGLES, ledger="+239 (v1 428,991; v2 +215; final 429,445)", elapsed_s=round(time.time() - T0, 1)), open(os.path.join(OUT, "L5OA_summary_v3.json"), "w"), indent=1)
pd.DataFrame(dict(date=dates, minute=mins, best=H_NAME[best], best_ev=best_ev, take=take,
                  **{f"ev_{k}": EV[k].astype(np.float32) for k in scored})).to_parquet(os.path.join(OUT, "L5OA_ev_v3.parquet"))
P(f"TOP 15 trade types by out-of-sample AUC: {top}")
P(f"done in {time.time() - T0:.0f}s")
