"""Cycle 9b (fast version): the one positive cell of cycle 9 = confluence v1, forecast in its top 5%, plain 15-minute exit, no cap, one position at a time.
Stage "tune": SPX 2024-01..2025-10 (seen) and SPY 0DTE 2025-11-03..2026-04-30 with a day-clustered t and a time-shift null (each day's picks moved by
one random offset, sides and bunching kept; days loaded once). Stage "confirm": SPY 0DTE 2026-05-01..2026-10-30, read ONCE, only if tune p <= 0.05.
  py -3.14 -X utf8 -u confluence_v9c_check.py tune|confirm"""
import sys, numpy as np, pandas as pd, confluence_bench_v1 as B
P1 = pd.read_parquet("confluence_v1_preds.parquet"); EX = (None, -0.999, 15); NULLS = 300
def day_trades(QQ, es, sides, mult):
    out = []; busy = -1
    for e, s in zip(es, sides):
        if e <= busy: continue
        t = B.price(QQ, int(e), int(s), EX, mult)
        if t is None: continue
        busy = t["exit_m"]; out.append((int(e), int(s), t["ret"], t["ret_mid"]))
    return out
def study(t0, t1, src, split, label, nulls=NULLS):
    cand = B.picks(P1, "full", 0.05, t0, t1); mult = 1 if src == "spx" else 10; rg = np.random.default_rng(5)
    real = []; nsum = np.zeros(nulls); ncnt = np.zeros(nulls)
    for i, (d, g) in enumerate(cand.groupby("date", sort=True)):
        QQ = B.day_quotes(d, src)
        if QQ is None: continue
        es, sd = g.e.values, g.side.values
        real += [(d, *x) for x in day_trades(QQ, es, sd, mult)]
        for k in range(nulls):
            sh = int(rg.integers(15, 330)); e2 = 585 + (es - 585 + sh) % 346; o = np.argsort(e2)
            r = [x[2] for x in day_trades(QQ, e2[o], sd[o], mult)]; nsum[k] += sum(r); ncnt[k] += len(r)
        if (i + 1) % 25 == 0: print(f"   ..{label}: {i + 1} days", flush=True)
    T = pd.DataFrame(real, columns=["date", "e", "side", "ret", "ret_mid"]); T["pnl"] = T.ret
    mu = T.ret.mean(); rs = T.groupby("date").ret.apply(lambda s: (s - mu).sum()).values; G = len(rs); tcl = mu / np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(T) ** 2)
    r = np.sort(T.ret.values); nm = nsum / np.maximum(ncnt, 1)
    print(f"\n{label}: n {len(T)} days {T.date.nunique()} win {(T.ret > 0).mean() * 100:.0f}% | mean {mu:+.2f}% (mid {T.ret_mid.mean():+.2f}%) | halves {T[T.date < split].ret.mean():+.2f}% / {T[T.date >= split].ret.mean():+.2f}%"
          f" | w/o best 3 {r[:-3].mean():+.2f}% | calls {T[T.side > 0].ret.mean():+.2f}% (n {int((T.side > 0).sum())}) puts {T[T.side < 0].ret.mean():+.2f}% (n {int((T.side < 0).sum())})")
    print(f"   day-clustered t {tcl:+.2f} | time-shift null mean {nm.mean():+.2f}% sd {nm.std():.2f} -> p = {(nm >= mu).mean():.3f} | edge over null {mu - nm.mean():+.2f} points")
    print("   by hour: " + ", ".join(f"{h}h {g.ret.mean():+.1f}% (n {len(g)})" for h, g in T.groupby(T.e // 60)), flush=True)
    return T
if sys.argv[1] == "confirm":
    study("2026-05-01", "2026-10-30", "spy", "2026-08-01", "CONFIRM SPY 0DTE May-Oct 2026").to_csv("confluence_v9c_confirm_trades.csv", index=False)
else:
    study("2025-11-03", "2026-04-30", "spy", "2026-02-01", "SPY 0DTE Nov 2025 - Apr 2026 (cycle 9 cell)")
    study("2024-01-02", "2025-10-31", "spx", "2025-01-01", "SPX 0DTE 2024-01..2025-10 (seen period)", nulls=100)
print("DONE", flush=True)
