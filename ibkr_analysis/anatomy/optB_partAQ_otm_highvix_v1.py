"""OPT-B Part AQ: OTM calls on dips with VIX >= 30 (PREREG ... Part AQ). Laptop.
py -3.14 -I -X utf8 optB_partAQ_otm_highvix_v1.py <anatomy dir> <spy option parquet>"""
import json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007
src = open(os.path.join(A, "optB_partAN_bigday_calls_v1.py"), encoding="utf-8").read().split("# ---- supporting check")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "an", "exec"), G); sys.argv = argv0
g = G["G"]; d, c, B0, ex5 = G["d"], G["c"], G["B0"], G["ex5"]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
sig = B0((g["cum"] < 35) & (vix >= 30))
t0 = int(np.argmax(d >= "2014-01-02")); t1 = int(np.where(d <= "2025-12-23")[0][-1])
SIG = [i for i in range(t0, t1 + 1) if sig[i]]
print(f"dip days with VIX >= 30, 2014-2025: {len(SIG)} ->", ", ".join(d[i] for i in SIG))
need = set()
for i in SIG:
    need |= set(d[i:i + 70])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
def q(z, ex, K, col):
    try:
        return float(np.atleast_1d(Q.loc[(z, ex, K), col])[0])
    except KeyError:
        return np.nan
RES = {}; ALL = []
for m in (1.00, 1.03, 1.05, 1.10):
    for md in (7, 30):
        for xm in ("X_rule", "X_hold"):
            busy = -1; rows = []
            for i in SIG:
                if i <= busy or d[i] not in qd:
                    continue
                day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
                if not exps:
                    continue
                ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
                if not len(ch):
                    continue
                K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))])
                if abs(K - m * c[i]) > max(2.0, 0.006 * c[i]):
                    continue
                ea = float(np.atleast_1d(ch.loc[K, "ask"])[0])
                days = [k for k in range(i + 1, min(i + 70, len(d))) if d[k] <= ex]
                if not days:
                    continue
                if xm == "X_rule":
                    k = next((k for k in days if ex5[k]), days[-1])
                else:
                    k = days[-1]
                b = q(d[k], ex, K, "bid")
                if not np.isfinite(b):
                    b = max(c[k] - K, 0.0)
                busy = k; r = (b - ea - 2 * CO) / ea
                rows.append(dict(signal=d[i], exit=d[k], K=K, vix=vix[i], ask=ea, bid=b, r=r, mult=1 + r, spy=(c[k] / c[i] - 1) * 100))
            T = pd.DataFrame(rows); key = f"{m:.2f} x | >={md}d | {xm}"
            if not len(T):
                continue
            ALL.append(T.assign(cell=key)); rr = T.r.values; eq = pk = 1.0; dd = 0
            for x in rr:
                eq *= max(1 + 0.05 * x, 0); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
            wo = np.sort(rr)[:-2] if len(rr) > 2 else np.array([])
            R = RES[key] = dict(n=len(rr), mean=round(rr.mean() * 100, 1), win=round((rr > 0).mean() * 100), x3=int((T.mult >= 3).sum()), x5=int((T.mult >= 5).sum()),
                                x10=int((T.mult >= 10).sum()), best=round(T.mult.max(), 1), wo2=round(wo.mean() * 100, 1) if len(wo) else None,
                                acct5=round(eq * 10000), dd5=round(dd * 100, 1))
            R["worth"] = bool(R["n"] >= 15 and R["mean"] > 0 and (R["wo2"] or -1) > 0)
            b = T.loc[T.mult.idxmax()]
            print(f"  {key:26s} n {R['n']:2d} mean {R['mean']:+7.1f}% win {R['win']:3d}% | >=3x {R['x3']} >=5x {R['x5']} >=10x {R['x10']} best x{R['best']} ({b.signal}->{b.exit}, SPY {b.spy:+.1f}%) | without 2 best {R['wo2']}% | 5% sizing ${R['acct5']:,} (DD {R['dd5']}%) | WORTH {R['worth']}")
pd.concat(ALL).to_csv(os.path.join(OUTD, "optB_partAQ_trades_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUTD, "optB_partAQ_result_v1.json"), "w"), indent=1)
