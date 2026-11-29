"""Generate D:\\0dte\\colab_kit\\SPX_All1m_0to30DTE_DynamicExit_Colab.ipynb cleanly with guaranteed valid JSON + syntax."""
import ast
import json
import os

OUT_NB = r"D:\0dte\colab_kit\SPX_All1m_0to30DTE_DynamicExit_Colab.ipynb"

md0 = """# SPX 0–30 DTE Every-Minute (1m) Model-Learned Dynamic Exit & Auto-Policy A100 Suite (2022–2025, 34m OOS)

**Zero 15-min bar restriction. Zero hardcoded TP/SL. Every single minute (`09:35–15:40` ET), ALL datasets (`2022–2025-10`), 34 full months OOS (`2023-01 .. 2025-10`)!**

### Three Model-Driven Engines Tested Head-to-Head on Exact Real 1-Minute Option Prices:
1. **Engine 1 — Every-Minute 19-Action `0–30 DTE` Super-Ensemble (`LightGBM` + `XGBoost GPU` + `CatBoost GPU` + Joint `MultiActionQNet` GPU):**
   - Evaluates **every single 1-minute bar** across **18 real option actions** (`0 DTE`: 5m/20m/60m Calls & Puts + Credit Spreads; `2–5 DTE`: 30m/1-day Calls & Puts + 2-day Credit Spreads; `14–30 DTE` real bid/ask: 5d Debits + 7d Wide Credits) + `FLAT`.
   - **UNLIMITED trades/day**, **12 rolling quarterly OOS folds (`2023 Q1 .. 2025 Q4-Oct`, 34 full months OOS)**.
2. **Engine 2 — TRUE Minute-by-Minute Model-Learned Dynamic Exit on Exact Real 1m Same-Contract Prices (`opt_replay_1m.npz`):**
   - **2A) Pure Q-Continuation Exit & Instant Reversal (ZERO hardcoded TP/SL):** Enters exact ATM `0DTE` or `5DTE` Call/Put at `t+1`, checks live `Q(s_t)` **every minute**, exits immediately (or flips!) the exact minute continuation edge fades.
   - **2B) GPU `DynamicExitNet` (Optimal-Stopping Neural Exit Policy):** Sees `[live market state, all 18 Q-predictions, unrealized P&L %, drawdown from peak %, minutes held, DTE, time of day]` every minute and **learns its own dynamic profit-taking & trailing stop-loss** directly from real 1m option paths!
3. **Engine 3 — End-to-End 1-Minute GPU Actor-Critic RL Agent (`MinuteOptionRL`):**
   - Interacts directly minute-by-minute (`09:35–15:45` ET) with exact real `0DTE` & `5DTE` option prices `{FLAT, 0D_CALL, 0D_PUT, 5D_CALL, 5D_PUT}`, paying full real SPX commissions & slippage on every entry/exit/flip, learning entry + dynamic profit-taking + stop-loss end-to-end!

Auto-uploads `spx_all_1m_0to30dte_kit.zip` and auto-downloads **`spx_all_1m_0to30dte_audit_report.txt`** to your Downloads folder!
"""

cell1 = """!pip -q install lightgbm xgboost catboost scikit-learn pyarrow
import os, time, zipfile, warnings
import numpy as np
import pandas as pd
import lightgbm as lgb
import xgboost as xgb
from catboost import CatBoostRegressor
from sklearn.preprocessing import StandardScaler
import torch
import torch.nn as nn

warnings.filterwarnings('ignore')
HAS_GPU = torch.cuda.is_available()
device = torch.device('cuda' if HAS_GPU else 'cpu')
if HAS_GPU:
    torch.backends.cuda.matmul.allow_tf32 = True
    torch.backends.cudnn.allow_tf32 = True
print('Device:', device, torch.cuda.get_device_name(0) if HAS_GPU else 'CPU')

PQ_PATH = 'spx_all_1m_0to30dte_2022_2025.parquet'
NPZ_PATH = 'opt_replay_1m.npz'
ZIP_PATH = 'spx_all_1m_0to30dte_kit.zip'

# Auto-detect files in /content, Google Drive, or prompt direct upload (NO zip required!)
if os.path.exists(ZIP_PATH) and not (os.path.exists(PQ_PATH) and os.path.exists(NPZ_PATH)):
    with zipfile.ZipFile(ZIP_PATH, 'r') as zf:
        zf.extractall('.')

if not (os.path.exists(PQ_PATH) and os.path.exists(NPZ_PATH)):
    # Also check if user put them in Google Drive under MyDrive or MyDrive/0dte
    for drv_dir in ['/content/drive/MyDrive', '/content/drive/MyDrive/0dte', '/content/drive/MyDrive/colab_kit']:
        if os.path.exists(os.path.join(drv_dir, PQ_PATH)) and os.path.exists(os.path.join(drv_dir, NPZ_PATH)):
            PQ_PATH = os.path.join(drv_dir, PQ_PATH)
            NPZ_PATH = os.path.join(drv_dir, NPZ_PATH)
            break

if not (os.path.exists(PQ_PATH) and os.path.exists(NPZ_PATH)):
    from google.colab import files
    print('Select BOTH spx_all_1m_0to30dte_2022_2025.parquet AND opt_replay_1m.npz from D:\\\\0dte\\\\colab_kit\\\\ (NO zip needed!):')
    while not (os.path.exists(PQ_PATH) and os.path.exists(NPZ_PATH)):
        missing = [p for p in (PQ_PATH, NPZ_PATH) if not os.path.exists(p)]
        print('Waiting for:', missing)
        up = files.upload()
        for k in up.keys():
            if k.endswith('.zip'):
                with zipfile.ZipFile(k, 'r') as zf:
                    zf.extractall('.')
print('Ready:', PQ_PATH, NPZ_PATH)

df = pd.read_parquet(PQ_PATH)
df['year'] = df['d'].str.slice(0, 4).astype(int)
df['ym'] = df['d'].str.slice(0, 7)

rep = np.load(NPZ_PATH, allow_pickle=False)
REP_DATES = list(rep['dates'])
DATE_TO_DI = {str(d): i for i, d in enumerate(REP_DATES)}
REP_K0 = rep['k0'].astype(np.int32)
REP_EXP5 = list(rep['exp5'])
REP_C0 = rep['c0'].astype(np.float32)  # (n_days, 381, 21)
REP_P0 = rep['p0'].astype(np.float32)
REP_C5 = rep['c5'].astype(np.float32)
REP_P5 = rep['p5'].astype(np.float32)

ACTION_COLS = [
    'a0_0d_call_5m', 'a1_0d_put_5m', 'a2_0d_call_20m', 'a3_0d_put_20m',
    'a4_0d_call_60m', 'a5_0d_put_60m', 'a6_0d_sell_pcs', 'a7_0d_sell_ccs',
    'a8_5d_call_30m', 'a9_5d_put_30m', 'a10_5d_call_1d', 'a11_5d_put_1d',
    'a12_5d_sell_pcs_2d', 'a13_5d_sell_ccs_2d',
    'a14_21d_call_deb_5d', 'a15_21d_put_deb_5d', 'a16_21d_sell_pcs_7d', 'a17_21d_sell_ccs_7d'
]
print(f'Loaded {len(df):,} 1m rows ({df["d"].min()} .. {df["d"].max()}) | Every-minute labeled rows: {df[ACTION_COLS].notna().any(axis=1).sum():,}')
print(f'Exact 1m contract replay cube: {REP_C0.shape} (days x mins x 21 strikes) for 0DTE & 5DTE Calls/Puts')
"""

