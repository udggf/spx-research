"""v2 (29 Nov 2026): reads owner_real_trades_decompose_v2.csv (moomoo round trips split); otherwise identical to v1.
PREREG_2026-11-27_exit-bot_v1.md. Exit bot learned from the owner's moomoo US-hours trades, tested on his IBKR US-hours trades and on random
entries. LOCAL ONLY. py -3.14 -I -X utf8 exit_bot_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
from spy_clean_wicks_v1 import clean  # noqa: E402
rng = np.random.default_rng(20261127)

# ---- SPY regular-hours 1m, continuous arrays
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
tk = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
X = pd.DataFrame(dict(date=tk.dt.strftime("%Y-%m-%d"), m=tk.dt.hour * 60 + tk.dt.minute, o=MM.open.values, h=MM.high.values, l=MM.low.values, c=MM.close.values))
X = X[(X.m >= 570) & (X.m < 960)].drop_duplicates(["date", "m"])
full = X.groupby("date").m.agg(["min", "max", "size"]); full = full[(full["min"] == 570) & (full["max"] == 959) & (full["size"] == 390)].index
X = clean(X[X.date.isin(full)]).sort_values(["date", "m"]).reset_index(drop=True)
days = sorted(X.date.unique()); START = {d: i * 390 for i, d in enumerate(days)}
C, O, H, L = X.c.values, X.o.values, X.h.values, X.l.values


def sma_cn(x, n):
    y = np.empty(len(x)); p = np.nan
    for i, v in enumerate(x):
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y[i] = p
    return y


MID = pd.Series(C).rolling(20).mean().values; SD = pd.Series(C).rolling(20).std(ddof=0).values
d_ = np.r_[np.nan, np.diff(C)]; RSI = 100 * sma_cn(np.where(np.isfinite(d_), np.maximum(d_, 0), np.nan), 6) / sma_cn(np.abs(d_), 6)
C5 = C[4::5]; MID5 = pd.Series(C5).rolling(20).mean().values; SD5 = pd.Series(C5).rolling(20).std(ddof=0).values   # 5m closes (bucket ends)
NAMES = ["move", "best", "giveback", "logheld", "body", "band1", "rsi1", "against3", "band5", "logtto"]


def feats(g0, dr, k):
    """inputs at minute k after entry; g0 = global index of the bar before entry (price p0); current bar x = g0 + k."""
    x = g0 + k; p0 = C[g0]; path = dr * (C[g0 + 1:x + 1] / p0 - 1) * 100; mv = path[-1]; best = max(path.max(), 0.0)
    rg = max(H[x] - L[x], 1e-9); m_x = 570 + (x % 390)
    j5 = (x + 1) // 5 - 1                                 # last finished 5m bar (5m bars end at global indices 4, 9, ...)
    a3 = sum(dr * (C[x - i] - C[x - i - 1]) < 0 for i in range(3))
    return [mv, best, best - mv, np.log(k), dr * (C[x] - O[x]) / rg, dr * (C[x] - MID[x]) / max(2 * SD[x], 1e-9), dr * (RSI[x] - 50) / 50, a3,
            dr * (C5[j5] - MID5[j5]) / max(2 * SD5[j5], 1e-9), np.log(max(960 - m_x, 1))]


T = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv"))
T = T[(T.zone == "US hours") & T.date.isin(START)].copy()
T["g0"] = [START[d] + (m - 1 - 570) for d, m in zip(T.date, T.m)]; T = T[T.m - 1 >= 570]
T["kx"] = np.maximum(T.hold.round().astype(int), 1)
tr, te = T[T.src == "moomoo"], T[T.src == "IBKR"]
print("train (moomoo) trades", len(tr), "| test (IBKR) trades", len(te), "| his median hold: train", tr.kx.median(), "test", te.kx.median())
rows, ys = [], []
for r in tr.itertuples():
    kmax = min(r.kx, 120, 959 - (570 + r.g0 % 390))
    for k in range(1, kmax + 1):
        rows.append(feats(r.g0, r.dr, k)); ys.append(1 if (k == r.kx) else 0)
Xtr = np.array(rows, float); ytr = np.array(ys)
mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; Z = (Xtr - mu) / sd; w = np.zeros(Z.shape[1]); b = np.log(ytr.mean() / (1 - ytr.mean()))
for _ in range(3000):
    p = 1 / (1 + np.exp(-(Z @ w + b))); w -= 0.2 * (Z.T @ (p - ytr) / len(ytr) + 0.1 * w); b -= 0.2 * (p - ytr).mean()
print("training rows", len(ytr), "exits", int(ytr.sum()))
print("inputs (standardised weight; + = more likely to exit now):", dict(zip(NAMES, np.round(w, 2))))


def bot_exit(g0, dr, tau, kmax=120):
    for k in range(1, kmax + 1):
        if 570 + (g0 + k) % 390 >= 959 or (g0 + k) % 390 == 0: return k
        p = 1 / (1 + np.exp(-(((np.array(feats(g0, dr, k)) - mu) / sd) @ w + b)))
        if p > tau: return k
    return kmax


def run(R, tau): return np.array([bot_exit(g, d, tau) for g, d in zip(R.g0, R.dr)])


lo, hi = 1e-4, 0.9
for _ in range(25):                                        # threshold so that the bot's median hold on train = his median hold
    tau = np.sqrt(lo * hi); med = np.median(run(tr, tau))
    if med > tr.kx.median(): hi = tau
    else: lo = tau
tau = np.sqrt(lo * hi); print(f"threshold {tau:.4f}")


def move(g0, dr, k): return dr * (C[g0 + k] / C[g0] - 1) * 100


def evaluate(name, R, his=True):
    kb = run(R, tau); bot = np.array([move(g, d, k) for g, d, k in zip(R.g0, R.dr, kb)])
    out = {"n": len(R), "bot_mean": bot.mean(), "bot_right": (bot > 0).mean(), "bot_median_hold": float(np.median(kb))}
    if his:
        hk = np.minimum(R.kx.values, [959 - (570 + g % 390) for g in R.g0]); hm = np.array([move(g, d, k) for g, d, k in zip(R.g0, R.dr, hk)])
        med = int(np.median(hk)); fx = np.array([move(g, d, min(med, 959 - (570 + g % 390))) for g, d in zip(R.g0, R.dr)])
        sh = np.array([np.mean([move(g, d, min(k, 959 - (570 + g % 390))) for g, d, k in zip(R.g0, R.dr, rng.permutation(hk))]) for _ in range(500)])
        out.update(his_mean=hm.mean(), his_right=(hm > 0).mean(), fixed_mean=fx.mean(), shuffle_p95=np.percentile(sh, 95), bot_beats_shuffle=np.mean(bot.mean() > sh))
    print(f"\n== {name}"); [print(f"   {k}: {v:+.4f}" if isinstance(v, float) else f"   {k}: {v}") for k, v in out.items()]
    return out, kb, bot


o_tr, _, _ = evaluate("TRAIN moomoo (in sample)", tr)
o_te, kb_te, bot_te = evaluate("TEST 1 IBKR (out of sample)", te)
ok = o_te["bot_mean"] > o_te["fixed_mean"] and o_te["bot_beats_shuffle"] >= 0.95 and o_te["bot_mean"] > 0
print("\nTEST 1 PASS:", ok)
excl = set(json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\excluded_desk_dates.json")))
pool = [d for d in days if "2023-01-01" <= d <= "2025-12-31" and d not in excl]
RE = pd.DataFrame(dict(date=rng.choice(pool, 2000), m=600 + rng.integers(0, 301, 2000), dr=rng.choice([-1, 1], 2000)))
RE["g0"] = [START[d] + (m - 1 - 570) for d, m in zip(RE.date, RE.m)]
o_re, kb_re, bot_re = evaluate("TEST 2 random entries (bot exits)", RE, his=False)
med = int(np.median(kb_re)); fx = np.array([move(g, d, min(med, 959 - (570 + g % 390))) for g, d in zip(RE.g0, RE.dr)])
se = bot_re.std() / np.sqrt(len(bot_re))
print(f"   fixed exit at the bot's median ({med} min): {fx.mean():+.4f}% | bot minus fixed {bot_re.mean() - fx.mean():+.4f}% (bot s.e. {se:.4f})")
pd.DataFrame(dict(g0=te.g0.values, dr=te.dr.values, date=te.date.values, m=te.m.values, his_k=te.kx.values, bot_k=kb_te, bot_move=bot_te)).to_csv(
    os.path.join(AN, "exit_bot_v2_ibkr.csv"), index=False)
json.dump(dict(mu=mu.tolist(), sd=sd.tolist(), w=w.tolist(), b=float(b), tau=float(tau), names=NAMES), open(os.path.join(AN, "exit_bot_v2_model.json"), "w"))
