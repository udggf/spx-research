"""EXPLORATION X2: robustness of the call held to 15:55 (exploratory, not pre-registered; owner 24 Nov: "more exploratory if it helps").
Loader, targets and fitting helpers are the OPT-1 script's; its header follows. Run in full mode only.
Stage 6 OPT-1: which indicator works at which timeframe (PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md).
Data loading, decision rows, option paths and the full matrix come from stage5_L5O_minute_all_v3.py (header kept below); the study itself is the last part.
Stage 5 L5-O v3: every minute with ALL layer inputs (PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md; otherwise v2).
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
        if (d, m) in pos_of and (d, m) not in ff and (d, m + 1) not in ff and ((m - 599 - (t % 5)) % 5 == 0):   # OPT-1: the rotating 5-minute grid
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


XCLOSE = 15 * 60 + 55 - 570          # Amendment 2: "end of the day" = the quote stamped 15:55


def single_returns(store, ty, exits):
    """At-the-money single option bought at the ask at stamp T + LAT. For each exit (minutes after entry, or "close" = stamp 15:55):
    net = sold at the bid, minus commission; gross = mid to mid, no costs. Both per $ at risk (the ask paid)."""
    net = {x: np.full(n, np.nan) for x in exits}; gro = {x: np.full(n, np.nan) for x in exits}
    for date, idxs in ROWS_BY_DATE.items():
        st = store.get(date)
        if st is None:
            continue
        K, B, A = st["K"], st["B"], st["A"]
        for i in idxs:
            e = int(S0[i]) + LAT
            j = int(np.searchsorted(K, K0[i]))
            if e >= NS or j >= len(K) or K[j] != K0[i]:
                continue
            b, a = B[ty, j], A[ty, j]
            if not valid(b[e], a[e]) or float(a[e]) < MINPX:
                continue
            ae = float(a[e]); me = (ae + float(b[e])) / 2
            for x in exits:
                sx = XCLOSE if x == "close" else e + x
                if sx <= e or sx >= NS or not valid(b[sx], a[sx]):
                    continue
                net[x][i] = (float(b[sx]) - ae - 2 * COMM) / ae
                gro[x][i] = ((float(a[sx]) + float(b[sx])) / 2 - me) / ae
    return net, gro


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
    SRET = {ty_: single_returns(STORE, ty_, tuple(HOLDS) + ("close",)) for ty_ in (C_, P_)}      # Amendment 2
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
# =====================================================================================================================
# Stage 6 OPT-1 (PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md): which indicator works at which timeframe
# =====================================================================================================================
import re  # noqa: E402

LEVEL95 = 0.95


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


BBN, XB = bollinger_inputs()
INPUTS = INPUTS + BBN
XA = np.column_stack([XA, XB]); del XB
P(f"Bollinger inputs built: {len(BBN)} (missing share {np.round(np.isnan(XA[:, -len(BBN):]).mean(0), 3).tolist()}); inputs now {XA.shape[1]} ({time.time() - T0:.0f}s)")

TFS = ("1m", "5m", "15m", "30m", "1h", "4h", "daily")


def group_of(c):
    toks = c.split("_"); p = toks[0]; tf = next((t_ for t_ in toks if t_ in TFS), "")
    at = f" @{tf}" if tf else ""
    if p == "BB":
        return "Bollinger" + at
    if p == "O":
        return "Option quotes"
    if c in FLOW_COLS:
        return "Order flow"
    if p == "R":
        return "Intraday regime"
    if "dalton" in c:
        return "Market profile (Dalton)"
    if p == "L1":
        return ("Swing structure" + at) if tf else "Volatility reading"
    if p == "L2":
        m_ = re.search(r"_sw(15m|1h|4h|daily)_", c)
        if m_:
            return f"Swing levels @{m_.group(1)}"
        if any(x in c for x in ("_PDH_", "_PDL_", "_PDC_")):
            return "Prior-day levels"
        if any(x in c for x in ("_ORH_", "_ORL_")):
            return "Opening range"
        if any(x in c for x in ("_PWH_", "_PWL_", "_PMH_", "_PML_")):
            return "Weekly / monthly levels"
        if any(x in c for x in ("POC_", "VAH_", "VAL_")):
            return "Volume profile levels"
        return "Other levels"
    if p == "L3a":
        return "Volume vs normal" + at
    if p == "L3b":
        return "Candles" + at
    if p == "L3c":
        code = toks[1] if len(toks) > 1 else ""
        return ("Contraction" if (code.startswith(("NR", "ID", "WS")) or re.match(r"^\d+NR", code)) else "Volume sequences") + at
    if p == "L3d":
        return "Momentum (RSI / MACD / VWAP)" + at
    if p == "L3e":
        return "Volume flow (OBV / CMF / Weis)" + at
    if p == "AFML":
        return "Microstructure" + at
    if p == "L4":
        return "Playbook B inputs" if c.startswith("L4_B_") else "Playbook E inputs" if c.startswith("L4_E_") else "Daily context"
    if p == "L4s":
        return "Setups" + at
    if p == "B" or c == "t":
        return "Clock / base"
    return "Other"


GROUPS = {}
for j_, c_ in enumerate(INPUTS):
    GROUPS.setdefault(group_of(c_), []).append(j_)
GNAMES = sorted(GROUPS)
P(f"{len(GNAMES)} indicator-by-timeframe groups: { {g: len(GROUPS[g]) for g in GNAMES} }")

# ---------------- targets: 8 option trades (ATM call / put, time exit, real bid / ask) + 4 SPY up-or-down
TR = {}
for inst_ in ("C0", "P0"):
    for h_ in HOLDS:
        TR[f"{'CALL' if inst_ == 'C0' else 'PUT'}_{h_}m"] = head_label(PATH, inst_, h_, "T")[0]
for h_ in HOLDS:
    v = np.full(n, np.nan)
    for i in range(n):
        c = np.asarray(W.m_close[int(W.panel_idx[int(day_idx[i])])], float); k = int(mins[i]) - 570 + 1
        if k + h_ < len(c) and np.isfinite(c[k]) and np.isfinite(c[k + h_]) and c[k] > 0:
            v[i] = c[k + h_] / c[k] - 1.0
    TR[f"SPYUP_{h_}m"] = v
OPT_T = [t_ for t_ in TR if not t_.startswith("SPYUP")]      # the 8 registered option targets: the "good improvement" rule uses these only
SPY_T = [t_ for t_ in TR if t_.startswith("SPYUP")]
# Amendment 2 (24 Nov, before OPT-1 ran): three targets to the quote stamped 15:55, and the before-costs return of every option target
TG = {}
if MODE == "smoke":
    TR["CALL_close"] = np.zeros(n); TR["PUT_close"] = np.zeros(n); TR["SPYUP_close"] = np.zeros(n)
else:
    for ty_, nm_ in ((C_, "CALL"), (P_, "PUT")):
        net_, gro_ = SRET[ty_]
        for h_ in HOLDS:
            a_, b_ = TR[f"{nm_}_{h_}m"], net_[h_]
            assert np.array_equal(np.isfinite(a_), np.isfinite(b_)) and np.allclose(a_[np.isfinite(a_)], b_[np.isfinite(b_)], rtol=1e-4, atol=1e-4), f"net return check failed: {nm_} {h_}"
            TG[f"{nm_}_{h_}m"] = gro_[h_]
        TR[f"{nm_}_close"] = net_["close"]; TG[f"{nm_}_close"] = gro_["close"]
    v = np.full(n, np.nan)
    for i in range(n):
        c = np.asarray(W.m_close[int(W.panel_idx[int(day_idx[i])])], float); k = int(mins[i]) - 570 + 1
        if k < XCLOSE - 1 < len(c) and np.isfinite(c[k]) and np.isfinite(c[XCLOSE - 1]) and c[k] > 0:
            v[i] = c[XCLOSE - 1] / c[k] - 1.0
    TR["SPYUP_close"] = v
TNAMES = list(TR)
OPT_X = OPT_T + ["CALL_close", "PUT_close"]
if MODE == "smoke":
    rs_ = np.random.default_rng(5)
    TR = {k_: np.where(np.isfinite(v_), rs_.normal(-0.01, 0.3, n), np.nan) for k_, v_ in TR.items()}      # synthetic outcomes
    TG = {k_: v_ + 0.06 for k_, v_ in TR.items() if not k_.startswith("SPYUP")}
    TNAMES = ["CALL_30m", "PUT_60m", "SPYUP_30m", "CALL_close"]; OPT_T = ["CALL_30m", "PUT_60m"]; SPY_T = ["SPYUP_30m"]; OPT_X = OPT_T + ["CALL_close"]
    GNAMES = [g for g in GNAMES if g.startswith(("Candles", "Bollinger"))][:7] + ["Order flow", "Option quotes"]
P(f"targets: { {t_: int(np.isfinite(TR[t_]).sum()) for t_ in TNAMES} } ({time.time() - T0:.0f}s)")
if MODE == "check":
    P("check mode: targets built and the net-return check passed; stopping before any fit"); sys.exit(0)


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


def safe_auc(y, p):
    return float(roc_auc_score(y, p)) if (len(y) > 1 and len(np.unique(y)) == 2) else float("nan")


ud, inv = np.unique(dates, return_inverse=True)
BOOT_DAYS = np.random.default_rng(7).integers(0, len(ud), (NBOOT, len(ud)))
MULT = np.zeros((NBOOT, len(ud)), np.float32)
for b_ in range(NBOOT):
    MULT[b_] = np.bincount(BOOT_DAYS[b_], minlength=len(ud))
NBIN = 1000


def boot_auc(y, p, msk):
    pp, yy, dd = p[msk], y[msk], inv[msk]
    edges = np.unique(np.quantile(pp, np.linspace(0, 1, NBIN + 1)[1:-1]))
    bi = np.searchsorted(edges, pp, side="right"); nb = len(edges) + 1
    H1 = np.zeros((len(ud), nb), np.float32); H0 = np.zeros((len(ud), nb), np.float32)
    np.add.at(H1, (dd[yy == 1], bi[yy == 1]), 1.0); np.add.at(H0, (dd[yy == 0], bi[yy == 0]), 1.0)
    P1 = MULT @ H1; P0 = MULT @ H0
    num = (P1 * (np.cumsum(P0, axis=1) - 0.5 * P0)).sum(1); den = P1.sum(1) * P0.sum(1)
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


def judge(y, p, msk):
    bs = boot_auc(y, p, msk); bs = bs[np.isfinite(bs)]
    per = {k: round(safe_auc(y[msk & (yrs == k)], p[msk & (yrs == k)]), 4) for k in YEARS}
    return dict(auc=round(safe_auc(y[msk], p[msk]), 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])] if len(bs) else [float("nan")] * 2,
                years_above_half=int(sum(v > 0.5 for v in per.values() if np.isfinite(v))), auc_by_year=per, n=int(msk.sum()))


# scaling statistics: one set per CPCV split (Step A) and one per left-out year (Step B), from training rows only
def stats_of(rows_):
    Xs_ = XA[rows_]; m_ = np.nanmedian(Xs_, axis=0); q75_, q25_ = np.nanpercentile(Xs_, 75, axis=0), np.nanpercentile(Xs_, 25, axis=0)
    return np.where(np.isfinite(m_), m_, 0.0).astype(np.float32), np.where((q75_ - q25_) > 1e-12, q75_ - q25_, 1.0).astype(np.float32)


SPLIT_MASKS = [calendar_year_cpcv_masks(yrs, day_idx, day_idx.copy(), sp, year_bounds) for sp in SPLITS]
SC = []      # X1: the Step A splits are not used
SCL = [stats_of(np.where(yrs != y_)[0]) for y_ in YEARS]
P(f"scaling statistics ready: {len(SC)} splits + {len(SCL)} left-out years ({time.time() - T0:.0f}s)")


def scaled(rows, st, cols_):
    return np.nan_to_num(np.clip((XA[np.ix_(rows, cols_)] - st[0][cols_]) / st[1][cols_], -4, 4), nan=0.0)


def run_group(job):
    """Step A: one indicator-by-timeframe group ALONE on one target, 28 CPCV splits. Also the year-pair table used for nested selection."""
    g, tn = job
    cols_ = np.array(GROUPS[g]); r = TR[tn]; ok = np.isfinite(r); y = (r > 0).astype(int)
    preds = np.full((n, len(SPLITS)), np.nan, np.float32)
    for s_i, (tr0, te0, _) in enumerate(SPLIT_MASKS):
        tri, tei = np.where(tr0 & ok)[0], np.where(te0 & ok)[0]
        if len(tei) == 0 or min(y[tri].sum(), (1 - y[tri]).sum()) < 50:
            continue
        lr, gb = fit_models(scaled(tri, SC[s_i], cols_), y[tri], train_weights(r[tri], y[tri], mins[tri]), 42 + s_i)
        preds[tei, s_i] = predict(lr, gb, scaled(tei, SC[s_i], cols_))
    got = np.isfinite(preds).any(1) & ok
    pr = np.full(n, np.nan, np.float32); pr[got] = np.nanmean(preds[got], axis=1)
    A = np.full((len(YEARS), len(YEARS)), np.nan)          # A[k, j]: AUC on year j from the model that saw neither k nor j
    for s_i in range(len(SPLITS)):
        rows = np.where(np.isfinite(preds[:, s_i]))[0]; ys = sorted(set(yrs[rows]))
        if len(ys) != 2:
            continue
        a_, b2 = YEARS.index(ys[0]), YEARS.index(ys[1])
        for k_, j_ in ((a_, b2), (b2, a_)):
            rj = rows[yrs[rows] == YEARS[j_]]; A[k_, j_] = safe_auc(y[rj], preds[rj, s_i])
    res = judge(y, pr.astype(float), got) if got.sum() > 500 else dict(auc=float("nan"), ci=[float("nan")] * 2, years_above_half=0, auc_by_year={}, n=int(got.sum()))
    res["columns"] = int(len(cols_))
    return g, tn, pr, A, res


def run_final(job):
    """Step B: one input set, one target, one left-out year. Returns the test-year scores and the training AUC."""
    tn, k, variant, cols_ = job
    r = TR[tn]; ok = np.isfinite(r); y = (r > 0).astype(int)
    tri, tei = np.where((yrs != YEARS[k]) & ok)[0], np.where((yrs == YEARS[k]) & ok)[0]
    if len(cols_) == 0 or len(tei) == 0 or min(y[tri].sum(), (1 - y[tri]).sum()) < 50:
        return tn, k, variant, tei, np.full(len(tei), 0.5, np.float32), float("nan")
    cols_ = np.array(cols_)
    Ztr = scaled(tri, SCL[k], cols_)
    lr, gb = fit_models(Ztr, y[tri], train_weights(r[tri], y[tri], mins[tri]), 42 + k)
    return tn, k, variant, tei, predict(lr, gb, scaled(tei, SCL[k], cols_)).astype(np.float32), safe_auc(y[tri], predict(lr, gb, Ztr))


# =====================================================================================================================
# EXPLORATION X2 (24 Nov 2026; exploratory, not pre-registered): is the "call held to 15:55" signal robust?
# Refits the call model with groups of inputs removed, compares with simple no-model filters, and runs placebo fits.
# =====================================================================================================================
pd.set_option("display.width", 250)
del STORE
NAMES69 = FIXED + FLOW_COLS + REGIME + OPT
CAL = ["L4_dow", "L4_tdom"]
DAYLVL = ["L4_vix_prev", "L4_vix_pct252_prev", "L4_dow", "L4_tdom", "B_gap_bp", "L4_B_cumrsi2_prev", "L4_B_above200_prev", "L1_atr_bp_daily", "L1_state_daily", "L1_ruleA_daily"]
VARS = {"the 69 inputs": NAMES69,
        "without the calendar (day of week / month)": [c for c in NAMES69 if c not in CAL],
        "without the 10 day-level inputs": [c for c in NAMES69 if c not in DAYLVL],
        "the 10 day-level inputs only": DAYLVL,
        "the calendar only": CAL,
        "without option flow": [c for c in NAMES69 if c not in FLOW_COLS],
        "without option quotes": [c for c in NAMES69 if c not in OPT]}
assert all(c in INPUTS for c in NAMES69)
NPLC = 8
DAYROWS = {d_: np.array(ix_) for d_, ix_ in ROWS_BY_DATE.items()}
rs_ = np.random.default_rng(2024)
SRC = []
for _ in range(NPLC):                                   # placebo: every day gets the outcomes of another day of the same year (nearest minute, within 4), 20+ days away
    src = np.full(n, -1)
    for y_ in YEARS:
        dy = sorted(set(dates[yrs == y_]))
        k_ = int(rs_.integers(20, len(dy) - 20)) if len(dy) > 45 else max(1, len(dy) // 2)
        for j_, d_ in enumerate(dy):
            tgt = DAYROWS[dy[(j_ + k_) % len(dy)]]; tm = mins[tgt]; rows_ = DAYROWS[d_]; mm_ = mins[rows_]
            pos = np.clip(np.searchsorted(tm, mm_), 0, len(tm) - 1); alt = np.clip(pos - 1, 0, len(tm) - 1)
            pick = np.where(np.abs(tm[alt] - mm_) <= np.abs(tm[pos] - mm_), alt, pos)
            src[rows_] = np.where(np.abs(tm[pick] - mm_) <= 4, tgt[pick], -1)
    SRC.append(src)
P(f"placebo maps built: share of rows with a donor outcome {[round(float((s_ >= 0).mean()), 3) for s_ in SRC]}")


def outcome(tn, plc):
    r = TR[tn]
    return r if plc < 0 else np.where(SRC[plc] >= 0, r[np.maximum(SRC[plc], 0)], np.nan)


def fit_var(job):
    vn, k, plc = job
    r = outcome("CALL_close", plc); ok = np.isfinite(r); y = (r > 0).astype(int)
    tri, tei = np.where((yrs != YEARS[k]) & ok)[0], np.where((yrs == YEARS[k]) & ok)[0]
    if len(tei) == 0 or min(y[tri].sum(), (1 - y[tri]).sum()) < 50:
        return vn, k, plc, tei, np.zeros(len(tei), np.float32), np.nan, np.nan
    cols_ = np.array([INPUTS.index(c) for c in VARS[vn]]); Ztr = scaled(tri, SCL[k], cols_)
    lr, gb = fit_models(Ztr, y[tri], train_weights(r[tri], y[tri], mins[tri]), 42 + k)
    ptr = predict(lr, gb, Ztr)
    return vn, k, plc, tei, predict(lr, gb, scaled(tei, SCL[k], cols_)).astype(np.float32), float(np.quantile(ptr, 0.8)), float(np.quantile(ptr, 0.9))


JOBS = [(vn, k, -1) for vn in VARS for k in range(len(YEARS))] + [("the 69 inputs", k, p_) for p_ in range(NPLC) for k in range(len(YEARS))]
PR, T80, T90 = {}, {}, {}
with Pool(7) as pool:
    for vn, k, plc, tei, p_, q8, q9 in pool.imap_unordered(fit_var, JOBS, chunksize=1):
        key = (vn, plc)
        if key not in PR:
            PR[key] = np.full(n, np.nan, np.float32); T80[key] = np.full(n, np.nan); T90[key] = np.full(n, np.nan)
        PR[key][tei] = p_; T80[key][yrs == YEARS[k]] = q8; T90[key][yrs == YEARS[k]] = q9
P(f"{len(JOBS)} fits done ({time.time() - T0:.0f}s)")


def bsci(vals, rows):
    s_ = np.bincount(inv[rows], weights=vals, minlength=len(ud)).astype(np.float32); c_ = np.bincount(inv[rows], minlength=len(ud)).astype(np.float32)
    num = MULT @ s_; den = MULT @ c_; b_ = num[den > 0] / den[den > 0]
    return np.percentile(b_, [2.5, 97.5])


def first_of_day(msk):
    rows = np.where(msk & (mins <= 899))[0]
    if len(rows) == 0:
        return rows
    d_ = dates[rows]; keep = np.r_[True, d_[1:] != d_[:-1]]
    return rows[keep]


def stat(vals, rows, scale=1.0, unit=""):
    ok = np.isfinite(vals[rows]); rows = rows[ok]
    if len(rows) < 30:
        return f"n {len(rows)}"
    v = vals[rows] * scale; lo, hi = bsci(v, rows); y_ = yrs[rows]
    by = [float(v[y_ == yy].mean()) for yy in YEARS if (y_ == yy).any()]
    return f"{v.mean():+7.2f}{unit} [{lo:+.2f}, {hi:+.2f}] right {float((v > 0).mean()):.3f} yrs {sum(x > 0 for x in by)}/{len(by)} (n {len(rows)})"


def report(label, key, plc):
    p_ = PR[key].astype(float); spy = outcome("SPYUP_close", plc); call = outcome("CALL_close", plc)
    ok = np.isfinite(p_)
    f80 = first_of_day(ok & (p_ >= T80[key])); f90 = first_of_day(ok & (p_ >= T90[key]))
    top10 = np.where(ok & (p_ >= T90[key]))[0]
    P(f"{label:<46} | one a day, first signal above the 80th pct: SPY to 15:55 {stat(spy, f80, 1e4, ' bp')} ; call after costs {stat(call, f80, 100, '%')}")
    P(f"{'':<46} | one a day, above the 90th pct:              SPY to 15:55 {stat(spy, f90, 1e4, ' bp')} ; call after costs {stat(call, f90, 100, '%')}")
    P(f"{'':<46} | every decision above the 90th pct:          SPY to 15:55 {stat(spy, top10, 1e4, ' bp')} ; call after costs {stat(call, top10, 100, '%')}")
    return float(np.nanmean(spy[f80]) * 1e4) if len(f80) else np.nan, float(np.nanmean(call[top10]) * 100) if len(top10) else np.nan


P("\nA. THE CALL MODEL WITH GROUPS OF INPUTS REMOVED (leave one year out; thresholds from the training years)")
for vn in VARS:
    report(vn, (vn, -1), -1)
P("\nB. PLACEBO: the same model fitted and scored on outcomes taken from another day of the same year (no real relation can exist)")
nulls = [report(f"placebo {p_ + 1}", ("the 69 inputs", p_), p_) for p_ in range(NPLC)]
real = report("REAL (the 69 inputs, repeated)", ("the 69 inputs", -1), -1)
P(f"placebo, one-a-day SPY move (bp): {[round(x[0], 1) for x in nulls]}; real {real[0]:+.1f} | placebo, call after costs above the 90th pct (%): {[round(x[1], 1) for x in nulls]}; real {real[1]:+.1f}")

# C. simple filters with no model: buy at the first decision of the day (10:00), hold to 15:55
_pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open"])
OPEN = _pan[_pan.m == 570].set_index("d").open.to_dict(); del _pan
ret_open_bp = (SPOT / np.array([OPEN.get(d_, np.nan) for d_ in dates]) - 1.0) * 1e4
since_pdc = ret_open_bp + G.B_gap_bp.values                      # move since yesterday's close, bp
vr = G.L4_vix_pct252_prev.values.astype(float); tdom = G.L4_tdom.values.astype(float)
first = first_of_day(np.ones(n, bool)); isfirst = np.zeros(n, bool); isfirst[first] = True
spy = TR["SPYUP_close"]; call = TR["CALL_close"]
P("\nC. SIMPLE FILTERS, NO MODEL: one trade a day at the first decision (10:00), held to 15:55")
vmed = np.nanmedian(vr); v1, v2 = np.nanquantile(vr, [1 / 3, 2 / 3])
for lab, m_ in (("every day", np.ones(n, bool)), ("SPY above yesterday's close at 10:00", since_pdc > 0), ("SPY below yesterday's close at 10:00", since_pdc <= 0),
                ("VIX rank in the low third", vr < v1), ("VIX rank in the high third", vr >= v2), ("VIX rank low third AND above yesterday's close", (vr < v1) & (since_pdc > 0)),
                ("first 3 trading days of the month", tdom <= 3), ("gap up (more than +10 bp)", G.B_gap_bp.values > 10), ("gap down (less than -10 bp)", G.B_gap_bp.values < -10)):
    rows = np.where(isfirst & m_)[0]
    P(f"{lab:<46} | SPY to 15:55 {stat(spy, rows, 1e4, ' bp')} ; call after costs {stat(call, rows, 100, '%')}")
P(f"\ndone in {time.time() - T0:.0f}s")