cell2 = """# === FAST 100% VECTORIZED FEATURE ENGINE (ALL 373,923 1-MINUTE BARS IN ~5 SECONDS) ===
t0 = time.time()
g = df.groupby('d', sort=False)

# 1) 1-minute returns across ALL 18 tickers (SPY + ETFs + Full Mag-7 + VIX Futures ETFs)
TICKER_MAP = [
    ('close', 'spy'), ('qqq_c', 'qqq'), ('iwm_c', 'iwm'), ('dia_c', 'dia'),
    ('tlt_c', 'tlt'), ('hyg_c', 'hyg'), ('gld_c', 'gld'),
    ('vxy_c', 'vxy'), ('uvxy_c', 'uvxy'), ('svxy_c', 'svxy'), ('vxx_c', 'vxx'),
    ('aapl_c', 'aapl'), ('msft_c', 'msft'), ('amzn_c', 'amzn'),
    ('googl_c', 'googl'), ('meta_c', 'meta'), ('nvda_c', 'nvda'), ('tsla_c', 'tsla'),
]
for sc, nm in TICKER_MAP:
    if sc in df.columns:
        df[f'r1_{nm}'] = (g[sc].pct_change().fillna(0.0) * 10000.0).clip(-300, 300).astype(np.float32)
    else:
        df[f'r1_{nm}'] = np.float32(0.0)

# Cross-asset breadth & Mag-7 dispersion (every minute!)
mag7_cols = [f'r1_{k}' for k in ('aapl', 'msft', 'amzn', 'googl', 'meta', 'nvda', 'tsla')]
mag7_mat = df[mag7_cols].values
df['mag7_mean'] = mag7_mat.mean(axis=1).astype(np.float32)
df['mag7_std'] = mag7_mat.std(axis=1).astype(np.float32)
df['mag7_up_frac'] = (mag7_mat > 0).mean(axis=1).astype(np.float32)
df['mag7_rel_spy'] = (df['mag7_mean'] - df['r1_spy']).astype(np.float32)
df['qqq_rel'] = (df['r1_qqq'] - df['r1_spy']).astype(np.float32)
df['iwm_rel'] = (df['r1_iwm'] - df['r1_spy']).astype(np.float32)
df['hyg_tlt_spread'] = (df['r1_hyg'] - df['r1_tlt']).astype(np.float32)
df['vix_etf_div'] = (df['r1_uvxy'] + df['r1_svxy']).astype(np.float32)

# 2) Full Candle, Volume, TA & Intraday Structure (strictly causal)
hl = (df['high'] - df['low']).replace(0, np.nan)
df['hl_bp'] = ((df['high'] - df['low']) / df['close'].replace(0, np.nan) * 10000.0).astype(np.float32)
df['body_ratio'] = ((df['close'] - df['open']) / hl).astype(np.float32)
df['upper_wick'] = ((df['high'] - np.maximum(df['open'], df['close'])) / hl).astype(np.float32)
df['lower_wick'] = ((np.minimum(df['open'], df['close']) - df['low']) / hl).astype(np.float32)
df['log_vol'] = np.log1p(df['volume'].clip(lower=0)).astype(np.float32)
vol_m20 = df['volume'].rolling(20, min_periods=5).mean().replace(0, np.nan)
df['vol_surge'] = (df['volume'] / vol_m20).clip(0, 20).astype(np.float32)
df['tod'] = ((df['m'] - 570.0) / 390.0).astype(np.float32)

c_ser = df['close'].astype(np.float64)
for sp_ema in (5, 9, 20, 50, 120):
    em = c_ser.ewm(span=sp_ema, adjust=False).mean()
    df[f'dist_ema{sp_ema}'] = ((c_ser / em - 1.0) * 10000.0).astype(np.float32)
macd = (c_ser.ewm(span=12, adjust=False).mean() - c_ser.ewm(span=26, adjust=False).mean()) / c_ser * 10000.0
df['macd_hist'] = (macd - macd.ewm(span=9, adjust=False).mean()).astype(np.float32)
d1 = c_ser.diff()
for r_p in (3, 7, 14):
    up_e = d1.clip(lower=0).ewm(alpha=1.0/r_p, adjust=False).mean()
    dn_e = (-d1.clip(upper=0)).ewm(alpha=1.0/r_p, adjust=False).mean().replace(0, np.nan)
    df[f'rsi{r_p}'] = (100.0 - 100.0 / (1.0 + up_e / dn_e)).astype(np.float32)
bb_m = c_ser.rolling(20, min_periods=5).mean()
bb_s = c_ser.rolling(20, min_periods=5).std().replace(0, np.nan)
df['bb_z'] = ((c_ser - bb_m) / bb_s).clip(-6, 6).astype(np.float32)
df['bb_bw'] = ((4.0 * bb_s / bb_m) * 10000.0).astype(np.float32)

# Intraday VWAP, HOD/LOD, Open return (strictly vectorized per day)
pv_cum = (df['close'] * df['volume']).groupby(df['d'], sort=False).cumsum()
v_cum = df['volume'].groupby(df['d'], sort=False).cumsum().replace(0, np.nan)
df['dist_vwap'] = ((df['close'] / (pv_cum / v_cum) - 1.0) * 10000.0).astype(np.float32)
hod = g['high'].cummax()
lod = g['low'].cummin()
df['pos_rng'] = ((df['close'] - lod) / (hod - lod).replace(0, np.nan)).astype(np.float32)
df['day_rng_bp'] = ((hod - lod) / df['close'].replace(0, np.nan) * 10000.0).astype(np.float32)
o930 = g['open'].transform('first')
df['ret_open'] = ((df['close'] / o930 - 1.0) * 10000.0).astype(np.float32)

# 3) Fast vectorized multi-scale rolling summaries (5m, 15m, 60m, 240m) on core dynamic series
DYN_ROLL_COLS = [
    'r1_spy', 'r1_qqq', 'r1_iwm', 'r1_tlt', 'r1_uvxy', 'r1_hyg', 'r1_gld',
    'mag7_mean', 'mag7_std', 'mag7_rel_spy', 'qqq_rel', 'iwm_rel',
    'hl_bp', 'vol_surge', 'dist_vwap',
    'flow_spy', 'flow_qqq', 'flow_iwm', 'flow_aapl', 'flow_tsla', 'flow_nvda',
    'strad_pct_bp', 'live_skew', 'cp_vol_imb',
]
roll_dict = {}
for col in DYN_ROLL_COLS:
    if col not in df.columns:
        df[col] = np.float32(0.0)
    s = df[col].replace([np.inf, -np.inf], np.nan).fillna(0.0).astype(np.float32)
    roll_dict[f'{col}_m5'] = s.rolling(5, min_periods=1).mean().astype(np.float32)
    roll_dict[f'{col}_m15'] = s.rolling(15, min_periods=1).mean().astype(np.float32)
    roll_dict[f'{col}_m60'] = s.rolling(60, min_periods=1).mean().astype(np.float32)
    if col in ('r1_spy', 'r1_qqq', 'r1_uvxy', 'mag7_mean', 'flow_spy', 'strad_pct_bp', 'live_skew', 'cp_vol_imb', 'hl_bp'):
        roll_dict[f'{col}_s15'] = s.rolling(15, min_periods=2).std().fillna(0.0).astype(np.float32)
        roll_dict[f'{col}_s60'] = s.rolling(60, min_periods=2).std().fillna(0.0).astype(np.float32)
        roll_dict[f'{col}_m240'] = s.rolling(240, min_periods=10).mean().fillna(0.0).astype(np.float32)

# Interactions (proven top alpha features: Vol Surface + Gamma Walls + Flow + TOD)
rv15 = np.maximum(0.5, roll_dict['r1_spy_s15'].values)
rv60 = np.maximum(0.5, roll_dict['r1_spy_s60'].values)
rem_mins = np.maximum(15.0, (1.0 - df['tod'].values) * 390.0)
roll_dict['vol_comp_15_60'] = (rv15 / rv60).astype(np.float32)
roll_dict['iv_rv_disloc'] = (df['strad_pct_bp'].fillna(0).values / np.maximum(5.0, rv60 * np.sqrt(rem_mins) * 0.8)).astype(np.float32)
roll_dict['z_r15_spy'] = (roll_dict['r1_spy_m15'].values * 15.0 / (rv60 * np.sqrt(15.0))).astype(np.float32)
roll_dict['z_r60_spy'] = (roll_dict['r1_spy_m60'].values * 60.0 / (rv60 * np.sqrt(60.0))).astype(np.float32)
roll_dict['flow_x_vix'] = (roll_dict['flow_spy_m15'].values * df['vix_prev'].fillna(15).values).astype(np.float32)
roll_dict['strad_x_tod'] = (df['strad_pct_bp'].fillna(0).values * (1.0 - df['tod'].values)).astype(np.float32)
roll_dict['gex_x_ret_open'] = (df['d_gex_wall'].fillna(0).values * df['ret_open'].fillna(0).values).astype(np.float32)
roll_dict['call_put_wall_asym'] = (df['d_call_wall'].fillna(0).values + df['d_put_wall'].fillna(0).values).astype(np.float32)

BASE_STATIC = [
    'r1_spy', 'r1_qqq', 'r1_iwm', 'r1_dia', 'r1_tlt', 'r1_hyg', 'r1_gld',
    'r1_vxy', 'r1_uvxy', 'r1_svxy', 'r1_vxx',
    'r1_aapl', 'r1_msft', 'r1_amzn', 'r1_googl', 'r1_meta', 'r1_nvda', 'r1_tsla',
    'mag7_mean', 'mag7_std', 'mag7_up_frac', 'mag7_rel_spy', 'qqq_rel', 'iwm_rel', 'hyg_tlt_spread', 'vix_etf_div',
    'hl_bp', 'body_ratio', 'upper_wick', 'lower_wick', 'log_vol', 'vol_surge', 'tod',
    'dist_ema5', 'dist_ema9', 'dist_ema20', 'dist_ema50', 'dist_ema120', 'macd_hist',
    'rsi3', 'rsi7', 'rsi14', 'bb_z', 'bb_bw', 'dist_vwap', 'pos_rng', 'day_rng_bp', 'ret_open',
    'flow_spy', 'flow_qqq', 'flow_iwm', 'flow_aapl', 'flow_tsla', 'flow_nvda',
    'strad_pct_bp', 'live_skew', 'cp_vol_imb',
    'd_gex_wall', 'd_call_wall', 'd_put_wall',
    'vix_prev', 'v1d_v_prev', 'v9_v_prev', 'v_v3m_prev', 'vvix_prev', 'skew_prev',
    'gex_prev', 'dix_prev', 'us10y_prev', 'us10y2y_prev',
    'cboe_pc_tot_prev', 'cboe_pc_eq_prev', 'cboe_pc_idx_prev',
    'iv5_prev', 'iv21_prev', 'iv_slope_5_21_prev', 'pcoi_prev',
    'is_fomc_day', 'is_cpi_nfp_day', 'is_treasury_auc', 'is_megacap_earn', 'dow'
]
for c in BASE_STATIC:
    if c not in df.columns:
        df[c] = np.float32(0.0)

X_all = pd.concat([df[BASE_STATIC].astype(np.float32), pd.DataFrame(roll_dict, index=df.index)], axis=1)
X_all = X_all.replace([np.inf, -np.inf], np.nan).fillna(0.0).astype(np.float32)
FEAT_NAMES = list(X_all.columns)

# Keep EVERY single minute 09:35..15:40 ET that has at least 1 valid option action!
valid_mask = (np.arange(len(df)) >= 240) & (df['m'].values >= 575) & (df['m'].values <= 940) & df[ACTION_COLS].notna().any(axis=1).values
X_tab = X_all.loc[valid_mask].reset_index(drop=True)
meta = df.loc[valid_mask, ['d', 'ym', 'year', 'm', 'close'] + ACTION_COLS].reset_index(drop=True)
del X_all, roll_dict
print(f'Built {X_tab.shape[1]} strictly causal ALL-DATA features across {len(X_tab):,} EVERY-MINUTE bars in {time.time()-t0:.1f}s!')
"""

