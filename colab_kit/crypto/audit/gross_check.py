"""Exploratory (logged as such): ML sleeves of Colab run 1 at zero fees, and market-neutral rebalanced once a day."""
import numpy as np, pandas as pd, sys
o = pd.read_parquet(sys.argv[1] + r"\run1\crypto_1h_oos_predictions.parquet")
S = o.pivot(index="ts_ms", columns="symbol", values="ml_sig").fillna(0.0)
R = o.pivot(index="ts_ms", columns="symbol", values="next_r1").fillna(0.0)
F = o.pivot(index="ts_ms", columns="symbol", values="next_fund").fillna(0.0)
V = o.pivot(index="ts_ms", columns="symbol", values="rv_168h").ffill().fillna(0.01)
idx = pd.to_datetime(S.index, unit="ms", utc=True)
ann = (V.values * np.sqrt(8760)).clip(0.25, 3.0); s = S.values; T, N = s.shape

def run(tgt, fee, every=1, db=0.0):
    pos = np.zeros_like(tgt); cur = np.zeros(N)
    for t in range(T):
        if t % every == 0:
            upd = np.abs(tgt[t] - cur) >= db
            cur = np.where(upd, tgt[t], cur)
        pos[t] = cur
    turn = np.abs(np.diff(pos, axis=0, prepend=0)).sum(1)
    net = (pos * R.values).sum(1) - (pos * F.values).sum(1) - turn * fee / 1e4
    d = pd.Series(net, index=idx).resample("1D").sum()
    eq = (1 + d).cumprod()
    return f"per yr {eq.iloc[-1] ** (365 / len(d)) - 1:+7.1%}  SR {d.mean() / d.std() * np.sqrt(365):+.2f}  turnover {turn.mean() * 24:.2f}x/day"

dirn = np.tanh(s * 0.7) / ann
dirn = dirn / np.sqrt(np.maximum(1, (np.abs(s) > 0.05).sum(1, keepdims=True))) * 0.25
mn = np.zeros((T, N))
for t in range(T):
    v = np.where(np.abs(s[t]) > 1e-6)[0]
    if len(v) < 8: continue
    o_ = v[np.argsort(s[t, v])]; sh, lg = o_[:4], o_[-4:]
    wl = 1 / ann[t, lg]; ws = 1 / ann[t, sh]
    mn[t, lg] = wl / wl.sum() * 0.4; mn[t, sh] = -ws / ws.sum() * 0.4
db = 0.20 * 0.25 / np.sqrt(N); dbm = 0.25 * 0.25 / np.sqrt(N)
print("1A directional, hourly, as in Colab   fees 5 bps:", run(dirn, 5, 1, db))
print("1A directional, hourly                fees 0    :", run(dirn, 0, 1, db))
print("1B market-neutral, hourly, as Colab   fees 5 bps:", run(mn, 5, 1, dbm))
print("1B market-neutral, hourly             fees 0    :", run(mn, 0, 1, dbm))
print("1B market-neutral, ONCE A DAY         fees 5 bps:", run(mn, 5, 24, 0.0))
print("1B market-neutral, ONCE A DAY         fees 0    :", run(mn, 0, 24, 0.0))
