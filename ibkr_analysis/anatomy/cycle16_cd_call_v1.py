"""Cycle 16: frozen day-type signal CD with a same-day call on real SPX quotes. Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 13:55 AEST) before this ran.
Usage: py -3.14 -X utf8 cycle16_cd_call_v1.py"""
import numpy as np, pandas as pd, confluence_bench_v1 as B
THR = {"CD57": 0.553630, "CD45": 0.548262}


def call_trade(QQ, e, up):
    K0 = B.atm(QQ, e)
    if K0 is None: return None
    K = K0 + up; q = QQ.get(("C", K))
    if q is None: return "nostrike"
    t0 = next((m for m in (e, e + 1, e + 2) if m in q.index and q.ask.at[m] > 0), None)
    if t0 is None: return "noquote"
    a = float(q.ask.at[t0]); b0 = float(np.nan_to_num(q.bid.at[t0])); x = q[q.index >= 955]
    bid = float(np.nan_to_num(x.bid.iloc[0])) if len(x) else 0.0; ak = float(x.ask.iloc[0]) if len(x) and np.isfinite(x.ask.iloc[0]) else bid
    return dict(prem=a, ret=(bid / a - 1) * 100, ret_mid=(((bid + ak) / 2) / ((a + b0) / 2) - 1) * 100, pnl=(bid - a) * 100, K=K, K0=K0)


def ts(x):
    x = np.asarray(x, float); return (x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** 0.5)) if len(x) > 2 else (np.nan, np.nan)


for name in ("CD57", "CD45"):
    S = pd.read_parquet(f"CD_scores_{name}_lockbox_2024_25.parquet"); sig = S[S.score >= THR[name]].sort_values(["date", "minute"]).groupby("date").head(1).set_index("date").minute
    rows, miss = [], {"nostrike": 0, "noquote": 0, "noday": 0}
    for d in sorted(S.date.unique()):
        QQ = B.day_quotes(d, "spx")
        if QQ is None: miss["noday"] += 1; continue
        is_sig = d in sig.index; e = int(sig[d]) + 1 if is_sig else 601
        for up, nm in ((0, "S1 at the money"), (10, "S2 +10 points")):
            t = call_trade(QQ, e, up)
            if isinstance(t, str) or t is None: miss[t or "noquote"] += 1; continue
            rows.append(dict(date=d, sig=is_sig, e=e, st=nm, **t))
    T = pd.DataFrame(rows); T.to_csv(f"cycle16_trades_{name}.csv", index=False)
    print(f"\n{name}, threshold {THR[name]}: signal days {int(len(sig))}; missing: {miss}. % of premium, ask in, 15:55 bid out.")
    for nm, X in T.groupby("st"):
        A, O = X[X.sig], X[~X.sig]; m, t = ts(A.ret); mo, to = ts(O.ret); r = np.sort(A.ret.values); se = np.sqrt(A.ret.var(ddof=1) / len(A) + O.ret.var(ddof=1) / len(O))
        print(f"  {nm:16s} signal days n {len(A):3d}: {m:+6.1f}% (mid {A.ret_mid.mean():+6.1f}%) t {t:+.2f} | w/o best 3 {r[:-3].mean():+6.1f}% | win {(A.ret > 0).mean() * 100:.0f}% | "
              f"2024 {A[A.date < '2025'].ret.mean():+.1f}% (n {int((A.date < '2025').sum())}) 2025 {A[A.date >= '2025'].ret.mean():+.1f}% (n {int((A.date >= '2025').sum())}) | mean premium ${A.prem.mean():.2f}, total ${A.pnl.sum():+,.0f} a contract"
              f" || other days n {len(O)}: {mo:+6.1f}% (t {to:+.2f}) | difference {m - mo:+6.1f} (t {(m - mo) / se:+.2f})")