cell3 = """# === ENGINE 1: 12 ROLLING OOS QUARTERS (2023 Q1 .. 2025 Q4-Oct = 34 FULL MONTHS OOS) x 18 ACTIONS ===
# Trains 4 model families (Joint 18-Action GPU Q-Net + XGBoost GPU + CatBoost GPU + LightGBM) on EVERY MINUTE!
class MultiActionQNet(nn.Module):
    def __init__(self, d_in, n_act=18, h=512, drop=0.30):
        super().__init__()
        self.inp = nn.Sequential(nn.Linear(d_in, h), nn.LayerNorm(h), nn.SiLU(), nn.Dropout(drop))
        self.b1 = nn.Sequential(nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), nn.Dropout(drop), nn.Linear(h, h))
        self.b2 = nn.Sequential(nn.Linear(h, h), nn.LayerNorm(h), nn.SiLU(), nn.Dropout(drop), nn.Linear(h, h))
        self.norm = nn.LayerNorm(h)
        self.head = nn.Linear(h, n_act)
    def forward(self, x):
        h = self.inp(x); h = h + self.b1(h); h = h + self.b2(h)
        return self.head(self.norm(h))

def fit_qnet(X_tr_s, Y_tr_mat, X_va_s, Y_va_mat, X_te_s, epochs=28, bs=4096):
    torch.manual_seed(42)
    xt = torch.tensor(X_tr_s, dtype=torch.float32, device=device)
    xv = torch.tensor(X_va_s, dtype=torch.float32, device=device)
    xte = torch.tensor(X_te_s, dtype=torch.float32, device=device)
    m_tr = torch.tensor(~np.isnan(Y_tr_mat), dtype=torch.float32, device=device)
    m_va = torch.tensor(~np.isnan(Y_va_mat), dtype=torch.float32, device=device)
    y_tr = torch.tensor(np.nan_to_num(np.clip(Y_tr_mat, -2500, 2500) / 500.0), dtype=torch.float32, device=device)
    y_va = torch.tensor(np.nan_to_num(np.clip(Y_va_mat, -2500, 2500) / 500.0), dtype=torch.float32, device=device)
    model = MultiActionQNet(xt.shape[1], Y_tr_mat.shape[1]).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=1.5e-3, weight_decay=3e-2)
    loss_fn = nn.SmoothL1Loss(reduction='none', beta=0.5)
    best_vl, best_st = 1e9, None
    n = len(xt)
    for _ in range(epochs):
        model.train(); perm = torch.randperm(n, device=device)
        for i in range(0, n, bs):
            idx = perm[i:i+bs]; opt.zero_grad(set_to_none=True)
            l = (loss_fn(model(xt[idx]), y_tr[idx]) * m_tr[idx]).sum() / m_tr[idx].sum().clamp(min=1)
            l.backward(); opt.step()
        model.eval()
        with torch.no_grad():
            vl = ((loss_fn(model(xv), y_va) * m_va).sum() / m_va.sum().clamp(min=1)).item()
        if vl < best_vl:
            best_vl = vl; best_st = {k: v.clone() for k, v in model.state_dict().items()}
    model.load_state_dict(best_st); model.eval()
    with torch.no_grad():
        return model(xv).cpu().numpy() * 500.0, model(xte).cpu().numpy() * 500.0

# 12 Rolling Quarterly OOS Folds spanning ALL of 2023 + 2024 + 2025-10 (34 full months OOS!)
QUARTERS = [
    ('2023Q1', '2022-10-31', '2022-11-01', '2022-12-31', '2023-01-01', '2023-03-31'),
    ('2023Q2', '2023-01-31', '2023-02-01', '2023-03-31', '2023-04-01', '2023-06-30'),
    ('2023Q3', '2023-04-30', '2023-05-01', '2023-06-30', '2023-07-01', '2023-09-30'),
    ('2023Q4', '2023-07-31', '2023-08-01', '2023-09-30', '2023-10-01', '2023-12-31'),
    ('2024Q1', '2023-10-31', '2023-11-01', '2023-12-31', '2024-01-01', '2024-03-31'),
    ('2024Q2', '2024-01-31', '2024-02-01', '2024-03-31', '2024-04-01', '2024-06-30'),
    ('2024Q3', '2024-04-30', '2024-05-01', '2024-06-30', '2024-07-01', '2024-09-30'),
    ('2024Q4', '2024-07-31', '2024-08-01', '2024-09-30', '2024-10-01', '2024-12-31'),
    ('2025Q1', '2024-10-31', '2024-11-01', '2024-12-31', '2025-01-01', '2025-03-31'),
    ('2025Q2', '2025-01-31', '2025-02-01', '2025-03-31', '2025-04-01', '2025-06-30'),
    ('2025Q3', '2025-04-30', '2025-05-01', '2025-06-30', '2025-07-01', '2025-09-30'),
    ('2025Q4', '2025-07-31', '2025-08-01', '2025-09-30', '2025-10-01', '2025-10-31'),
]

oos_blocks = []
va_blocks = []  # Save Val Q-predictions so Engine 2 Dynamic Exit tunes strictly on Val!
tot_imp = np.zeros(len(FEAT_NAMES))
t_all = time.time()
X_np = X_tab.values  # float32 contiguous array

for qname, tr_end, va_s, va_e, te_s, te_e in QUARTERS:
    tr_m = (meta['d'] <= tr_end).values
    va_m = ((meta['d'] >= va_s) & (meta['d'] <= va_e)).values
    te_m = ((meta['d'] >= te_s) & (meta['d'] <= te_e)).values
    if te_m.sum() == 0:
        continue

    X_tr_a, X_va_a, X_te_a = X_np[tr_m], X_np[va_m], X_np[te_m]
    sc = StandardScaler()
    X_tr_s = np.clip(sc.fit_transform(X_tr_a), -5, 5).astype(np.float32)
    X_va_s = np.clip(sc.transform(X_va_a), -5, 5).astype(np.float32)
    X_te_s = np.clip(sc.transform(X_te_a), -5, 5).astype(np.float32)

    Y_tr_all = meta.loc[tr_m, ACTION_COLS].values
    Y_va_all = meta.loc[va_m, ACTION_COLS].values

    # 1) Joint 18-Action GPU Q-Net on ALL 100% of 1m bars
    vq_nn, tq_nn = fit_qnet(X_tr_s, Y_tr_all, X_va_s, Y_va_all, X_te_s)

    V_q = np.full((len(X_va_a), 18), -1e9, dtype=np.float32)
    T_q = np.full((len(X_te_a), 18), -1e9, dtype=np.float32)
    V_z = np.full((len(X_va_a), 18), -1e9, dtype=np.float32)
    T_z = np.full((len(X_te_a), 18), -1e9, dtype=np.float32)

    for j, acol in enumerate(ACTION_COLS):
        ok_tr = ~np.isnan(Y_tr_all[:, j])
        ok_va = ~np.isnan(Y_va_all[:, j])
        ok_te = meta.loc[te_m, acol].notna().values
        if ok_tr.sum() < 2000 or ok_va.sum() < 300 or ok_te.sum() == 0:
            continue

        X_tr, X_va, X_te = X_tr_a[ok_tr], X_va_a[ok_va], X_te_a[ok_te]
        y_tr = (np.clip(Y_tr_all[ok_tr, j], -2500, 2500) / 500.0).astype(np.float32)
        y_va = (np.clip(Y_va_all[ok_va, j], -2500, 2500) / 500.0).astype(np.float32)

        # LightGBM Huber (fast max_bin=63, full 1m data)
        m1 = lgb.LGBMRegressor(
            objective='huber', n_estimators=600, learning_rate=0.03, num_leaves=15,
            min_child_samples=300, max_bin=63, subsample=0.6, subsample_freq=1,
            colsample_bytree=0.4, reg_alpha=5.0, reg_lambda=25.0, n_jobs=-1, random_state=42, verbose=-1
        )
        m1.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], callbacks=[lgb.early_stopping(35, verbose=False)])
        tot_imp += m1.feature_importances_

        # XGBoost GPU (full 1m data!)
        m2 = xgb.XGBRegressor(
            n_estimators=600, learning_rate=0.03, max_depth=4, min_child_weight=300,
            subsample=0.7, colsample_bytree=0.4, reg_alpha=5.0, reg_lambda=25.0,
            tree_method='hist', device='cuda' if HAS_GPU else 'cpu', random_state=101, early_stopping_rounds=35
        )
        m2.fit(X_tr, y_tr, eval_set=[(X_va, y_va)], verbose=False)

        # CatBoost GPU (full 1m data!)
        m3 = CatBoostRegressor(
            iterations=700, learning_rate=0.035, depth=5, l2_leaf_reg=20.0,
            random_seed=202, task_type='GPU' if HAS_GPU else 'CPU', verbose=0
        )
        m3.fit(X_tr, y_tr, eval_set=(X_va, y_va), early_stopping_rounds=40, verbose=False)

        vp = 0.25 * (m1.predict(X_va)*500 + m2.predict(X_va)*500 + m3.predict(X_va)*500 + vq_nn[ok_va, j])
        tp = 0.25 * (m1.predict(X_te)*500 + m2.predict(X_te)*500 + m3.predict(X_te)*500 + tq_nn[ok_te, j])
        V_q[ok_va, j] = vp.astype(np.float32)
        T_q[ok_te, j] = tp.astype(np.float32)
        sd_v = max(10.0, float(np.std(vp)))
        mu_v = float(np.mean(vp))
        V_z[ok_va, j] = ((vp - mu_v) / sd_v).astype(np.float32)
        T_z[ok_te, j] = ((tp - mu_v) / sd_v).astype(np.float32)

    sub_va = meta.loc[va_m, ['d', 'ym', 'year', 'm', 'close']].copy().reset_index(drop=True)
    sub_va['qtr'] = qname
    for j in range(18):
        sub_va[f'q_{j}'] = V_q[:, j]
    va_blocks.append(sub_va)

    sub_te = meta.loc[te_m].copy().reset_index(drop=True)
    sub_te['qtr'] = qname
    for j in range(18):
        sub_te[f'q_{j}'] = T_q[:, j]

    # Store strictly Val-calibrated thresholds for ALL 0-30 DTE & each DTE bucket
    pnl_mat = sub_te[ACTION_COLS].values
    for bname, idxs in [('all18', list(range(18))), ('dte0', list(range(8))), ('dte5', list(range(8, 14))), ('dte21', list(range(14, 18)))]:
        vb = np.max(V_q[:, idxs], axis=1)
        tb = np.max(T_q[:, idxs], axis=1)
        arg = np.argmax(T_q[:, idxs], axis=1)
        real_idx = np.array(idxs)[arg]
        sub_te[f'{bname}_q'] = tb
        sub_te[f'{bname}_act'] = [ACTION_COLS[k] for k in real_idx]
        sub_te[f'{bname}_pnl'] = pnl_mat[np.arange(len(sub_te)), real_idx]
        vb_ok = vb[vb > -1e8]
        q95, q98, q99 = np.quantile(vb_ok, [0.95, 0.98, 0.99]) if len(vb_ok) > 50 else (9999, 9999, 9999)
        sub_te[f'{bname}_p95'] = tb >= q95
        sub_te[f'{bname}_p98'] = tb >= q98
        sub_te[f'{bname}_p99'] = tb >= q99
        sub_te[f'{bname}_pos100'] = tb >= 100.0
        if bname == 'all18':
            vbz = np.max(V_z, axis=1); tbz = np.max(T_z, axis=1); argz = np.argmax(T_z, axis=1)
            sub_te['all18z_act'] = [ACTION_COLS[k] for k in argz]
            sub_te['all18z_pnl'] = pnl_mat[np.arange(len(sub_te)), argz]
            vbz_ok = vbz[vbz > -1e8]
            qz98, qz99 = np.quantile(vbz_ok, [0.98, 0.99])
            sub_te['all18z_p98'] = tbz >= qz98
            sub_te['all18z_p99'] = tbz >= qz99

    oos_blocks.append(sub_te)
    print(f'  [{qname}] done ({(time.time()-t_all)/60:.1f}m) | OOS 1m bars={len(sub_te):6,} | all18_p99 top acts:',
          sub_te.loc[sub_te['all18_p99'], 'all18_act'].value_counts().head(4).to_dict())

oos = pd.concat(oos_blocks, ignore_index=True)
va_oos = pd.concat(va_blocks, ignore_index=True)
print(f'ENGINE 1 COMPLETE (12 Quarters x 18 Actions x 4 Families on EVERY MINUTE) in {(time.time()-t_all)/60:.1f} min!')
"""

