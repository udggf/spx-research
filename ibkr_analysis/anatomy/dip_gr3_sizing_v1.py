"""Owner 27 Nov ("Both"): (1) dip-buy calls v2.0 + GR3 as calls; (2) size ladder vs risk of ruin. Same engine as Part BA (optB_partBA_sizing_v1.py):
real end-of-day quotes 2014-2025 (buy at the ask, sell at the bid, 0.7% cost a side), skew-calibrated Black-Scholes estimates 1994-2013.
GR3 call (fixed before results): 3 down closes (unadjusted close) -> ATM call, nearest expiry >= 7 days, bought at the close, sold at the next close;
taken only when no dip-buy position is open (dip-buy triggers A, B, C are checked first); 5% of the account (also shown at 10%).
Laptop: py -3.14 -I -X utf8 dip_gr3_sizing_v1.py <anatomy dir> <spy option parquet>"""
import os, sys, json
import numpy as np, pandas as pd, pyarrow.dataset as ds

A_, OPT_ = sys.argv[1], sys.argv[2]
src = open(os.path.join(A_, "optB_partBA_sizing_v1.py"), encoding="utf-8").read().split("RES = {}")[0]
src = src.replace("RES = {}", "")
argv0 = sys.argv; sys.argv = ["x", A_, OPT_]; G = {}; exec(compile(src, "ba", "exec"), G); sys.argv = argv0
d, c, vix, ex5, bs_call, dt_, TRIG, exit_k, skew, CO, n = (G[k] for k in ("d", "c", "vix", "ex5", "bs_call", "dt_", "TRIG", "exit_k", "skew", "CO", "n"))
P = G["P"]; OUTD = os.path.join(A_, "optB_out_v1")
gr3 = np.zeros(n, bool)
for i in range(3, n):
    gr3[i] = bool((np.diff(c[i - 3:i + 1]) < 0).all())


def book_trades(lo, hi, with_gr3):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; busy = -1
    for i in range(t0, min(t1 + 1, n - 1)):
        if i <= busy:
            continue
        hit = False
        for tg in ("A", "B", "C"):
            if TRIG[tg][0][i]:
                k = exit_k(i, TRIG[tg][3]); out.append((i, k, tg)); busy = k; hit = True; break
        if not hit and with_gr3 and gr3[i]:
            out.append((i, i + 1, "G")); busy = i + 1
    return out


def est(i, k, tg):
    m, md = (1.00, 7) if tg == "G" else (TRIG[tg][1], TRIG[tg][2])
    K = round(m * c[i]); T0 = (md + 2) / 365; el = (dt_[k] - dt_[i]).days
    p0 = bs_call(c[i], K, T0, skew(c[i], K, vix[i])) * 1.03; p1 = bs_call(c[k], K, max(T0 - el / 365, 0), skew(c[k], K, vix[k])) * 0.97
    return (p1 - p0) / p0


NEWT = {w: book_trades("2014-01-02", "2025-12-23", w) for w in (False, True)}
need = set()
for w in NEWT.values():
    for i, k, _ in w:
        need.update(d[i:k + 1])
Q = ds.dataset(OPT_, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def real(i, k, tg):
    m, md = (1.00, 7) if tg == "G" else (TRIG[tg][1], TRIG[tg][2])
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))]); a = float(np.atleast_1d(ch.loc[K, "ask"])[0])
    kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - a - 2 * CO) / a if np.isfinite(b) else None


ROWS = {}
for w in (False, True):
    old = [(d[i], tg, est(i, k, tg)) for i, k, tg in book_trades("1994-01-03", "2013-12-31", w)]
    new = [(d[i], tg, r) for i, k, tg in NEWT[w] for r in [real(i, k, tg)] if r is not None]
    ROWS[w] = (old, new)
    for lab, rows in (("1994-2013 estimate", old), ("2014-2025 real", new)):
        df = pd.DataFrame(rows, columns=["d", "tg", "r"])
        P(f"{'dip + GR3' if w else 'dip only'} | {lab}: " + " | ".join(f"{tg} n {len(g)} mean {g.r.mean() * 100:+.1f}% win {(g.r > 0).mean() * 100:.0f}%" for tg, g in df.groupby("tg")))
rng = np.random.default_rng(2026)


def years_of(rows):
    Y = {}
    for dd_, tg, r in rows:
        Y.setdefault(int(dd_[:4]), []).append((tg, r))
    return Y


