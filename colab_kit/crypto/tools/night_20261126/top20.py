"""Amendment A of PREREG_2026-11-26_dip-universe_v1.md: point-in-time top-20-by-volume universe."""
import itertools, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser("~/cdip")); import universe as U
TOPN = 20
def top_universe(kind, t_end):
    M = U.load(kind, None, t_end=t_end)
    qv = {}
    d = os.path.expanduser(f"~/cdip/vision_{kind}")
    for s, P in M.items():
        k = pd.read_csv(f"{d}/{s}USDT.csv"); ot = k.open_time.astype("int64"); ot = np.where(ot > 1e14, ot // 1000, ot)
        k.index = pd.to_datetime(ot, unit="ms", utc=True); k = k[~k.index.duplicated()].sort_index()
        q = k.quote_volume.astype(float).shift(1).rolling(30, min_periods=20).median()
        age = pd.Series(np.arange(len(k)), index=k.index)
        qv[s] = q.where(age >= 250)
    Q = pd.DataFrame(qv); R = Q.rank(axis=1, ascending=False)
    for s, P in M.items():
        el = (R[s].reindex(P.index) <= TOPN).fillna(False)
        P["sig"] = P["sig"] & el; P["elig"] = P["elig"] & el
    return M, R
for per, kind, te in (("D", "futures", pd.Timestamp("2026-11-01", tz="UTC")), ("C", "spot", pd.Timestamp("2021-01-01", tz="UTC"))):
    M, R = top_universe(kind, te)
    T, p = U.trades(M)
    print(f"\n===== {per}: top-{TOPN} by trailing volume (distinct coins ever in top {int((R <= TOPN).any().sum())}) =====", flush=True)
    print(f"  trades {len(T)} won {(T.ret>0).mean():.1%} mean {T.ret.mean()*100:+.2f}% excess {T.ex.mean()*100:+.2f}% P {p:.4f}", flush=True)
    for f, K in itertools.product((0.10, 0.15, 0.20), (5, 10, 20)):
        b = U.book(M, f, K)
        print(f"   f {f:.0%} K {K:2d}: CAGR {b['cagr']:+6.1%} maxDD {b['mdd']:+6.1%} median 1y x{b['med1']:.2f} P(DD>50%) {b['p50']:.0%} | won {b['win']:.0%} ({b['n']}) | {b['yrs']}", flush=True)
print("done")