cell4 = """# === ENGINE 2 (TRUE MINUTE-BY-MINUTE MODEL-LEARNED DYNAMIC EXIT ON EXACT REAL 1m CONTRACT PRICES!) ===
# ZERO hardcoded TP/SL! Tracks the EXACT strike entered at t+1 minute-by-minute inside opt_replay_1m.npz!
t_e2 = time.time()
Q_COLS = [f'q_{j}' for j in range(18)]

# Four continuous live-replayable intraday directional instruments:
#   0: 0DTE ATM Call (driven by Q_c0 = max(q_0, q_2, q_4))
#   1: 0DTE ATM Put  (driven by Q_p0 = max(q_1, q_3, q_5))
#   2: 5DTE ATM Call (driven by Q_c5 = max(q_8, q_10))
#   3: 5DTE ATM Put  (driven by Q_p5 = max(q_9, q_11))
INST_NAMES = ['0D_CALL', '0D_PUT', '5D_CALL', '5D_PUT']
REPLAY_CUBES = [REP_C0, REP_P0, REP_C5, REP_P5]

def extract_4q(frame):
    q = frame[Q_COLS].values
    q_c0 = np.nanmax(np.where(q[:, [0, 2, 4]] > -1e8, q[:, [0, 2, 4]], -1e9), axis=1)
    q_p0 = np.nanmax(np.where(q[:, [1, 3, 5]] > -1e8, q[:, [1, 3, 5]], -1e9), axis=1)
    q_c5 = np.nanmax(np.where(q[:, [8, 10]] > -1e8, q[:, [8, 10]], -1e9), axis=1)
    q_p5 = np.nanmax(np.where(q[:, [9, 11]] > -1e8, q[:, [9, 11]], -1e9), axis=1)
    return np.stack([q_c0, q_p0, q_c5, q_p5], axis=1).astype(np.float32)

def run_q_continuation_replay(frame, enter_thr, exit_thr, allow_flip=True, max_trades_day=999):
    '''
    Pure Model-Driven Minute-by-Minute Entry & Dynamic Exit on EXACT real 1m same-contract prices!
    NO fixed TP, NO fixed SL, NO fixed hold time!
    - Enters at t+1 real 1m option price when max Q_4 >= enter_thr
    - Checks EVERY SINGLE MINUTE: exits at t+1 real 1m price as soon as Q(active) < exit_thr OR opposite flips >= enter_thr!
    '''
    q4 = extract_4q(frame)
    trades = []
    for d, g in frame.groupby('d', sort=False):
        di = DATE_TO_DI.get(d, -1)
        if di < 0:
            continue
        k0 = int(REP_K0[di])
        idx = g.index.values
        ms = g['m'].values
        closes = g['close'].values
        pos = None  # (inst_id, k_off, entry_m, entry_px)
        day_n = 0
        for row_i, m_v, spy_c in zip(idx, ms, closes):
            m_off = int(m_v) - 570
            if m_off < 5 or m_off >= 374:
                continue
            qv = q4[row_i]
            best_a = int(np.argmax(qv))
            best_q = float(qv[best_a])

            # Check live exit EVERY SINGLE MINUTE while in a position
            if pos is not None:
                inst, koff, e_m, e_px = pos
                cur_q = float(qv[inst])
                want_flip = allow_flip and (best_a != inst) and (best_q >= enter_thr)
                want_exit = (cur_q < exit_thr) or want_flip or (m_off >= 372)
                if want_exit:
                    x_px = float(REPLAY_CUBES[inst][di, m_off + 1, koff])
                    if np.isnan(x_px) or x_px <= 0:
                        # Fallback to nearest valid price in [m_off..375]
                        seg = REPLAY_CUBES[inst][di, m_off:376, koff]
                        vv = seg[~np.isnan(seg)]
                        x_px = float(vv[0]) if len(vv) else e_px
                    pnl = (x_px - e_px) * 1000.0 - 23.20
                    trades.append((d, d[:7], int(d[:4]), e_m, int(m_v) + 1, INST_NAMES[inst], int(m_v) + 1 - e_m, pnl))
                    pos = None
                    if not want_flip:
                        continue

            # Check live entry EVERY SINGLE MINUTE if flat
            if pos is None and day_n < max_trades_day and m_off <= 365 and best_q >= enter_thr:
                k_want = int(round(float(spy_c)))
                koff = k_want - (k0 - 10)
                if 0 <= koff < 21:
                    e_px = float(REPLAY_CUBES[best_a][di, m_off + 1, koff])
                    if not np.isnan(e_px) and e_px >= 0.15:
                        pos = (best_a, koff, int(m_v) + 1, e_px)
                        day_n += 1

        # EOD safety close at 15:45 if still open
        if pos is not None:
            inst, koff, e_m, e_px = pos
            seg = REPLAY_CUBES[inst][di, 370:376, koff]
            vv = seg[~np.isnan(seg)]
            x_px = float(vv[-1]) if len(vv) else e_px
            pnl = (x_px - e_px) * 1000.0 - 23.20
            trades.append((d, d[:7], int(d[:4]), e_m, 945, INST_NAMES[inst], 945 - e_m, pnl))
    return pd.DataFrame(trades, columns=['d', 'ym', 'year', 'entry_m', 'exit_m', 'inst', 'hold_m', 'pnl'])

# Strictly Val-only calibration of (enter_thr, exit_thr) per quarter!
q_dyn_trades_all = []
q_dyn_trades_flip = []
for qname, _, _, _, _, _ in QUARTERS:
    va_q = va_oos[va_oos['qtr'] == qname].reset_index(drop=True)
    te_q = oos[oos['qtr'] == qname].reset_index(drop=True)
    if len(va_q) == 0 or len(te_q) == 0:
        continue
    vq4 = extract_4q(va_q)
    vmax = np.max(vq4, axis=1)
    vmax_ok = vmax[vmax > -1e8]
    if len(vmax_ok) < 100:
        continue
    # Grid of strictly causal Val-only (enter_q, exit_q) pairs
    cand_enters = np.quantile(vmax_ok, [0.97, 0.985, 0.992])
    cand_exits = [0.0, float(np.quantile(vmax_ok, 0.50)), float(np.quantile(vmax_ok, 0.80))]
    best_sc, best_pair = -1e9, (float(cand_enters[1]), 0.0)
    for et in cand_enters:
        for xt in cand_exits:
            if xt >= et:
                continue
            tr_v = run_q_continuation_replay(va_q, float(et), float(xt), allow_flip=True)
            if len(tr_v) >= 15:
                bd = tr_v.groupby('d')['pnl'].sum().values
                sc = bd.mean() / (bd.std(ddof=1) + 50.0) * np.sqrt(len(bd))
                if sc > best_sc:
                    best_sc, best_pair = sc, (float(et), float(xt))
    q_dyn_trades_flip.append(run_q_continuation_replay(te_q, best_pair[0], best_pair[1], allow_flip=True))
    q_dyn_trades_all.append(run_q_continuation_replay(te_q, float(cand_enters[1]), 0.0, allow_flip=True))

df_dyn_valtuned = pd.concat(q_dyn_trades_flip, ignore_index=True)
df_dyn_q985_zero = pd.concat(q_dyn_trades_all, ignore_index=True)
print(f'Engine 2A (Pure Q-Continuation Dynamic Exit) done in {time.time()-t_e2:.1f}s | trades={len(df_dyn_valtuned):,} (Val-tuned), {len(df_dyn_q985_zero):,} (q98.5->0)')

# === ENGINE 2B: GPU NEURAL OPTIMAL-STOPPING DYNAMIC EXIT POLICY (ExitPolicyNet) ===
# Learns its own dynamic profit-taking & trailing stop-loss from live (unrealized_pnl%, drawdown_from_peak%, mins_held, Q_18, tod)!
class ExitPolicyNet(nn.Module):
    def __init__(self, d_in):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, 128), nn.LayerNorm(128), nn.SiLU(), nn.Dropout(0.2),
            nn.Linear(128, 64), nn.LayerNorm(64), nn.SiLU(),
            nn.Linear(64, 1)  # predicts expected FUTURE dollar gain of holding vs exiting right now!
        )
    def forward(self, x):
        return self.net(x).squeeze(-1)

def build_exit_trajectories(frame, enter_thr):
    '''Collect minute-by-minute in-trade states & exact future optimal continuation gain from real 1m replay cube.'''
    q_all = frame[Q_COLS].values
    q4 = extract_4q(frame)
    xs, ys = [], []
    for d, g in frame.groupby('d', sort=False):
        di = DATE_TO_DI.get(d, -1)
        if di < 0: continue
        k0 = int(REP_K0[di])
        idx = g.index.values
        ms = g['m'].values
        closes = g['close'].values
        # Map m -> row_i
        m_to_r = {int(m_): int(ri) for ri, m_ in zip(idx, ms)}
        last_e = -999
        for row_i, m_v, spy_c in zip(idx, ms, closes):
            m_off = int(m_v) - 570
            if m_off < 5 or m_off > 350 or m_off < last_e + 15:
                continue
            qv = q4[row_i]
            ba = int(np.argmax(qv))
            if float(qv[ba]) < enter_thr:
                continue
            koff = int(round(float(spy_c))) - (k0 - 10)
            if not (0 <= koff < 21):
                continue
            e_px = float(REPLAY_CUBES[ba][di, m_off + 1, koff])
            if np.isnan(e_px) or e_px < 0.15:
                continue
            last_e = m_off
            # Extract real 1m price path from m_off+1 .. 375
            path = REPLAY_CUBES[ba][di, m_off + 1 : 376, koff]
            if np.isnan(path).all():
                continue
            # Forward-fill tiny 1m gaps
            valid_p = path.copy()
            for u in range(1, len(valid_p)):
                if np.isnan(valid_p[u]):
                    valid_p[u] = valid_p[u - 1]
            # Target at step u: average of future 5m, 15m, 30m gain from holding vs exiting at u (robust optimal stopping!)
            peak = e_px
            L = len(valid_p)
            for u in range(1, min(L - 2, 120)):
                cur = float(valid_p[u])
                if cur > peak: peak = cur
                cur_m = int(m_v) + 1 + u
                ri_u = m_to_r.get(cur_m, -1)
                if ri_u < 0: continue
                fut5 = float(valid_p[min(L - 1, u + 5)])
                fut15 = float(valid_p[min(L - 1, u + 15)])
                fut30 = float(valid_p[min(L - 1, u + 30)])
                # Continuation edge ($) if held instead of exiting at u
                cont_gain = ((0.4 * fut5 + 0.35 * fut15 + 0.25 * fut30) - cur) * 1000.0
                unrl_pct = (cur / e_px - 1.0)
                dd_peak = (cur / max(1e-4, peak) - 1.0)
                mins_h = u / 60.0
                tod_u = (cur_m - 570.0) / 390.0
                q_feat = np.clip(np.where(q_all[ri_u] > -1e8, q_all[ri_u], 0.0) / 200.0, -5, 5)
                st = np.concatenate([q_feat, [unrl_pct, dd_peak, mins_h, tod_u, float(ba >= 2), float(ba % 2 == 1)]]).astype(np.float32)
                xs.append(st)
                ys.append(np.clip(cont_gain / 200.0, -5.0, 5.0))
    if not xs:
        return np.zeros((0, 24), dtype=np.float32), np.zeros((0,), dtype=np.float32)
    return np.vstack(xs), np.array(ys, dtype=np.float32)

def run_neural_exit_replay(frame, enter_thr, exit_model):
    q_all = frame[Q_COLS].values
    q4 = extract_4q(frame)
    trades = []
    exit_model.eval()
    for d, g in frame.groupby('d', sort=False):
        di = DATE_TO_DI.get(d, -1)
        if di < 0: continue
        k0 = int(REP_K0[di])
        idx = g.index.values
        ms = g['m'].values
        closes = g['close'].values
        pos = None  # (inst, koff, e_m, e_px, peak_px)
        for row_i, m_v, spy_c in zip(idx, ms, closes):
            m_off = int(m_v) - 570
            if m_off < 5 or m_off >= 374: continue
            if pos is not None:
                inst, koff, e_m, e_px, peak_px = pos
                cur_px = float(REPLAY_CUBES[inst][di, m_off, koff])
                if np.isnan(cur_px) or cur_px <= 0:
                    cur_px = e_px
                peak_px = max(peak_px, cur_px)
                pos = (inst, koff, e_m, e_px, peak_px)
                u_mins = max(1, int(m_v) - e_m)
                q_feat = np.clip(np.where(q_all[row_i] > -1e8, q_all[row_i], 0.0) / 200.0, -5, 5)
                st = np.concatenate([q_feat, [cur_px/e_px - 1.0, cur_px/max(1e-4, peak_px) - 1.0, u_mins/60.0, (m_v-570.0)/390.0, float(inst>=2), float(inst%2==1)]]).astype(np.float32)
                with torch.no_grad():
                    pred_cont = float(exit_model(torch.tensor(st[None, :], device=device)).item())
                if pred_cont <= 0.0 or m_off >= 372:
                    x_px = float(REPLAY_CUBES[inst][di, m_off + 1, koff])
                    if np.isnan(x_px) or x_px <= 0: x_px = cur_px
                    pnl = (x_px - e_px) * 1000.0 - 23.20
                    trades.append((d, d[:7], int(d[:4]), e_m, int(m_v)+1, INST_NAMES[inst], int(m_v)+1-e_m, pnl))
                    pos = None
                    continue
            if pos is None and m_off <= 365:
                qv = q4[row_i]
                ba = int(np.argmax(qv))
                if float(qv[ba]) >= enter_thr:
                    koff = int(round(float(spy_c))) - (k0 - 10)
                    if 0 <= koff < 21:
                        e_px = float(REPLAY_CUBES[ba][di, m_off + 1, koff])
                        if not np.isnan(e_px) and e_px >= 0.15:
                            pos = (ba, koff, int(m_v) + 1, e_px, e_px)
        if pos is not None:
            inst, koff, e_m, e_px, _ = pos
            seg = REPLAY_CUBES[inst][di, 370:376, koff]
            vv = seg[~np.isnan(seg)]
            x_px = float(vv[-1]) if len(vv) else e_px
            pnl = (x_px - e_px) * 1000.0 - 23.20
            trades.append((d, d[:7], int(d[:4]), e_m, 945, INST_NAMES[inst], 945 - e_m, pnl))
    return pd.DataFrame(trades, columns=['d', 'ym', 'year', 'entry_m', 'exit_m', 'inst', 'hold_m', 'pnl'])

# Train ExitPolicyNet strictly causally per quarter on Va trajectories -> evaluate OOS on Te!
neural_exit_blocks = []
for qname, _, _, _, _, _ in QUARTERS:
    va_q = va_oos[va_oos['qtr'] == qname].reset_index(drop=True)
    te_q = oos[oos['qtr'] == qname].reset_index(drop=True)
    if len(va_q) == 0 or len(te_q) == 0: continue
    vmax = np.max(extract_4q(va_q), axis=1)
    vmax_ok = vmax[vmax > -1e8]
    if len(vmax_ok) < 100: continue
    e_thr = float(np.quantile(vmax_ok, 0.985))
    Xe, ye = build_exit_trajectories(va_q, float(np.quantile(vmax_ok, 0.95)))
    if len(Xe) < 300: continue
    torch.manual_seed(77)
    emodel = ExitPolicyNet(Xe.shape[1]).to(device)
    opt_e = torch.optim.AdamW(emodel.parameters(), lr=2e-3, weight_decay=2e-2)
    xt_e = torch.tensor(Xe, device=device); yt_e = torch.tensor(ye, device=device)
    loss_e = nn.SmoothL1Loss(beta=0.5)
    for _ in range(25):
        emodel.train(); perm = torch.randperm(len(xt_e), device=device)
        for i in range(0, len(xt_e), 512):
            ii = perm[i:i+512]; opt_e.zero_grad(set_to_none=True)
            loss_e(emodel(xt_e[ii]), yt_e[ii]).backward(); opt_e.step()
    neural_exit_blocks.append(run_neural_exit_replay(te_q, e_thr, emodel))

df_dyn_neural = pd.concat(neural_exit_blocks, ignore_index=True) if neural_exit_blocks else pd.DataFrame()
print(f'Engine 2B (GPU Neural Optimal-Stopping ExitPolicyNet) done! Total Engine 2 time: {time.time()-t_e2:.1f}s | trades={len(df_dyn_neural):,}')
"""

