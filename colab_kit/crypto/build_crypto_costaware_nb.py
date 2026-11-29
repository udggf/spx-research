"""Generate Crypto_1H_CostAware_Policy_Colab.ipynb (PREREG_2026-11-21_cost-aware-policy.md).

Reuses run 1's data-loading cell and the 69 causal features (cell1 / cell2 of build_crypto_nb.py, unchanged), then:
  cell3 real 4-coin 3-Pillar baseline (package signal code), cell4 cost-aware policy networks (fee is an input, objective
  is Sharpe after fees + funding), cell5 report + pre-registered gates, cell6 save bundle.
Avoid backslashes inside the cell strings (chr(10) is used for newlines)."""
import ast
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_NB = os.path.join(HERE, "Crypto_1H_CostAware_Policy_Colab.ipynb")
src = open(os.path.join(HERE, "build_crypto_nb.py"), encoding="utf-8").read()
ns = {}
exec(src.split('cell3 = """')[0], ns)          # defines md0, cell1, cell2 only (no file is written)
cell1, cell2 = ns["cell1"], ns["cell2"]

md0 = """# Crypto 18-coin 1H perps: COST-AWARE policy networks (pre-registered 21 Nov 2026)

The network chooses every coin's position each hour. It is told the fee (bps) and its own previous position, and it is
trained to maximise Sharpe **after** taker fees and real funding (training fee 2-15 bps, evaluation at 5 bps).
Two sleeves: **C4 market-neutral (primary)** and C3 directional, same 16 rolling quarters as run 1 (test 2023Q1-2026Q4),
judged against the real 4-coin 3-Pillar on the same days. Gates: `PREREG_2026-11-21_cost-aware-policy.md`.

Run all, upload `crypto_18coins_1h_2021_2026.parquet` when asked. About 40-60 min on an A100. Two files download at the
end: `crypto_costaware_report.txt` and `crypto_costaware_bundle.zip`.
"""