def sim(years, fmap, npath=20000, nyr=10):
    ys = sorted(years); L = max(len(years[y]) for y in ys) or 1; draws = rng.integers(0, len(ys), (npath, nyr)); M = np.ones((len(ys), L))
    for a, y in enumerate(ys):
        for b, (tg, r) in enumerate(years[y]):
            M[a, b] = max(1 + fmap.get(tg, 0.0) * r, 0.0)
    X = M[draws].reshape(npath, nyr * L); cum = np.cumprod(X, axis=1); peak = np.maximum.accumulate(np.maximum(cum, 1.0), axis=1)
    dd = (1 - cum / peak).max(axis=1); first = cum[:, L - 1]
    fpk = np.maximum.accumulate(np.maximum(cum[:, :L], 1.0), axis=1); fdd = (1 - cum[:, :L] / fpk).max(axis=1)
    return cum[:, -1], dd, first, fdd


def summary(years, fmap, label):
    end, dd, first, fdd = sim(years, fmap)
    s = dict(label=label, one_p10=round(float(np.percentile(first, 10)) * 5000), one_p50=round(float(np.median(first)) * 5000), one_p90=round(float(np.percentile(first, 90)) * 5000),
             one_year_drop50_pct=round(float((fdd > 0.5).mean()) * 100, 1), one_year_goal_pct=round(float((first >= 11).mean()) * 100, 2),
             ten_p50=round(float(np.median(end)) * 5000), ten_drop50_pct=round(float((dd > 0.5).mean()) * 100, 1), ten_below_pct=round(float((end < 1).mean()) * 100, 1))
    P(f"  {label:44s} 1-yr $5k -> p10 ${s['one_p10']:>7,} mid ${s['one_p50']:>7,} p90 ${s['one_p90']:>8,} | 1-yr >50% drop {s['one_year_drop50_pct']:5.1f}% | "
      f"1-yr reach $55k {s['one_year_goal_pct']:5.2f}% | 10-yr mid ${s['ten_p50']:>9,} | 10-yr >50% drop {s['ten_drop50_pct']:5.1f}%")
    return s


OUT = dict(study1={}, study2={})
for era, pick in (("all years 1994-2025", lambda o, nw: o + nw), ("real quotes 2014-2025", lambda o, nw: nw)):
    P(f"\nSTUDY 1, {era}")
    for w, fmap, lab in ((False, dict(A=.15, B=.10, C=.05), "dip only 15/10/5"), (True, dict(A=.15, B=.10, C=.05, G=.05), "dip 15/10/5 + GR3 5%"),
                         (True, dict(A=.15, B=.10, C=.05, G=.10), "dip 15/10/5 + GR3 10%")):
        OUT["study1"][f"{era} | {lab}"] = summary(years_of(pick(*ROWS[w])), fmap, lab)
    # calendar-year results on real quotes, $5,000 each year (no resampling)
    if era.startswith("real"):
        for w, fmap, lab in ((False, dict(A=.15, B=.10, C=.05), "dip only"), (True, dict(A=.15, B=.10, C=.05, G=.05), "dip + GR3 5%")):
            Y = years_of(ROWS[w][1]); line = {}
            for y in sorted(Y):
                e = 5000.0
                for tg, r in Y[y]:
                    e *= max(1 + fmap.get(tg, 0) * r, 0)
                line[y] = round(e)
            OUT["study1"][f"calendar years, {lab}"] = line; P(f"  calendar years from $5,000, {lab}: {line}")
P("\nSTUDY 2, size ladder (dip-buy only, all years 1994-2025; same share for every trigger, then the chosen 15/10/5)")
Yall = years_of(ROWS[False][0] + ROWS[False][1])
for f in (0.05, 0.10, 0.15, 0.20, 0.25, 0.30, 0.40, 0.50):
    OUT["study2"][f"{int(f * 100)}% a trade"] = summary(Yall, dict(A=f, B=f, C=f), f"{int(f * 100)}% of the account a trade")
OUT["study2"]["chosen 15/10/5"] = summary(Yall, dict(A=.15, B=.10, C=.05), "chosen A 15% / B 10% / C 5%")
OUT["study2"]["fear+deep 50%, no ordinary"] = summary(Yall, dict(A=.5, B=.5, C=0), "A 50% / B 50% / C off")
json.dump(OUT, open(os.path.join(OUTD, "dip_gr3_sizing_v1.json"), "w"), indent=1, default=str); P("done")
