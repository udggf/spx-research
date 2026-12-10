"""Cycle 9b, parallel build for train2 (the single-process run was too slow there). Same rule and same statistics as confluence_v9c_check.py:
confluence v1 forecast in its top 5%, plain 15-minute exit, no cap, one position at a time; day-clustered t; time-shift null (each day's picks moved
by one random offset, sides and bunching kept, 300 draws, seeded per day).
  python confluence_v9d_par.py work <label> <t0> <t1> <spy|spx> <i> <n>      python confluence_v9d_par.py combine <label> <split date>"""
import sys, glob, zlib, pickle, numpy as np, pandas as pd, confluence_bench_v1 as B
EX = (None, -0.999, 15); NULLS = 300
def day_trades(QQ, es, sides, mult):
    out = []; busy = -1
    for e, s in zip(es, sides):
        if e <= busy: continue
        t = B.price(QQ, int(e), int(s), EX, mult)
        if t is None: continue
        busy = t["exit_m"]; out.append((int(e), int(s), t["ret"], t["ret_mid"]))
    return out
if sys.argv[1] == "work":
    label, t0, t1, src, i, n = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], int(sys.argv[6]), int(sys.argv[7])
    P1 = pd.read_parquet("confluence_v1_preds.parquet"); cand = B.picks(P1, "full", 0.05, t0, t1); mult = 1 if src == "spx" else 10
    days = sorted(cand.date.unique())[i::n]; real = []; nsum = np.zeros(NULLS); ncnt = np.zeros(NULLS)
    for d in days:
        QQ = B.day_quotes(d, src)
        if QQ is None: continue
        g = cand[cand.date == d]; es, sd = g.e.values, g.side.values; rg = np.random.default_rng(zlib.crc32(d.encode()))
        real += [(d, *x) for x in day_trades(QQ, es, sd, mult)]
        for k in range(NULLS):
            sh = int(rg.integers(15, 330)); e2 = 585 + (es - 585 + sh) % 346; o = np.argsort(e2)
            r = [x[2] for x in day_trades(QQ, e2[o], sd[o], mult)]; nsum[k] += sum(r); ncnt[k] += len(r)
        print(label, i, d, flush=True)
    pickle.dump((real, nsum, ncnt), open(f"v9d_{label}_{i}.pkl", "wb")); print("PART DONE", label, i, flush=True)
else:
    label, split = sys.argv[2], sys.argv[3]; real = []; nsum = np.zeros(NULLS); ncnt = np.zeros(NULLS); parts = sorted(glob.glob(f"v9d_{label}_*.pkl"))
    for f in parts:
        r, a, b = pickle.load(open(f, "rb")); real += r; nsum += a; ncnt += b
    T = pd.DataFrame(real, columns=["date", "e", "side", "ret", "ret_mid"]).sort_values(["date", "e"]); T.to_csv(f"v9d_{label}_trades.csv", index=False)
    mu = T.ret.mean(); rs = T.groupby("date").ret.apply(lambda s: (s - mu).sum()).values; G = len(rs); tcl = mu / np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(T) ** 2)
    r = np.sort(T.ret.values); nm = nsum / np.maximum(ncnt, 1)
    print(f"{label} ({len(parts)} parts): n {len(T)} days {T.date.nunique()} win {(T.ret > 0).mean() * 100:.0f}% | mean {mu:+.2f}% (mid {T.ret_mid.mean():+.2f}%) | halves {T[T.date < split].ret.mean():+.2f}% / {T[T.date >= split].ret.mean():+.2f}%"
          f" | w/o best 3 {r[:-3].mean():+.2f}% | calls {T[T.side > 0].ret.mean():+.2f}% (n {int((T.side > 0).sum())}) puts {T[T.side < 0].ret.mean():+.2f}% (n {int((T.side < 0).sum())})")
    print(f"   day-clustered t {tcl:+.2f} | time-shift null mean {nm.mean():+.2f}% sd {nm.std():.2f} -> p = {(nm >= mu).mean():.3f} | edge over null {mu - nm.mean():+.2f} points")
    print("   by hour: " + ", ".join(f"{h}h {g.ret.mean():+.1f}% (n {len(g)})" for h, g in T.groupby(T.e // 60)))