cell3 = """# === BASELINE: REAL 4-COIN 3-PILLAR CTA (crypto_perp_cta signal code, 4H, fill at signal close, 5 bps, real funding) ===
H4 = 4 * 3600 * 1000
BPY = 365.0 * 6.0
CFG = dict(donch=(18, 42, 84, 180), dsm=6, ewmac=((6, 24), (12, 48), (24, 96), (48, 192)), atr_spans=(24, 72, 168),
           atr_w=84, rv_w=84, prv_w=120, min_vol=0.15, tvol=0.25, div=2.2, gmin=0.40, gmax=1.50, maxlev=1.50, db=0.10, warm=480)
raw1h = df[['symbol', 'ts_ms', 'open', 'high', 'low', 'close', 'funding_rate']].copy()
raw1h['bar'] = (raw1h['ts_ms'] // H4) * H4
raw1h['fbar'] = ((raw1h['ts_ms'] - 1) // H4) * H4

def bars4h(s):
    g = raw1h[raw1h['symbol'] == s]
    b = g.groupby('bar').agg(open=('open', 'first'), high=('high', 'max'), low=('low', 'min'), close=('close', 'last'), n=('close', 'size'))
    return b[b['n'] == 4].drop(columns='n'), g.groupby('fbar')['funding_rate'].sum()

def cta_signal(h):
    h = h.copy(); h['ret'] = h['close'].pct_change()
    tr = pd.concat([h['high'] - h['low'], (h['high'] - h['close'].shift(1)).abs(), (h['low'] - h['close'].shift(1)).abs()], axis=1).max(axis=1)
    h['atr'] = tr.ewm(span=CFG['atr_w'], adjust=False).mean()
    h['rv'] = h['ret'].rolling(CFG['rv_w'], min_periods=24).std()
    ds = []
    for w in CFG['donch']:
        hh = h['high'].rolling(w, min_periods=max(6, w // 2)).max(); ll = h['low'].rolling(w, min_periods=max(6, w // 2)).min()
        ds.append((2.0 * (h['close'] - ll) / (hh - ll).replace(0, np.nan) - 1.0).ewm(span=CFG['dsm'], adjust=False).mean())
    s_d = (sum(ds) / len(ds)).clip(-1, 1).fillna(0.0)
    p_std = (h['rv'] * h['close']).replace(0, np.nan); es = []
    for f_, s_ in CFG['ewmac']:
        raw = (h['close'].ewm(span=f_, adjust=False).mean() - h['close'].ewm(span=s_, adjust=False).mean()) / p_std
        es.append((raw / raw.rolling(360, min_periods=60).std().replace(0, np.nan) / 1.5).clip(-1, 1))
    s_e = (sum(es) / len(es)).clip(-1, 1).fillna(0.0)
    ks = []
    for sp in CFG['atr_spans']:
        raw = (h['close'] - h['close'].ewm(span=sp, adjust=False).mean()) / h['atr'].replace(0, np.nan)
        ks.append((raw / raw.rolling(360, min_periods=60).std().replace(0, np.nan) / 1.5).clip(-1, 1))
    s_k = (sum(ks) / len(ks)).clip(-1, 1).fillna(0.0)
    comb = ((s_d + s_e + s_k) / 3.0).clip(-1, 1)
    rv = h['rv'].clip(lower=CFG['min_vol'] / np.sqrt(BPY))
    w = (comb * (CFG['tvol'] / CFG['div'] / np.sqrt(BPY) / rv)).clip(-CFG['maxlev'], CFG['maxlev'])
    w = w.where(np.arange(len(h)) >= CFG['warm'], 0.0)
    return w.fillna(0.0), h['close'].shift(-1) / h['close'] - 1.0

CORE4 = ['BTCUSDT', 'ETHUSDT', 'SOLUSDT', 'XRPUSDT']
parts = {s: bars4h(s) for s in CORE4}
idx4 = pd.Index(sorted(set().union(*[parts[s][0].index for s in CORE4])))
W0 = np.zeros((len(idx4), 4)); R4 = np.zeros_like(W0); F4 = np.zeros_like(W0)
for j, s in enumerate(CORE4):
    b, f = parts[s]; w, nx = cta_signal(b)
    W0[:, j] = w.reindex(idx4).fillna(0.0).values; R4[:, j] = nx.reindex(idx4).fillna(0.0).values
    F4[:, j] = f.reindex(idx4 + H4).fillna(0.0).values
raw_p = np.r_[0.0, (W0[:-1] * R4[:-1]).sum(1)]
prv = pd.Series(raw_p).rolling(CFG['prv_w'], min_periods=30).std()
gov = (CFG['tvol'] / np.sqrt(BPY) / prv.replace(0, np.nan)).clip(CFG['gmin'], CFG['gmax']).fillna(1.0).values
TGT = np.clip(W0 * gov[:, None], -CFG['maxlev'], CFG['maxlev'])
pos = np.zeros_like(TGT); cur = np.zeros(4); turn4 = np.zeros(len(idx4))
for t in range(len(idx4)):
    upd = (np.abs(TGT[t] - cur) >= CFG['db']) | ((TGT[t] == 0) & (cur != 0))
    turn4[t] = np.abs(TGT[t] - cur)[upd].sum(); cur = np.where(upd, TGT[t], cur); pos[t] = cur
    gr = 1.0 + (cur * R4[t]).sum(); cur = cur * (1.0 + R4[t]) / gr if gr > 0 else cur * 0
cta_net = (pos * R4).sum(1) - (pos * F4).sum(1) - turn4 * 5.0 / 1e4
cta_d = pd.Series(cta_net, index=pd.to_datetime(idx4 + 2 * H4, unit='ms', utc=True)).resample('1D').sum()
def _sr(d): return d.mean() / d.std() * np.sqrt(365)
print(f"Real 3-Pillar 4-coin: SR full {_sr(cta_d.loc[:'2026-10-31']):+.2f} | SR 2023+ {_sr(cta_d.loc['2023-01-01':'2026-10-31']):+.2f} (audit: +1.12 / +1.22)")
"""