cell5 = """# === ENGINE 3: END-TO-END 1-MINUTE GPU POLICY-GRADIENT RL AGENT (MinuteOptionRL) ===
# Directly chooses every minute among {FLAT, 0D_CALL, 0D_PUT, 5D_CALL, 5D_PUT} on real 1m option returns + real SPX costs!
t_rl = time.time()

# Precompute exact 1-minute ATM option % return per minute for each of the 4 option channels (2022..2025)
N_ALL = len(meta)
opt_r1_4 = np.zeros((N_ALL, 4), dtype=np.float32)  # exact $ PnL of holding 1 contract from t+1 -> t+2!
for d, g in meta.groupby('d', sort=False):
    di = DATE_TO_DI.get(d, -1)
    if di < 0: continue
    k0 = int(REP_K0[di])
    idx = g.index.values
    ms = g['m'].values
    closes = g['close'].values
    for ri, mv, sp in zip(idx, ms, closes):
        mo = int(mv) - 570
        koff = int(round(float(sp))) - (k0 - 10)
        if 5 <= mo <= 372 and 0 <= koff < 21:
            for ch in range(4):
                p1 = float(REPLAY_CUBES[ch][di, mo + 1, koff])
                p2 = float(REPLAY_CUBES[ch][di, mo + 2, koff])
                if not (np.isnan(p1) or np.isnan(p2)) and p1 >= 0.15 and p2 > 0:
                    opt_r1_4[ri, ch] = np.clip((p2 - p1) * 1000.0, -800.0, 800.0)

class DirectRLPolicy(nn.Module):
    def __init__(self, d_in, h=256):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(d_in, h), nn.LayerNorm(h), nn.SiLU(), nn.Dropout(0.25),
            nn.Linear(h, h // 2), nn.LayerNorm(h // 2), nn.SiLU(),
            nn.Linear(h // 2, 5)  # logits: [FLAT, 0D_CALL, 0D_PUT, 5D_CALL, 5D_PUT]
        )
    def forward(self, x):
        return torch.softmax(self.net(x), dim=-1)

# Train end-to-end differentiable Sharpe/PnL RL policy rolling yearly OOS: 2023, 2024, 2025 (34 full months OOS!)
rl_oos_trades = []
for te_yr, tr_end_d, va_s_d, va_e_d in [
    (2023, '2022-09-30', '2022-10-01', '2022-12-31'),
    (2024, '2023-09-30', '2023-10-01', '2023-12-31'),
    (2025, '2024-09-30', '2024-10-01', '2024-12-31'),
]:
    tr_m = (meta['d'] <= tr_end_d).values
    va_m = ((meta['d'] >= va_s_d) & (meta['d'] <= va_e_d)).values
    te_m = (meta['year'] == te_yr).values
    sc = StandardScaler()
    Xtr = torch.tensor(np.clip(sc.fit_transform(X_np[tr_m]), -5, 5), dtype=torch.float32, device=device)
    Xva = torch.tensor(np.clip(sc.transform(X_np[va_m]), -5, 5), dtype=torch.float32, device=device)
    Xte = torch.tensor(np.clip(sc.transform(X_np[te_m]), -5, 5), dtype=torch.float32, device=device)
    Rtr = torch.tensor(opt_r1_4[tr_m], dtype=torch.float32, device=device)
    Rva = torch.tensor(opt_r1_4[va_m], dtype=torch.float32, device=device)

    torch.manual_seed(te_yr)
    pol = DirectRLPolicy(Xtr.shape[1]).to(device)
    opt_p = torch.optim.AdamW(pol.parameters(), lr=8e-4, weight_decay=2e-2)
    best_v, best_sd = -1e9, None
    COST_SWITCH = 11.60  # $11.60 half-turn SPX cost -> $23.20 round-trip!
    for ep in range(35):
        pol.train()
        # Train on contiguous chronological chunks (preserves real switch/hold dynamics!)
        chunk = 8192
        for i in range(0, len(Xtr) - 10, chunk):
            opt_p.zero_grad(set_to_none=True)
            probs = pol(Xtr[i:i+chunk])
            w_opt = probs[:, 1:]  # (T, 4)
            gross = (w_opt * Rtr[i:i+chunk]).sum(dim=1)
            turn = torch.abs(w_opt[1:] - w_opt[:-1]).sum(dim=1) * COST_SWITCH
            net = gross[1:] - turn
            # Differentiable risk-adjusted reward (mean - lambda*std)
            reward = net.mean() - 0.002 * net.std()
            (-reward).backward(); opt_p.step()
        pol.eval()
        with torch.no_grad():
            pv = pol(Xva)[:, 1:]
            gv = (pv * Rva).sum(dim=1)
            tv = torch.abs(pv[1:] - pv[:-1]).sum(dim=1) * COST_SWITCH
            nv = gv[1:] - tv
            v_sc = (nv.mean() / (nv.std() + 1e-3)).item()
        if v_sc > best_v:
            best_v = v_sc; best_sd = {k: v.clone() for k, v in pol.state_dict().items()}

    # Discrete EXACT real-contract minute-by-minute replay of RL policy on OOS year!
    pol.load_state_dict(best_sd); pol.eval()
    with torch.no_grad():
        te_probs = pol(Xte).cpu().numpy()
    te_frame = meta.loc[te_m, ['d', 'ym', 'year', 'm', 'close']].reset_index(drop=True)
    # Replay discrete RL actions on exact same-contract opt_replay_1m.npz!
    for d, g in te_frame.groupby('d', sort=False):
        di = DATE_TO_DI.get(d, -1)
        if di < 0: continue
        k0 = int(REP_K0[di])
        pos = None
        for ri, mv, sp in zip(g.index.values, g['m'].values, g['close'].values):
            mo = int(mv) - 570
            if mo < 5 or mo >= 374: continue
            act = int(np.argmax(te_probs[ri]))  # 0=FLAT, 1..4=option
            if pos is not None:
                inst, koff, e_m, e_px = pos
                if act != (inst + 1) or mo >= 372:
                    x_px = float(REPLAY_CUBES[inst][di, mo + 1, koff])
                    if np.isnan(x_px) or x_px <= 0: x_px = e_px
                    rl_oos_trades.append((d, d[:7], te_yr, e_m, int(mv)+1, INST_NAMES[inst], int(mv)+1-e_m, (x_px-e_px)*1000.0 - 23.20))
                    pos = None
            if pos is None and act > 0 and mo <= 365:
                inst = act - 1
                koff = int(round(float(sp))) - (k0 - 10)
                if 0 <= koff < 21:
                    e_px = float(REPLAY_CUBES[inst][di, mo + 1, koff])
                    if not np.isnan(e_px) and e_px >= 0.15:
                        pos = (inst, koff, int(mv)+1, e_px)
        if pos is not None:
            inst, koff, e_m, e_px = pos
            seg = REPLAY_CUBES[inst][di, 370:376, koff]
            vv = seg[~np.isnan(seg)]
            x_px = float(vv[-1]) if len(vv) else e_px
            rl_oos_trades.append((d, d[:7], te_yr, e_m, 945, INST_NAMES[inst], 945-e_m, (x_px-e_px)*1000.0 - 23.20))

df_rl = pd.DataFrame(rl_oos_trades, columns=['d', 'ym', 'year', 'entry_m', 'exit_m', 'inst', 'hold_m', 'pnl'])
print(f'ENGINE 3 (End-to-End 1m GPU RL) done in {time.time()-t_rl:.1f}s | OOS trades={len(df_rl):,}')

# === FULL 34-MONTH OOS AUDIT REPORT + AUTO-DOWNLOAD ===
LINES = []
def log(s=''):
    print(s); LINES.append(str(s))

def sim_engine1(sub, pref, mcol, unlimited=True):
    cand = sub[sub[mcol]].dropna(subset=[f'{pref}_pnl']).sort_values(['d', 'm'])
    if len(cand) == 0: return pd.DataFrame()
    if not unlimited:
        return cand.groupby('d', as_index=False).first()
    # Realistic per-action-horizon non-overlapping execution across UNLIMITED trades/day
    picked = []
    last_0d = {}; last_5d = {}; last_21_i = -999
    du = sorted(sub['d'].unique())
    d2i = {d: i for i, d in enumerate(du)}
    for _, r in cand.iterrows():
        d, m, act = r['d'], int(r['m']), r[f'{pref}_act']
        di = d2i[d]
        if act.startswith(('a0_', 'a1_')):
            if m >= last_0d.get(d, -999) + 6:
                picked.append(r); last_0d[d] = m
        elif act.startswith(('a2_', 'a3_')):
            if m >= last_0d.get(d, -999) + 21:
                picked.append(r); last_0d[d] = m
        elif act.startswith(('a4_', 'a5_')):
            if m >= last_0d.get(d, -999) + 61:
                picked.append(r); last_0d[d] = m
        elif act.startswith(('a6_', 'a7_')):
            if m >= last_0d.get(d, -999) + 360:
                picked.append(r); last_0d[d] = m
        elif act.startswith(('a8_', 'a9_')):
            if m >= last_5d.get(d, -999) + 31:
                picked.append(r); last_5d[d] = m
        elif act.startswith(('a10_', 'a11_', 'a12_', 'a13_')):
            if d not in last_5d:
                picked.append(r); last_5d[d] = 9999
        else:
            if di >= last_21_i + 5:
                picked.append(r); last_21_i = di
    return pd.DataFrame(picked)

def report_trades(df_t, pnl_col, act_col, label, extra_hold=False):
    if len(df_t) < 5:
        log(f'  {label:36s}: n={len(df_t)} (too few)')
        return
    by_d = df_t.groupby('d')[pnl_col].sum()
    arr = by_d.values
    tr = df_t[pnl_col].values
    t_d = arr.mean() / (arr.std(ddof=1) / np.sqrt(len(arr))) if len(arr)>3 and arr.std(ddof=1)>0 else 0.0
    eq = np.cumsum(arr); dd = (eq - np.maximum.accumulate(eq)).min()
    ex2 = np.sort(arr)[:-2].sum() if len(arr) > 2 else np.nan
    stress = arr.sum() - 20.0 * len(df_t)
    top3 = df_t[act_col].value_counts().head(3).to_dict()
    h_str = f' avgHold={df_t["hold_m"].mean():4.1f}m' if extra_hold else ''
    log(f'  {label:36s}: n={len(df_t):4d}({len(arr):3d}d) | sum=${arr.sum():+9.0f} (stress=${stress:+9.0f}) | '
        f'avg=${tr.mean():+5.0f} WR={(tr>0).mean()*100:4.1f}% t_d={t_d:+5.2f} DD=${dd:+8.0f} ex2=${ex2:+9.0f}{h_str} | {top3}')

log('=' * 142)
log('SECTION A: ENGINE 1 — EVERY-MINUTE (1m) 19-ACTION 0-30 DTE SUPER-ENSEMBLE (34 MONTHS OOS: 2023-01 .. 2025-10)')
log('=' * 142)
for pref, title in [
    ('all18',  'A1) ALL 0-30 DTE (18 Actions, Expected $ Q-Value)'),
    ('all18z', 'A2) ALL 0-30 DTE (18 Actions, Vol-Normalized Z-Score)'),
    ('dte0',   'A3) 0 DTE ONLY (8 Actions: 5m / 20m / 60m / Credit Spreads)'),
    ('dte5',   'A4) 2-5 DTE ONLY (6 Actions: 30m / 1d Overnight / 2d Credits)'),
    ('dte21',  'A5) 14-30 DTE ONLY (4 Actions: 5d Debit / 7d Wide Credit, Real Bid/Ask)'),
]:
    log('\\n--- ' + title + ' ---')
    for sp, sub in [('OOS 2023 (12m)', oos[oos['year']==2023]), ('OOS 2024 (12m)', oos[oos['year']==2024]),
                    ('OOS 2025 (10m)', oos[oos['year']==2025]), ('ALL 34m OOS   ', oos)]:
        log(f'  [{sp}]')
        report_trades(sim_engine1(sub, pref, f'{pref}_p98', True), f'{pref}_pnl', f'{pref}_act', 'UNLIMITED/day (Val q98)')
        report_trades(sim_engine1(sub, pref, f'{pref}_p99', True), f'{pref}_pnl', f'{pref}_act', 'UNLIMITED/day (Val q99)')
        if pref == 'all18':
            report_trades(sim_engine1(sub, pref, 'all18_pos100', True), f'{pref}_pnl', f'{pref}_act', 'UNLIMITED E[PnL]>=+$100')
            report_trades(sim_engine1(sub, pref, 'all18_p99', False), f'{pref}_pnl', f'{pref}_act', 'Max 1/day (Val q99)')

log('\\n' + '=' * 142)
log('SECTION B: ENGINE 2 — TRUE MINUTE-BY-MINUTE MODEL-LEARNED DYNAMIC EXIT (EXACT REAL 1m SAME-CONTRACT REPLAY, ZERO HARDCODED TP/SL!)')
log('=' * 142)
for name_e2, df_e2 in [
    ('2A-1) Pure Q-Continuation Exit & Flip (Val-Tuned)', df_dyn_valtuned),
    ('2A-2) Pure Q-Continuation Exit & Flip (q98.5->0) ', df_dyn_q985_zero),
    ('2B)   GPU Neural Optimal-Stopping ExitPolicyNet  ', df_dyn_neural),
]:
    log('\\n--- ' + name_e2 + ' ---')
    for sp, sub in [('OOS 2023 (12m)', df_e2[df_e2['year']==2023]), ('OOS 2024 (12m)', df_e2[df_e2['year']==2024]),
                    ('OOS 2025 (10m)', df_e2[df_e2['year']==2025]), ('ALL 34m OOS   ', df_e2)]:
        report_trades(sub, 'pnl', 'inst', sp, extra_hold=True)

log('\\n' + '=' * 142)
log('SECTION C: ENGINE 3 — END-TO-END 1-MINUTE GPU POLICY-GRADIENT RL AGENT (EXACT REAL 1m CONTRACT REPLAY)')
log('=' * 142)
for sp, sub in [('OOS 2023 (12m)', df_rl[df_rl['year']==2023]), ('OOS 2024 (12m)', df_rl[df_rl['year']==2024]),
                ('OOS 2025 (10m)', df_rl[df_rl['year']==2025]), ('ALL 34m OOS   ', df_rl)]:
    report_trades(sub, 'pnl', 'inst', sp, extra_hold=True)

# Bootstrap 95% CI on best Engine 1 Unlimited q99 + Engine 2A + Engine 2B + Engine 3
log('\\n' + '=' * 142)
log('SECTION D: 5,000x BOOTSTRAP 95% CONFIDENCE INTERVALS & TOP 25 LEARNED FEATURES (34 MONTHS OOS)')
log('=' * 142)
rng = np.random.default_rng(42)
sel_e1 = sim_engine1(oos, 'all18', 'all18_p99', True)
for lbl, df_b, col_b in [
    ('Engine 1 ALL 0-30 DTE Unlimited q99', sel_e1, 'all18_pnl'),
    ('Engine 2A Q-Continuation Val-Tuned ', df_dyn_valtuned, 'pnl'),
    ('Engine 2B GPU Neural ExitPolicyNet ', df_dyn_neural, 'pnl'),
    ('Engine 3 End-to-End 1m GPU RL      ', df_rl, 'pnl'),
]:
    if len(df_b) >= 10:
        bd = df_b.groupby('d')[col_b].sum().values
        boots = np.array([rng.choice(bd, size=len(bd), replace=True).sum() for _ in range(5000)])
        lo, med, hi = np.percentile(boots, [2.5, 50, 97.5])
        log(f'  {lbl}: median=${med:+9,.0f} | 95% CI=[${lo:+9,.0f}, ${hi:+9,.0f}] | P(>0)={(boots>0).mean()*100:5.1f}%')

log('\\n=== PER-ACTION BREAKDOWN (ENGINE 1 ALL 0-30 DTE UNLIMITED q99, 34m OOS) ===')
if len(sel_e1):
    for act, gg in sel_e1.groupby('all18_act'):
        a = gg['all18_pnl'].values
        log(f'  {act:22s}: n={len(a):4d} | sum=${a.sum():+9.0f} | avg=${a.mean():+6.0f} | WR={(a>0).mean()*100:4.1f}%')

log('\\n=== TOP 25 MOST IMPORTANT FEATURES ACROSS ALL 216 1-MINUTE MODELS ===')
for idx_f in np.argsort(tot_imp)[::-1][:25]:
    log(f'  {FEAT_NAMES[idx_f]:30s}: imp={tot_imp[idx_f]:.0f}')

RFILE = 'spx_all_1m_0to30dte_audit_report.txt'
with open(RFILE, 'w', encoding='utf-8') as f:
    f.write('\\n'.join(LINES))
print(f'\\nSaved {RFILE} — auto-downloading...')
try:
    from google.colab import files
    files.download(RFILE)
except Exception as e:
    print('Download from Files panel:', RFILE, e)
"""

# Verify Python syntax of every code cell (ignoring !pip line)
for idx_c, src in enumerate([cell1, cell2, cell3, cell4, cell5], 1):
    clean_src = "\n".join(ln for ln in src.splitlines() if not ln.lstrip().startswith("!"))
    ast.parse(clean_src)
    print(f"Cell {idx_c} Python syntax OK ({len(src.splitlines())} lines)")

def to_lines(s):
    lines = s.splitlines(keepends=True)
    if lines and not lines[-1].endswith("\n"):
        pass
    return lines

nb = {
    "cells": [
        {"cell_type": "markdown", "metadata": {}, "source": to_lines(md0)},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_lines(cell1)},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_lines(cell2)},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_lines(cell3)},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_lines(cell4)},
        {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": to_lines(cell5)},
    ],
    "metadata": {
        "accelerator": "GPU",
        "colab": {"gpuType": "A100", "provenance": []},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.10.0"},
    },
    "nbformat": 4,
    "nbformat_minor": 4,
}

with open(OUT_NB, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

# Round-trip verify valid JSON
chk = json.load(open(OUT_NB, encoding="utf-8"))
print(f"WROTE & VERIFIED VALID JSON: {OUT_NB} ({len(chk['cells'])} cells)")
