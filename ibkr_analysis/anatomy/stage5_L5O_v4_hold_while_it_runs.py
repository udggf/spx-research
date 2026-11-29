"""Stage 5 L5-O v4: buy one call or put, hold while it runs (PREREG_STAGE5_L5O_v4_hold-while-it-runs.md).
python -I stage5_L5O_v4_hold_while_it_runs.py <mm dir> <flow extract> <option quote dir> <out dir> [OPT1_selection_v1.csv]
L5O_MODE=check: build everything from the real files and stop before any fit. L5O_MODE=smoke: every 6th day, outcomes shuffled.
The loader (rows, inputs, quotes, groups) is the OPT-1 script's; its header follows. The test itself is the last part.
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
SELF = sys.argv[5] if len(sys.argv) > 5 else ""          # OPT-1's nested selection (v4)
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
    HAVE = set(sorted(d for d in PLAN_DATES if os.path.exists(os.path.join(OPTD, f"{d}.parquet")))[::6])   # smoke: every 6th day on disk
else:
    HAVE = {d for d in PLAN_DATES if os.path.exists(os.path.join(OPTD, f"{d}.parquet"))}
P(f"data loaded; option days planned {len(PLAN_DATES)}, on disk {len(HAVE)} (mode {MODE}) ({time.time() - T0:.0f}s)")

# ---------------- decision rows (L5-M's, kept on days with option quotes) and the intraday regime inputs
F["key"] = list(zip(F.date.values, F.minute.values.astype(int)))
pos_of = dict(zip(F["key"], range(len(F))))
ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
STEP = 1                                              # v2: a decision every minute, 10:00 .. 15:00
ROWS_FULL, ROWS_EARLY = list(range(599, 945, STEP)), []      # v4: decisions 10:00 .. 15:45 (entries to 15:00, hold decisions to 15:45); no early-close days
recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0 or W.panel_idx[t] < 0 or not np.isfinite(W.atr14_adj[t - 1]) or d not in HAVE or d in early:
        continue
    for m in (ROWS_EARLY if d in early else ROWS_FULL):
        if (d, m) in pos_of and (d, m) not in ff and (d, m + 1) not in ff:                                    # v4: every minute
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


STORE = {}
for d_ in sorted(ROWS_BY_DATE):
    STORE[d_] = load_day(d_)
P(f"option quotes loaded: {sum(v is not None for v in STORE.values())} days with data, {sum(v is None for v in STORE.values())} empty ({time.time() - T0:.0f}s)")
XO = opt_inputs(STORE)
for v_ in STORE.values():                               # v4 keeps the bid / ask store for the trading simulation; the sizes are no longer needed
    if v_ is not None:
        v_.pop("BS", None); v_.pop("AS", None)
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

# =====================================================================================================================
# L5-O v4 (PREREG_STAGE5_L5O_v4_hold-while-it-runs.md): buy one call or put, hold while it runs
# =====================================================================================================================
from sklearn.linear_model import Ridge  # noqa: E402

OFFS = np.array([-8, -6, -4, -3, -2, -1, 0, 1, 2]); NO = len(OFFS)     # dollars from the at-the-money strike; in the money is negative
CAND = [6, 5, 4]                                                       # entry candidates: at the money, 1 and 2 dollars in the money
ITMO = [0, 1, 2, 3]                                                    # -8 .. -3: what a trend day is holding
SIDES = ("call", "put"); HZS = ("R30", "RC")
NBOOT = 2000 if MODE != "smoke" else 200
ud, inv = np.unique(dates, return_inverse=True); D = len(ud)
MULT = np.zeros((NBOOT, D), np.float32)
_bi = np.random.default_rng(7).integers(0, D, (NBOOT, D))
for b_ in range(NBOOT):
    MULT[b_] = np.bincount(_bi[b_], minlength=D)
del _bi
DAY_LO = np.zeros(n, int); DAY_HI = np.zeros(n, int); SPANS = []
for d_, idxs_ in ROWS_BY_DATE.items():
    assert idxs_ == list(range(idxs_[0], idxs_[-1] + 1)), "rows of a day are not contiguous"
    DAY_LO[idxs_] = idxs_[0]; DAY_HI[idxs_] = idxs_[-1]; SPANS.append((idxs_[0], idxs_[-1]))
GRID = ((mins - 599 - (day_idx % 30)) % 30) == 0                       # fitting rows: rotating 30-minute grid
EV5 = ((mins - 599) % 5 == 0) & (mins <= 899)                          # Step 1 rows: the 5-minute grid 10:00-15:00


def build_option_arrays():
    """Quotes of every (row, call / put, strike offset): at the decision, 15 minutes before, at the entry stamp, 30 minutes later, at 15:55."""
    names = ("bid_d", "ask_d", "bid_p", "ask_p", "bid_e", "ask_e", "bid_30", "ask_30", "bid_c", "ask_c")
    A_ = {k: np.full((n, 2, NO), np.nan, np.float32) for k in names}
    STD_ = np.full(n, np.nan, np.float32)
    for date, idxs in ROWS_BY_DATE.items():
        st = STORE.get(date)
        if st is None:
            continue
        K, B, Aq = st["K"], st["B"], st["A"]
        ii = np.array(idxs); s0 = S0[ii].astype(int); k0 = K0[ii].astype(int)

        def q(arr, ty, kk, s):
            j = np.searchsorted(K, kk); jj = np.minimum(j, len(K) - 1)
            ok_ = (j < len(K)) & (K[jj] == kk) & (s >= 0) & (s < NS)
            out = np.full(len(kk), np.nan, np.float32); out[ok_] = arr[ty, jj[ok_], s[ok_]]
            return out
        cb, ca, pb, pa = q(B, 0, k0, s0), q(Aq, 0, k0, s0), q(B, 1, k0, s0), q(Aq, 1, k0, s0)
        STD_[ii] = np.where(valid(cb, ca) & valid(pb, pa), (ca + cb) / 2 + (pa + pb) / 2, np.nan)
        sc = np.full(len(ii), XCLOSE)
        for ty in (0, 1):
            for o, off in enumerate(OFFS):
                kk = k0 + (int(off) if ty == 0 else -int(off))
                for nm, s in (("d", s0), ("p", s0 - 15), ("e", s0 + LAT), ("30", s0 + LAT + 30), ("c", sc)):
                    A_["bid_" + nm][ii, ty, o] = q(B, ty, kk, s); A_["ask_" + nm][ii, ty, o] = q(Aq, ty, kk, s)
    return A_, STD_


Q, STD = build_option_arrays()
mid = lambda nm: np.where(valid(Q["bid_" + nm], Q["ask_" + nm]), (Q["ask_" + nm] + Q["bid_" + nm]) / 2, np.nan)  # noqa: E731
MID_D, MID_P, MID_E, MID_30, MID_C = mid("d"), mid("p"), mid("e"), mid("30"), mid("c")
OKD = np.isfinite(MID_D) & (MID_D >= MINPX) & np.isfinite(STD)[:, None, None] & (STD > 0)[:, None, None]      # the option can be assessed at this decision
OKE = np.isfinite(MID_E) & (Q["ask_e"] >= MINPX) & (MID_E >= MINPX)                                           # it can be bought one minute later
has30 = ((S0 + LAT + 30) <= XCLOSE)[:, None, None]
G30 = np.where(OKE & np.isfinite(MID_30) & has30, MID_30 / MID_E - 1.0, np.nan).astype(np.float32)             # price move before costs
GC = np.where(OKE & np.isfinite(MID_C), MID_C / MID_E - 1.0, np.nan).astype(np.float32)
N30 = np.where(np.isfinite(G30), (Q["bid_30"] - Q["ask_e"] - 2 * COMM) / Q["ask_e"], np.nan).astype(np.float32)   # after costs
NC = np.where(np.isfinite(GC), (Q["bid_c"] - Q["ask_e"] - 2 * COMM) / Q["ask_e"], np.nan).astype(np.float32)
KS = np.stack([K0[:, None] + OFFS[None, :], K0[:, None] - OFFS[None, :]], axis=1).astype(float)                # (n, 2, NO) strikes
MNY = np.stack([SPOT[:, None] - KS[:, 0], KS[:, 1] - SPOT[:, None]], axis=1) / STD[:, None, None]              # in the money is positive
COST = np.where(OKD, ((Q["ask_d"] - Q["bid_d"]) + 2 * COMM) / MID_D, np.nan).astype(np.float32)                # spread + round-trip commission, share of the mid
OWN = np.stack([MNY, MID_D / STD[:, None, None], COST, np.log(MID_D / MID_P)], axis=-1).astype(np.float32)     # the option's own inputs
OWN[~np.isfinite(OWN)] = np.nan
OWN_NAMES = ["X_moneyness", "X_price_vs_straddle", "X_cost_share", "X_chg15"]
if MODE == "smoke":                                                    # smoke: outcomes shuffled across rows within the year, so no real relation is fitted or scored
    rs_ = np.random.default_rng(5)
    for y_ in YEARS:
        rw = np.where(yrs == y_)[0]
        if len(rw):
            pm = rs_.permutation(rw)
            for arr_ in (G30, GC, N30, NC):
                arr_[rw] = arr_[pm]
    P("SMOKE: outcomes shuffled across rows within each year; nothing below is a real result")
P(f"option arrays built: rows {n:,}; share of rows assessable (call / put, by strike offset {OFFS.tolist()}): "
  f"{np.round(OKD.mean(0), 3).tolist()}; fitting-grid rows {int(GRID.sum()):,}; rows with an R30 target (call, at the money) {int(np.isfinite(G30[:, 0, 6]).sum()):,}, "
  f"RC {int(np.isfinite(GC[:, 0, 6]).sum()):,} ({time.time() - T0:.0f}s)")

# ---------------- input sets: the 69, and the 69 plus OPT-1's nested selection for the matching target and test year
IDX69L = [INPUTS.index(c) for c in FIXED + FLOW_COLS + REGIME + OPT]
TGT = {("call", "RC"): "CALL_close", ("put", "RC"): "PUT_close", ("call", "R30"): "CALL_30m", ("put", "R30"): "PUT_30m"}
SELG = {}
if SELF and os.path.exists(SELF):
    sel_ = pd.read_csv(SELF)
    for r_ in sel_.itertuples(index=False):
        SELG[(str(r_.target), str(r_.test_year))] = [g for g in (str(r_.groups).split(" | ") if isinstance(r_.groups, str) else []) if g in GROUPS]
    P(f"OPT-1 selection read from {SELF}: {len(sel_)} target-year cases; groups per case for the four targets used here: "
      f"{ {t_: [len(SELG.get((t_, y_), [])) for y_ in YEARS] for t_ in sorted(set(TGT.values()))} }")
elif MODE == "smoke":
    SELG = {(t_, y_): GNAMES[:3] for t_ in TGT.values() for y_ in YEARS}
    P("SMOKE: no selection file; a made-up selection of three groups is used to exercise the primary input set")
else:
    P("no OPT-1 selection file: the primary input set is the 69 (as pre-registered)")
HAVE_SEL = bool(SELG)
VARIANTS = ("PRIMARY", "69") if HAVE_SEL else ("69",)
MAINV = VARIANTS[0]


def cols_for(side, hz, k, variant):
    if variant == "69":
        return list(IDX69L)
    gs = SELG.get((TGT[(side, hz)], YEARS[k]), [])
    return sorted(set(IDX69L) | {j for g in gs for j in GROUPS[g]})


if MODE == "check":
    P(f"check mode: input columns per head and test year (primary): "
      f"{ {f'{sd} {hz}': [len(cols_for(sd, hz, k, MAINV)) for k in range(len(YEARS))] for sd in SIDES for hz in HZS} }")
    P(f"targets finite, by side and strike offset: R30 {np.isfinite(G30).sum(0).tolist()}; RC {np.isfinite(GC).sum(0).tolist()}")
    P("check mode: stopping before any fit"); sys.exit(0)


def run_fit(job):
    """One head (call / put x R30 / RC), one left-out year, one input set. Returns the out-of-sample predictions (rows of that year x strike offsets)."""
    side, hz, k, variant = job; s = SIDES.index(side)
    T = (G30 if hz == "R30" else GC)[:, s, :]
    cols_ = np.array(cols_for(side, hz, k, variant))
    te = np.where(yrs == YEARS[k])[0]; tr = np.where((yrs != YEARS[k]) & GRID)[0]
    if len(te) == 0 or len(tr) == 0:
        return side, hz, k, variant, te, np.full((len(te), NO), np.nan, np.float32), 0, np.nan, len(cols_)
    Xtr = XA[np.ix_(tr, cols_)].astype(np.float64)
    med = np.nanmedian(Xtr, 0); iqr = np.nanpercentile(Xtr, 75, 0) - np.nanpercentile(Xtr, 25, 0)
    med[~np.isfinite(med)] = 0.0; iqr[~(iqr > 0)] = 1.0
    sc_ = lambda X: np.nan_to_num(np.clip((X - med) / iqr, -4, 4), nan=0.0).astype(np.float32)  # noqa: E731
    Ztr = sc_(Xtr); del Xtr
    otr = OWN[tr, s]; of_ = otr.reshape(-1, 4).astype(np.float64)
    omed = np.nanmedian(of_, 0); oiqr = np.nanpercentile(of_, 75, 0) - np.nanpercentile(of_, 25, 0)
    omed[~np.isfinite(omed)] = 0.0; oiqr[~(oiqr > 0)] = 1.0
    des = lambda Zm, own: np.column_stack([Zm, np.nan_to_num(np.clip((own - omed) / oiqr, -4, 4), nan=0.0)]).astype(np.float32)  # noqa: E731
    Xs, ys = [], []
    for o in range(NO):
        t_ = T[tr, o]; ok = np.isfinite(t_) & OKD[tr, s, o]
        if ok.any():
            Xs.append(des(Ztr[ok], otr[ok, o])); ys.append(np.clip(t_[ok], -1.0, 3.0))
    X = np.vstack(Xs); y = np.concatenate(ys).astype(np.float64)
    rd = Ridge(alpha=0.5 * len(y)).fit(X, y)
    gb = lgb.LGBMRegressor(objective="regression", n_estimators=100, learning_rate=0.03, max_depth=2, num_leaves=4, min_child_samples=1500, reg_lambda=25.0,
                           subsample=0.8, subsample_freq=1, colsample_bytree=0.8, n_jobs=1, random_state=42 + k, verbose=-1).fit(X, y)
    ptr = 0.5 * (rd.predict(X) + gb.predict(X))
    ins = float(np.corrcoef(ptr, y)[0, 1]) if np.std(ptr) > 0 else np.nan
    Zte = sc_(XA[np.ix_(te, cols_)].astype(np.float64))
    pred = np.full((len(te), NO), np.nan, np.float32)
    for o in range(NO):
        ok = OKD[te, s, o]
        if ok.any():
            Dm = des(Zte[ok], OWN[te[ok], s, o]); pred[ok, o] = 0.5 * (rd.predict(Dm) + gb.predict(Dm))
    return side, hz, k, variant, te, pred, len(y), ins, len(cols_)


JOBS = [(sd, hz, k, v) for v in VARIANTS for sd in SIDES for hz in HZS for k in range(len(YEARS))]
PRED = {(v, sd, hz): np.full((n, NO), np.nan, np.float32) for v in VARIANTS for sd in SIDES for hz in HZS}
FITINFO = {}
with Pool(7) as pool:
    for sd, hz, k, v, te, pred, nfit, ins, ncol in pool.imap_unordered(run_fit, JOBS, chunksize=1):
        PRED[(v, sd, hz)][te] = pred; FITINFO[(v, sd, hz, k)] = dict(fit_rows=int(nfit), in_sample_corr=None if not np.isfinite(ins) else round(ins, 4), inputs=int(ncol) + 4)
        if len(FITINFO) % 16 == 0:
            P(f"  fits: {len(FITINFO)} of {len(JOBS)} done ({time.time() - T0:.0f}s)")
for v in VARIANTS:
    for sd in SIDES:
        PRED[(v, sd, "R30")][mins > 923] = np.nan                       # after 15:24 only RC exists
P(f"{len(JOBS)} fits done; fitting rows per fit about {int(np.mean([f_['fit_rows'] for f_ in FITINFO.values()])):,}; inputs per fit "
  f"{ {v: int(np.mean([f_['inputs'] for (v_, *_), f_ in FITINFO.items() if v_ == v])) for v in VARIANTS} } ({time.time() - T0:.0f}s)")


# ---------------- statistics helpers (day-block bootstrap)
def blockstat(vals, rows):
    vals = np.asarray(vals, float); rows = np.asarray(rows, int)
    if len(vals) == 0:
        return dict(n=0)
    di = inv[rows]
    s_ = np.bincount(di, weights=vals, minlength=D).astype(np.float32); c_ = np.bincount(di, minlength=D).astype(np.float32)
    num = MULT @ s_; den = MULT @ c_; bs = num[den > 0] / den[den > 0]
    y_ = yrs[rows]; by = {yy: round(float(vals[y_ == yy].mean()), 4) for yy in YEARS if (y_ == yy).any()}
    return dict(n=int(len(vals)), mean=round(float(vals.mean()), 4), ci95=[round(float(x), 4) for x in np.percentile(bs, [2.5, 97.5])],
                positive_years=int(sum(x > 0 for x in by.values())), years=len(by), by_year=by)


def rankcorr(a, b):
    return float(pd.Series(a).rank().corr(pd.Series(b).rank())) if len(a) > 10 else np.nan


# ---------------- Step 1: can it rank what an option does next? (the owner's gate)
def step1(v, sd, hz, offs):
    s = SIDES.index(sd); G_, N_ = (G30, N30) if hz == "R30" else (GC, NC)
    rw = np.where(EV5)[0]
    p_ = PRED[(v, sd, hz)][rw][:, offs].reshape(-1).astype(float); g_ = G_[rw, s][:, offs].reshape(-1).astype(float); n_ = N_[rw, s][:, offs].reshape(-1).astype(float)
    rr = np.repeat(rw, len(offs)); oc = np.tile(np.arange(len(offs)), len(rw)); ok = np.isfinite(p_) & np.isfinite(g_) & np.isfinite(n_)
    p_, g_, n_, rr, oc = p_[ok], g_[ok], n_[ok], rr[ok], oc[ok]; yy = yrs[rr]
    top = np.zeros(len(p_), bool); bot = np.zeros(len(p_), bool); ptop = np.zeros(len(p_), bool)
    for y_ in YEARS:
        my = yy == y_
        if my.sum() > 50:
            ptop |= my & (p_ >= np.quantile(p_[my], 0.8))               # as first registered: pooled over the strikes (can rank the strike, not the moment)
        for c_ in range(len(offs)):                                      # Amendment 1: within each year AND strike distance, so it measures timing only
            m_ = my & (oc == c_)
            if m_.sum() > 50:
                top |= m_ & (p_ >= np.quantile(p_[m_], 0.8)); bot |= m_ & (p_ <= np.quantile(p_[m_], 0.2))
    if top.sum() == 0:
        return dict(n=0)
    gt, nt = blockstat(g_[top], rr[top]), blockstat(n_[top], rr[top])
    return dict(n=int(len(p_)), rank_corr=round(rankcorr(p_, g_), 4), top_before_costs=gt, top_after_costs=nt, pooled_top_before_costs=blockstat(g_[ptop], rr[ptop]),
                bottom_before_costs=round(float(g_[bot].mean()), 4), all_before_costs=round(float(g_.mean()), 4), all_after_costs=round(float(n_.mean()), 4),
                gate=bool(gt["ci95"][0] > 0 and gt["positive_years"] >= 6))


S1, S1I = {}, {}
P("\nSTEP 1 - top fifth of out-of-sample predictions within each year and strike distance; entry candidates (at the money, 1 and 2 dollars in the money), 5-minute grid 10:00-15:00")
for v in VARIANTS:
    for sd in SIDES:
        for hz in HZS:
            r_ = step1(v, sd, hz, CAND); S1[f"{v}|{sd}|{hz}"] = r_
            ri = step1(v, sd, hz, ITMO); S1I[f"{v}|{sd}|{hz}"] = ri
            if r_.get("n"):
                g_, n_ = r_["top_before_costs"], r_["top_after_costs"]
                P(f"{v:<8} {sd:<4} {'30 minutes' if hz == 'R30' else 'to 15:55':<10}: top fifth before costs {g_['mean']:+.4f} [{g_['ci95'][0]:+.4f}, {g_['ci95'][1]:+.4f}] {g_['positive_years']}/{g_['years']} yrs"
                  f" | after costs {n_['mean']:+.4f} [{n_['ci95'][0]:+.4f}, {n_['ci95'][1]:+.4f}] {n_['positive_years']}/{n_['years']} yrs | bottom fifth before costs {r_['bottom_before_costs']:+.4f}"
                  f" | all {r_['all_before_costs']:+.4f} / {r_['all_after_costs']:+.4f} | rank corr {r_['rank_corr']:+.4f} | GATE {r_['gate']}"
                  f" | pooled over strikes (as first registered) {r_['pooled_top_before_costs']['mean']:+.4f} [{r_['pooled_top_before_costs']['ci95'][0]:+.4f}, {r_['pooled_top_before_costs']['ci95'][1]:+.4f}]"
                  + (f" || deep in the money rows: top before costs {ri['top_before_costs']['mean']:+.4f} [{ri['top_before_costs']['ci95'][0]:+.4f}, {ri['top_before_costs']['ci95'][1]:+.4f}], bottom {ri['bottom_before_costs']:+.4f}" if ri.get("n") else ""))
GATE_HEADS = [k_ for k_, r_ in S1.items() if k_.startswith(MAINV + "|") and r_.get("gate")]
P(f"heads passing the gate (primary input set): {GATE_HEADS if GATE_HEADS else 'none'}")


# ---------------- Step 2: the policy
def manage(i, s, o, PM, mode):
    """Entry decided at row i for side s, strike offset index o. mode: model (hold while the predicted move is above zero), h120, close."""
    d = dates[i]; st = STORE.get(d)
    if st is None:
        return None
    K = st["K"]; kk = int(K0[i]) + (int(OFFS[o]) if s == 0 else -int(OFFS[o])); j = int(np.searchsorted(K, kk)); e = int(S0[i]) + LAT
    if j >= len(K) or K[j] != kk or e >= NS:
        return None
    b, a = st["B"][s, j], st["A"][s, j]
    if not valid(b[e], a[e]) or float(a[e]) < MINPX:
        return None
    ask = float(a[e]); hi = int(DAY_HI[i]); x, why = XCLOSE, "end of day"
    if mode == "model" and hi > i:
        rr = np.arange(i + 1, hi + 1)
        v_ = (kk - K0[rr]) * (1 if s == 0 else -1)
        oh = np.abs(v_[:, None] - OFFS[None, :]).argmin(1)
        pr = PM[s][rr, oh]
        hit = np.isfinite(pr) & (pr <= 0)
        if hit.any():
            x = int(S0[rr[int(hit.argmax())]]) + LAT; why = "model"
    elif mode == "h120" and e + 120 < XCLOSE:
        x, why = e + 120, "120 minutes"
    x = max(x, e + 1); bx, xs = 0.0, 389; found = False
    for s_ in range(x, 390):
        if valid(b[s_], a[s_]):
            bx, xs, found = float(b[s_]), s_, True
            break
    if not found:
        why += " (no quote)"
    return dict(i=int(i), date=d, year=d[:4], side=SIDES[s], strike=kk, off=int(OFFS[o]), s=s, o=o, entry=e, exit=xs, premium=round(ask * 100, 0),
                r=(bx - ask - 2 * COMM) / ask, usd=(bx - ask - 2 * COMM) * 100, minutes=xs - e, why=why)


def pmax(v):
    out = []
    for sd in SIDES:
        a_, b_ = PRED[(v, sd, "R30")], PRED[(v, sd, "RC")]
        out.append(np.where(np.isfinite(a_) | np.isfinite(b_), np.fmax(a_, b_), np.nan))
    return out


def run_policy(PM):
    edge = np.full((n, 6), -np.inf)
    for s in (0, 1):
        for c, o in enumerate(CAND):
            e_ = PM[s][:, o] - COST[:, s, o]
            edge[:, s * 3 + c] = np.where(np.isfinite(e_) & OKE[:, s, o], e_, -np.inf)
    best = edge.argmax(1); eb = edge.max(1); can = (eb > 0) & (mins <= 899)
    trs = []
    for lo, hi in SPANS:
        p = lo
        while p <= hi:
            cd = np.nonzero(can[p:hi + 1])[0]
            if len(cd) == 0:
                break
            i = p + int(cd[0]); s, c = divmod(int(best[i]), 3)
            t_ = manage(i, s, CAND[c], PM, "model")
            if t_ is None:
                p = i + 1
                continue
            t_["edge"] = float(eb[i]); trs.append(t_)
            nx = np.nonzero(S0[i + 1:hi + 1] >= t_["exit"])[0]
            if len(nx) == 0:
                break
            p = i + 1 + int(nx[0])
    return trs, float(can.mean())


def tstats(trs):
    if not trs:
        return dict(trades=0)
    T_ = pd.DataFrame(trs); bs = blockstat(T_.r.values, T_.i.values)
    uy = T_.groupby("year").usd.sum()
    return dict(trades=int(len(T_)), days_traded=int(T_.date.nunique()), winners=round(float((T_.usd > 0).mean()), 4), mean_r=bs["mean"], ci95=bs["ci95"], median_r=round(float(T_.r.median()), 4),
                usd_per_trade=round(float(T_.usd.mean()), 2), usd_total=round(float(T_.usd.sum()), 0), usd_by_year={k_: round(float(v_), 0) for k_, v_ in uy.items()},
                positive_years=int((uy > 0).sum()), years=int(len(uy)), median_minutes=float(T_.minutes.median()), mean_minutes=round(float(T_.minutes.mean()), 1),
                p90_minutes=float(T_.minutes.quantile(0.9)), why=T_.why.value_counts().to_dict(), sides=T_.side.value_counts().to_dict(), strike_offsets=T_.off.value_counts().to_dict(),
                mean_premium_usd=round(float(T_.premium.mean()), 0))


def reprice(trs, PM, mode):
    out = [manage(t_["i"], t_["s"], t_["o"], PM, mode) for t_ in trs]
    return [x for x in out if x is not None]


def paired(trs, refs):
    ref = {(x["i"], x["s"], x["o"]): x["r"] for x in refs}
    d_ = [(t_["r"] - ref[(t_["i"], t_["s"], t_["o"])], t_["i"]) for t_ in trs if (t_["i"], t_["s"], t_["o"]) in ref]
    return blockstat([a_ for a_, _ in d_], [b_ for _, b_ in d_]) if d_ else dict(n=0)


def line(nm, st):
    if not st.get("trades"):
        return f"{nm}: no trades"
    return (f"{nm}: {st['trades']} trades on {st['days_traded']} days | winners {st['winners']:.3f} | mean return after costs {st['mean_r']:+.4f} [{st['ci95'][0]:+.4f}, {st['ci95'][1]:+.4f}] | "
            f"median {st['median_r']:+.3f} | $ a trade {st['usd_per_trade']:+.2f} | total ${st['usd_total']:+,.0f} | positive years {st['positive_years']}/{st['years']} | "
            f"held median {st['median_minutes']:.0f} / mean {st['mean_minutes']:.0f} / 90th pct {st['p90_minutes']:.0f} min | sold: {st['why']} | {st['sides']} | strike offsets {st['strike_offsets']}")


ROWS_YM = {}
for i_ in np.where(mins <= 899)[0]:
    ROWS_YM.setdefault((yrs[i_], int(mins[i_])), []).append(int(i_))
ROWS_YM = {k_: np.array(v_) for k_, v_ in ROWS_YM.items()}


def random_control(trs, PM, draws):
    rs_ = np.random.default_rng(99); out = []
    for _ in range(draws):
        rr = []
        for t_ in trs:
            pool_ = ROWS_YM[(t_["year"], int(mins[t_["i"]]))]
            for _try in range(5):
                x = manage(int(pool_[rs_.integers(len(pool_))]), t_["s"], t_["o"], PM, "model")
                if x is not None:
                    rr.append(x["r"]); break
        out.append(float(np.mean(rr)) if rr else np.nan)
    out = np.array(out); out = out[np.isfinite(out)]
    return dict(draws=int(len(out)), mean=round(float(out.mean()), 4), p95=round(float(np.percentile(out, 95)), 4)) if len(out) else dict(draws=0)


# the trend-day test rule (a test rule, not a playbook): at-the-money option with the move since the open, when that move is in the top third for that time of day
_pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open"])
OPEN = _pan[_pan.m == 570].set_index("d").open.to_dict(); del _pan
RET_OPEN = SPOT / np.array([OPEN.get(d_, np.nan) for d_ in dates]) - 1.0
TREND_MINS = list(range(599, 840, 30))                                  # decisions 10:00 .. 14:00 on the 30-minute grid
TREND = []
for k, y_ in enumerate(YEARS):
    for m_ in TREND_MINS:
        oth = (yrs != y_) & (mins == m_) & np.isfinite(RET_OPEN)
        if oth.sum() < 100:
            continue
        thr = float(np.quantile(np.abs(RET_OPEN[oth]), 2 / 3))
        for i_ in np.where((yrs == y_) & (mins == m_) & (np.abs(RET_OPEN) > thr))[0]:
            TREND.append(dict(i=int(i_), s=0 if RET_OPEN[i_] > 0 else 1, o=6))

RES = {}
for v in VARIANTS:
    PM = pmax(v)
    trs, share = run_policy(PM)
    st = tstats(trs); RES[v] = dict(policy=st, share_of_entry_minutes_with_positive_edge=round(share, 4))
    P(f"\nSTEP 2 - POLICY, input set {v} (share of entry minutes with a positive edge {share:.4f})")
    P(line("  the model's exit (hold while the predicted move is above zero)", st))
    if not trs:
        continue
    r120, rcl = reprice(trs, PM, "h120"), reprice(trs, PM, "close")
    s120, scl = tstats(r120), tstats(rcl); d120, dcl = paired(trs, r120), paired(trs, rcl)
    P(line("  same entries, sold after 120 minutes", s120)); P(line("  same entries, held to 15:55", scl))
    P(f"  the model's exit minus 120 minutes: {d120.get('mean')} {d120.get('ci95')}; minus hold to 15:55: {dcl.get('mean')} {dcl.get('ci95')} (mean return per trade after costs, day-block 95% interval)")
    ctrl = random_control(trs, PM, 100 if MODE != "smoke" else 5)
    P(f"  random-entry control (same year, minute, side, strike distance; same hold rule): {ctrl}")
    tt = [x for x in (manage(t_["i"], t_["s"], t_["o"], PM, "model") for t_ in TREND) if x is not None]
    t120, tcl = reprice(tt, PM, "h120"), reprice(tt, PM, "close")
    P(line("  TREND-DAY TEST RULE (not a playbook), the model's exit", tstats(tt))); P(line("  trend-day test rule, sold after 120 minutes", tstats(t120))); P(line("  trend-day test rule, held to 15:55", tstats(tcl)))
    td120, tdcl = paired(tt, t120), paired(tt, tcl)
    P(f"  trend-day rule, the model's exit minus 120 minutes: {td120.get('mean')} {td120.get('ci95')}; minus hold to 15:55: {tdcl.get('mean')} {tdcl.get('ci95')}")
    exit_adds = bool(d120.get("n") and dcl.get("n") and d120["ci95"][0] > 0 and dcl["ci95"][0] > 0)
    trend_exit_adds = bool(td120.get("n") and tdcl.get("n") and td120["ci95"][0] > 0 and tdcl["ci95"][0] > 0)
    if st["trades"] < 200:
        verdict = "too few trades to judge"
    elif st["ci95"][0] > 0 and st["positive_years"] >= 6 and ctrl.get("draws") and st["mean_r"] > ctrl["p95"] and any(k_.startswith(v + "|") and r_.get("gate") for k_, r_ in S1.items()):
        verdict = "money result"
    else:
        verdict = "no edge shown"
    P(f"  VERDICT ({v}): {verdict} | the exit decision adds value on the policy's entries: {exit_adds} | on the trend-day test rule: {trend_exit_adds}")
    RES[v].update(sold_after_120=s120, held_to_close=scl, exit_minus_120=d120, exit_minus_close=dcl, random_control=ctrl, verdict=verdict, exit_adds_value=exit_adds,
                  trend_rule=dict(model_exit=tstats(tt), sold_after_120=tstats(t120), held_to_close=tstats(tcl), exit_minus_120=td120, exit_minus_close=tdcl, exit_adds_value=trend_exit_adds))
    if v == MAINV:
        hm_ = lambda s_: f"{(s_ + 570) // 60}:{(s_ + 570) % 60:02d}"  # noqa: E731
        TD = pd.DataFrame(trs)
        pd.DataFrame(dict(date=TD.date, entry_time=TD.entry.map(hm_), option=TD.side, strike=TD.strike, dollars_in_the_money_at_entry=-TD.off, premium_paid_usd=TD.premium,
                          minutes_held=TD.minutes, exit_time=TD.exit.map(hm_), why_sold=TD.why, return_pct=(TD.r * 100).round(1), result_usd=TD.usd.round(2),
                          predicted_edge=TD.edge.round(4))).to_csv(os.path.join(OUT, "L5OV4_trades_v4.csv"), index=False)

summary = dict(prereg="PREREG_STAGE5_L5O_v4_hold-while-it-runs.md", mode=MODE, rows=int(n), days=int(D), variants=list(VARIANTS), have_selection=HAVE_SEL,
               fits={f"{a_}|{b_}|{c_}|{YEARS[d_]}": f_ for (a_, b_, c_, d_), f_ in FITINFO.items()}, step1_entry_candidates=S1, step1_deep_in_the_money=S1I,
               gate_heads=GATE_HEADS, policy=RES, trials=len(JOBS), elapsed_s=round(time.time() - T0, 1))
json.dump(summary, open(os.path.join(OUT, "L5OV4_summary_v4.json"), "w"), indent=1, default=str)
P(f"\nstrict ledger: + {len(JOBS)} fits")
P(f"done in {time.time() - T0:.0f}s")