cell4 = """# === COST-AWARE POLICY NETWORKS: fee + own previous position are inputs; objective = Sharpe AFTER fees + funding ===
SYMS = sorted(df['symbol'].unique()); N = len(SYMS)
TS = np.sort(df['ts_ms'].unique()); T = len(TS)
ti = np.searchsorted(TS, df['ts_ms'].values); si = pd.Categorical(df['symbol'], categories=SYMS).codes
NF = len(FEAT_COLS)
X3 = np.zeros((T, N, NF), dtype=np.float32); X3[ti, si] = df[FEAT_COLS].values.astype(np.float32)
A3 = np.zeros((T, N), dtype=np.float32); A3[ti, si] = df['is_tradable'].values.astype(np.float32)
R3 = np.zeros((T, N), dtype=np.float32); R3[ti, si] = df['next_r1'].fillna(0.0).values.astype(np.float32)
F3 = np.zeros((T, N), dtype=np.float32); F3[ti, si] = df['next_fund'].fillna(0.0).values.astype(np.float32)
V3 = np.full((T, N), 0.01, dtype=np.float32); V3[ti, si] = df['rv_168h'].values.astype(np.float32)
R3 = np.clip(R3, -0.5, 0.5); ANN = np.clip(V3 * np.sqrt(8760), 0.25, 3.0).astype(np.float32)
DAY = pd.to_datetime(TS, unit='ms', utc=True).strftime('%Y-%m-%d').values
TR_LO = int(np.argmax(A3.sum(1) > 0))
Ag, ANNg = torch.tensor(A3, device=device), torch.tensor(ANN, device=device)
Rg, Fg = torch.tensor(R3, device=device), torch.tensor(F3, device=device)

class PolicyNet(nn.Module):
    def __init__(self, d_in, h=128, drop=0.10):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(d_in + 2, h), nn.LayerNorm(h), nn.SiLU(), nn.Dropout(drop),
                                 nn.Linear(h, 64), nn.LayerNorm(64), nn.SiLU(), nn.Linear(64, 1))
    def forward(self, x, c_in, p_prev):
        return torch.tanh(self.net(torch.cat([x, c_in, p_prev.unsqueeze(-1)], dim=-1)).squeeze(-1))

def to_weights(p, act, ann, mode):
    pa = p * act / ann
    nact = act.sum(-1, keepdim=True).clamp(min=1.0)
    if mode == 'dir':
        return pa / torch.sqrt(nact) * 0.25
    d = pa - (pa.sum(-1, keepdim=True) / nact) * act
    g = d.abs().sum(-1, keepdim=True)
    return 0.8 * torch.tanh(g) * d / g.clamp(min=1e-6)     # gross <= 0.8, can go flat

def simulate(model, xb, ab, annb, rb, fb, cost_b, burn, mode):
    B, L, Nn, _ = xb.shape
    p_prev = torch.zeros(B, Nn, device=device); w_prev = torch.zeros(B, Nn, device=device)
    c_in = (cost_b / 10.0).view(B, 1, 1).expand(B, Nn, 1); c_ch = cost_b / 1e4
    outs = []
    for k in range(L):
        p = model(xb[:, k], c_in, p_prev) * ab[:, k]
        w = to_weights(p, ab[:, k], annb[:, k], mode)
        net = (w * (rb[:, k] - fb[:, k])).sum(-1) - c_ch * (w - w_prev).abs().sum(-1)
        if k >= burn:
            outs.append(net)
        p_prev, w_prev = p, w
    return torch.stack(outs, 1)

@torch.no_grad()
def run_period(model, Xg, lo, hi, cost_bps, mode):
    model.eval(); p_prev = torch.zeros(1, N, device=device); ws = []
    c_in = torch.full((1, N, 1), cost_bps / 10.0, device=device)
    for k in range(lo, hi):
        p = model(Xg[k:k + 1], c_in, p_prev) * Ag[k:k + 1]
        ws.append(to_weights(p, Ag[k:k + 1], ANNg[k:k + 1], mode)); p_prev = p
    return torch.cat(ws, 0).cpu().numpy()

def pnl(W, lo, hi, charge_bps, delay=0):
    if delay:
        W = np.vstack([np.zeros((delay, N), np.float32), W[:-delay]])
    turn = np.abs(np.diff(W, axis=0, prepend=np.zeros((1, N), np.float32))).sum(1)
    return (W * (R3[lo:hi] - F3[lo:hi])).sum(1) - turn * charge_bps / 1e4, turn

def train_policy(mode, seed, Xg, tr_hi, va_lo, va_hi, epochs=16, L=96, burn=24, bs=128):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    model = PolicyNet(NF).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-3)
    starts = np.arange(TR_LO, tr_hi - L, 48)
    best, best_st = -1e9, {k: x.clone() for k, x in model.state_dict().items()}
    for ep in range(epochs):
        model.train(); rng.shuffle(starts)
        for i in range(0, len(starts), bs):
            st = torch.as_tensor(starts[i:i + bs], device=device)
            ix = st[:, None] + torch.arange(L, device=device)[None, :]
            cost = torch.empty(len(st), device=device).uniform_(2.0, 15.0)
            net = simulate(model, Xg[ix], Ag[ix], ANNg[ix], Rg[ix], Fg[ix], cost, burn, mode)
            loss = -(net.mean() / (net.std() + 1e-6))
            opt.zero_grad(set_to_none=True); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
        if (ep + 1) % 4 == 0:
            v, _ = pnl(run_period(model, Xg, va_lo, va_hi, 5.0, mode), va_lo, va_hi, 5.0)
            vs = v.mean() / (v.std() + 1e-12) * np.sqrt(8760)
            if np.isfinite(vs) and vs > best:
                best, best_st = vs, {k: x.clone() for k, x in model.state_dict().items()}
    model.load_state_dict(best_st); model.eval()
    return model, best

max_d = df['d'].max(); QUARTERS = []
for yr in (2023, 2024, 2025, 2026):
    for q_idx, (ms, me) in enumerate([('01-01', '03-31'), ('04-01', '06-30'), ('07-01', '09-30'), ('10-01', '12-31')], 1):
        te_s, te_e = f'{yr}-{ms}', f'{yr}-{me}'
        if te_s > max_d:
            continue
        te_ts = pd.Timestamp(te_s)
        va_e = (te_ts - pd.Timedelta(days=1)).strftime('%Y-%m-%d'); va_s = (te_ts - pd.DateOffset(months=3)).strftime('%Y-%m-%d')
        tr_e = (pd.Timestamp(va_s) - pd.Timedelta(days=4)).strftime('%Y-%m-%d')
        QUARTERS.append((f'{yr}Q{q_idx}', tr_e, va_s, va_e, te_s, te_e))

VARIANTS = {}       # name -> full (T, N) weight matrix, filled on test hours only
for nm in ('C4_mn_c5', 'C4_mn_c10', 'C3_dir_c5', 'C3_dir_c10'):
    VARIANTS[nm] = np.zeros((T, N), np.float32)
TEST = np.zeros(T, bool); FOLD_LOG = []
SEEDS = (0, 1)
t_all = time.time()
for qname, tr_e, va_s, va_e, te_s, te_e in QUARTERS:
    tr_hi = int(np.searchsorted(DAY, tr_e, side='right')); va_lo = int(np.searchsorted(DAY, va_s))
    va_hi = int(np.searchsorted(DAY, va_e, side='right')); te_lo = int(np.searchsorted(DAY, te_s))
    te_hi = int(np.searchsorted(DAY, te_e, side='right'))
    if te_hi - te_lo < 200:
        continue
    act_tr = A3[TR_LO:tr_hi] > 0
    xs = X3[TR_LO:tr_hi][act_tr]
    mu, sd = xs.mean(0), xs.std(0) + 1e-6
    Xg = torch.tensor(np.clip((X3 - mu) / sd, -5, 5) * A3[..., None], device=device)
    TEST[te_lo:te_hi] = True
    for mode, tag in (('mn', 'C4_mn'), ('dir', 'C3_dir')):
        models = [train_policy(mode, s, Xg, tr_hi, va_lo, va_hi) for s in SEEDS]
        for c in (5.0, 10.0):
            Ws = [run_period(m, Xg, va_lo, te_hi, c, mode)[te_lo - va_lo:] for m, _ in models]   # state carried through validation
            VARIANTS[f'{tag}_c{int(c)}'][te_lo:te_hi] = np.mean(Ws, 0)
        net5, turn5 = pnl(VARIANTS[f'{tag}_c5'][te_lo:te_hi], te_lo, te_hi, 5.0)
        FOLD_LOG.append((qname, tag, round(float(np.mean([b for _, b in models])), 2),
                         round(float(net5.mean() / (net5.std() + 1e-12) * np.sqrt(8760)), 2), round(float(turn5.mean() * 24), 2)))
        print(f'  [{qname}] {tag}: val SR {FOLD_LOG[-1][2]:+.2f} | test SR {FOLD_LOG[-1][3]:+.2f} | turnover {FOLD_LOG[-1][4]:.2f}x/day | {(time.time() - t_all) / 60:.1f} min')
    del Xg; torch.cuda.empty_cache() if HAS_GPU else None
print(f'Cost-aware policies done in {(time.time() - t_all) / 60:.1f} min')
"""

