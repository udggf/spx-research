"""Cycle 8 scoring on real SPY 0DTE quotes. Choose stage: Mar - Apr 2026 only (the models' check period). Rule = model x horizon x forecast bar,
15-minute exit, side = sign of the forecast, no cap, one position at a time.
Controls: day-clustered t, random-side shifted null (primary unbiased null), forward-only same-side shift (no backward hindsight into prior move),
and original circular same-side shift (diagnostic only; biased upward on trend-following models).
  python confluence_v8_eval.py <preds.csv> choose"""
import sys, zlib, numpy as np, pandas as pd, confluence_bench_v1 as B
P = pd.read_csv(sys.argv[1]); t0, t1 = ("2026-03-01", "2026-04-30"); X = P[(P.date >= t0) & (P.date <= t1)]; EX = (None, -0.999, 15); NULLS = 100
def day_trades(get_p, es, sides, orig_es=None):
    out = []; busy = -1
    for i, (e, s) in enumerate(zip(es, sides)):
        if orig_es is not None and e <= orig_es[i]: continue
        if e <= busy: continue
        t = get_p(int(e), int(s))
        if t is None: continue
        busy = t["exit_m"]; out.append(t["ret"])
    return out
def tcl_from_day_rets(day_rets):
    all_r = [r for rs in day_rets for r in rs]
    if len(all_r) < 5 or len(day_rets) < 2: return float("nan")
    mu = float(np.mean(all_r)); G = len(day_rets)
    rs = np.array([sum(x - mu for x in dr) for dr in day_rets], float)
    se = np.sqrt(G / (G - 1) * (rs ** 2).sum() / len(all_r) ** 2)
    return mu / se if se > 0 else float("nan")
cfgs = [(m, h, b) for m in ("flow", "chart", "both") for h in (60, 300, 900) for b in (0.05, 0.10, 0.20)]
res = {c: dict(real=[], day_rets=[], rsum=np.zeros(NULLS), rcnt=np.zeros(NULLS), fsum=np.zeros(NULLS), fcnt=np.zeros(NULLS),
               csum=np.zeros(NULLS), ccnt=np.zeros(NULLS), days=0) for c in cfgs}
for d, g in X.groupby("date", sort=True):
    QQ = B.day_quotes(d, "spy")
    if QQ is None: continue
    pcache = {}
    def get_p(e, s):
        k = (e, s)
        if k not in pcache: pcache[k] = B.price(QQ, e, s, EX, 10)
        return pcache[k]
    rg = np.random.default_rng(zlib.crc32(d.encode())); shifts = rg.integers(15, 330, NULLS)
    for (m, h, b) in cfgs:
        f = g[f"{m}_{h}"].values; sel = np.abs(f) >= b
        if not sel.any(): continue
        es = g.e.values[sel].astype(int); sd = np.sign(f[sel]).astype(int); R = res[(m, h, b)]
        r = day_trades(get_p, es, sd)
        if r: R["real"] += r; R["day_rets"].append(r); R["days"] += 1
        for k in range(NULLS):
            e2 = 585 + (es - 585 + int(shifts[k])) % 346; o = np.argsort(e2)
            # 1) Unbiased random-side shifted null
            sd_r = rg.choice((-1, 1), size=len(sd))
            rr = day_trades(get_p, e2[o], sd_r[o]); R["rsum"][k] += sum(rr); R["rcnt"][k] += len(rr)
            # 2) Forward-only same-side shift (no backward shift into past move)
            rf = day_trades(get_p, e2[o], sd[o], orig_es=es[o]); R["fsum"][k] += sum(rf); R["fcnt"][k] += len(rf)
            # 3) Original circular same-side shift (diagnostic only)
            rc = day_trades(get_p, e2[o], sd[o]); R["csum"][k] += sum(rc); R["ccnt"][k] += len(rc)
    print("day", d, flush=True)
print("\nmodel horizon bar | trades days | mean bid |  wo3  | cl-t | rside null (p)   | fwd null (p)     | circ diag (p)")
for (m, h, b), R in res.items():
    r = np.sort(np.array(R["real"]))
    if len(r) < 10: print(f"{m:5s} {h:4d}s {b:.2f} | n {len(r)}"); continue
    mu = r.mean(); tc = tcl_from_day_rets(R["day_rets"])
    rm = R["rsum"] / np.maximum(R["rcnt"], 1); fm = R["fsum"] / np.maximum(R["fcnt"], 1); cm = R["csum"] / np.maximum(R["ccnt"], 1)
    print(f"{m:5s} {h:4d}s {b:.2f} | {len(r):6d} {R['days']:4d} | {mu:+7.2f}% | {r[:-3].mean():+5.2f} | {tc:+4.2f} | "
          f"{rm.mean():+6.2f}% ({(rm >= mu).mean():.2f}) | {fm.mean():+6.2f}% ({(fm >= mu).mean():.2f}) | {cm.mean():+6.2f}% ({(cm >= mu).mean():.2f})")