cell5 = """# === REPORT + PRE-REGISTERED GATES ===
LINES = []
def log(s=''):
    print(s); LINES.append(str(s))
RIDX = pd.to_datetime(TS + 2 * 3600 * 1000, unit='ms', utc=True)
def hourly(W, charge, delay=0):
    net, turn = pnl(W, 0, T, charge, delay)
    return pd.Series(np.where(TEST, net, np.nan), index=RIDX), float(turn[TEST].mean() * 24)
def daily(h):
    d = h.dropna().resample('1D').sum()
    return d.loc['2023-01-01':'2026-10-31']
SER = {}; TURN = {}
for tag in ('C4_mn', 'C3_dir'):
    h, TURN[tag] = hourly(VARIANTS[f'{tag}_c5'], 5.0); SER[tag] = daily(h)
    SER[tag + '_charged10'] = daily(hourly(VARIANTS[f'{tag}_c5'], 10.0)[0])
    h10, TURN[tag + '_told10'] = hourly(VARIANTS[f'{tag}_c10'], 10.0); SER[tag + '_told10'] = daily(h10)
    SER[tag + '_delay1h'] = daily(hourly(VARIANTS[f'{tag}_c5'], 5.0, delay=1)[0])
SER['CTA3P_4coin'] = cta_d.reindex(SER['C4_mn'].index).fillna(0.0)
rng = np.random.default_rng(42)

def stats(d):
    sr = d.mean() / d.std() * np.sqrt(365); eq = (1 + d).cumprod()
    cagr = eq.iloc[-1] ** (365 / len(d)) - 1; dd = (eq / eq.cummax() - 1).min()
    ex2 = np.sort(d.values)[:-2].sum()
    yrs = {y: (1 + g).prod() - 1 for y, g in d.groupby(d.index.year)}
    n = len(d); bs = np.array([(lambda x: x.mean() / x.std())(d.values[rng.integers(0, n, n)]) for _ in range(5000)])
    return dict(sr=sr, cagr=cagr, dd=dd, ex2=ex2, yrs=yrs, p=float(np.mean(bs > 0)))

def paired(a, b):
    diff = (a - b).values; n = len(diff)
    return float(np.mean(np.array([diff[rng.integers(0, n, n)].mean() for _ in range(5000)]) > 0))

def scale25(d):
    v = d.rolling(60, min_periods=20).std().shift(1) * np.sqrt(365)
    return (d * (0.25 / v).clip(upper=5.0)).fillna(0.0)

log('=' * 140)
log(f'COST-AWARE POLICY NETWORKS, 18 perps 1H, test {SER["C4_mn"].index.min().date()} .. {SER["C4_mn"].index.max().date()} ({len(SER["C4_mn"])} days)')
log('=' * 140)
for k, d in SER.items():
    s = stats(d); t = f' | turnover {TURN[k]:.2f}x/day' if k in TURN else ''
    log(f'  {k:20s} CAGR {s["cagr"]:+7.1%} SR {s["sr"]:+5.2f} MaxDD {s["dd"]:+7.1%} ex2 {s["ex2"]:+6.2f} P(SR>0) {s["p"]:.3f} | '
        + ' '.join(f'{y}:{v:+.1%}' for y, v in s['yrs'].items()) + t)
log('')
log('per fold (quarter, sleeve, validation SR, test SR, test turnover/day):')
for r in FOLD_LOG:
    log('  ' + str(r))
log('')
cta = SER['CTA3P_4coin']
for tag in ('C4_mn', 'C3_dir'):
    d = SER[tag]; s = stats(d)
    g1 = s['sr'] > 0 and s['p'] >= 0.99
    g2 = sum(v > 0 for v in s['yrs'].values()) >= 3
    g3 = s['ex2'] > 0
    g4 = SER[tag + '_charged10'].mean() > 0 and SER[tag + '_delay1h'].mean() > 0
    p_better = paired(d, cta); corr = float(np.corrcoef(d, cta)[0, 1])
    bl = 0.5 * scale25(d) + 0.5 * scale25(cta); p_blend = paired(bl, scale25(cta))
    g5 = p_better >= 0.95 or (corr < 0.3 and p_blend >= 0.95)
    verdict = 'PASS' if all([g1, g2, g3, g4, g5]) else 'FAIL'
    log(f'{tag}: {verdict} | 1 SR>0 & P>=0.99: {g1} | 2 >=3 of 4 years: {g2} | 3 ex2>0: {g3} | 4 charged 10 bps & +1H > 0: {g4} | '
        f'5 vs 3-Pillar: P(better) {p_better:.3f}, corr {corr:+.2f}, P(blend better) {p_blend:.3f} -> {g5}')
log('PRIMARY = C4_mn. Test months were used once before (run 1): a PASS earns forward paper only.')
RFILE = 'crypto_costaware_report.txt'
with open(RFILE, 'w', encoding='utf-8') as f:
    f.write(chr(10).join(LINES))
"""

cell6 = """# === SAVE: one zip with report, daily series, per-fold log and test-hour weights ===
import zipfile
pd.DataFrame(SER).to_csv('crypto_costaware_daily.csv')
pd.DataFrame(FOLD_LOG, columns=['qtr', 'sleeve', 'val_sr', 'test_sr', 'turn_per_day']).to_csv('crypto_costaware_folds.csv', index=False)
wt = {k: v[TEST] for k, v in VARIANTS.items() if k.endswith('_c5')}
np.savez_compressed('crypto_costaware_weights.npz', ts=TS[TEST], syms=np.array(SYMS), **wt)
ZF = 'crypto_costaware_bundle.zip'
with zipfile.ZipFile(ZF, 'w', zipfile.ZIP_DEFLATED) as z:
    for fn in [RFILE, 'crypto_costaware_daily.csv', 'crypto_costaware_folds.csv', 'crypto_costaware_weights.npz']:
        if os.path.exists(fn):
            z.write(fn)
print(f'Saved {ZF} ({os.path.getsize(ZF) / 1e6:.1f} MB)')
try:
    from google.colab import files
    files.download(RFILE); files.download(ZF)
except Exception as e:
    print('Download from Files panel:', ZF, e)
"""

cells = [cell1, cell2, cell3, cell4, cell5, cell6]
for i, c in enumerate(cells, 1):
    assert chr(92) not in c or i <= 2, f"backslash in cell {i}"
    ast.parse("\n".join(l for l in c.splitlines() if not l.lstrip().startswith("!")))
    print(f"Cell {i} syntax OK ({len(c.splitlines())} lines)")
nb = {"cells": [{"cell_type": "markdown", "metadata": {}, "source": md0.splitlines(keepends=True)}]
      + [{"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": c.splitlines(keepends=True)} for c in cells],
      "metadata": {"accelerator": "GPU", "colab": {"gpuType": "A100", "provenance": []},
                   "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python", "version": "3.10.0"}},
      "nbformat": 4, "nbformat_minor": 4}
with open(OUT_NB, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)
print("WROTE", OUT_NB, len(json.load(open(OUT_NB, encoding="utf-8"))["cells"]), "cells")
