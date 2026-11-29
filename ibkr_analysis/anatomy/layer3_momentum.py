"""Layer 3 - momentum. Test A (late-session rest-of-day momentum, Gemini rule 1) and Test B (Noise Area + VWAP,
Zarattini et al. 2024), exactly as in PREREG_2026-11-21_layer3-momentum.md (incl. the clarifications written before the run).
python -I layer3_momentum.py <spy 1m parquet> <spy_bt data dir> <spy_daily.csv> <VIX_History.csv>"""
import glob
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, QDIR, DAILY, VIXF = sys.argv[1:5]
SEAL = "2026-07-10"
NM = 390
COM, SLIP = 0.0035, 0.001                      # $/share per side
PER = (("DESIGN 2022-23", "2022-01-01", "2023-12-31"), ("CONFIRM 2024-Oct25", "2024-01-01", "2025-10-31"),
       ("THIRD Nov25-Jul26", "2025-11-01", "2026-07-09"))
rng = np.random.default_rng(11)

# ---------------- panel ----------------
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
full_main = sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)
A = A[A.d.isin(full_main)]
Y = pd.read_csv(DAILY); Y["date"] = Y["date"].astype(str).str[:10]; Y = Y.set_index("date")
qfiles = sorted(glob.glob(os.path.join(QDIR, "spy_*.csv")))
qdays = [os.path.basename(f)[4:14] for f in qfiles]
qdays = [d for d in qdays if d < SEAL]
DAYS = full_main + [d for d in qdays if d > full_main[-1]]
D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
O, H, L, C, V = (np.full((D, NM), np.nan) for _ in range(5))
BID, ASK = np.full((D, NM), np.nan), np.full((D, NM), np.nan)
ri, mi = A.d.map(di).values, A.m.values - 570
for g, c in ((O, "open"), (H, "high"), (L, "low"), (C, "close"), (V, "volume")):
    g[ri, mi] = A[c].values
third = np.zeros(D, bool); keep = np.ones(D, bool)
for d in DAYS[len(full_main):]:
    i = di[d]; third[i] = True
    q = pd.read_csv(os.path.join(QDIR, f"spy_{d}.csv")).set_index("minute")
    if 959 not in q.index or d not in Y.index:
        keep[i] = False; continue                                  # half day or no daily row
    q = q.reindex(range(570, 960)).ffill().bfill()
    BID[i], ASK[i] = q.bid.values, q.ask.values
    C[i] = (q.bid.values + q.ask.values) / 2
    O[i, 1:] = C[i, :-1]; O[i, 0] = Y.loc[d, "open"]
    H[i], L[i] = np.maximum(O[i], C[i]), np.minimum(O[i], C[i])
DAYS = [d for d, k in zip(DAYS, keep) if k]
O, H, L, C, V, BID, ASK, third = (x[keep] for x in (O, H, L, C, V, BID, ASK, third))
D = len(DAYS); di = {d: i for i, d in enumerate(DAYS)}
for g in (O, H, L, C):
    g[:] = pd.DataFrame(g.T).ffill().bfill().values.T
V[~third] = np.nan_to_num(V[~third])
print(f"days: {D} full days ({(~third).sum()} parquet to {DAYS[int((~third).sum()) - 1]}, {third.sum()} quote days to {DAYS[-1]})")

# daily context (Yahoo daily, prior values only)
yd = list(Y.index); yi = {d: i for i, d in enumerate(yd)}
yc = Y["close"].values; yret = np.r_[np.nan, yc[1:] / yc[:-1] - 1]
prevc = np.array([yc[yi[d] - 1] for d in DAYS])
sig20 = np.array([np.std(yret[yi[d] - 20:yi[d]], ddof=1) for d in DAYS])
VX = pd.read_csv(VIXF); VX["d"] = pd.to_datetime(VX["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
VX = VX.set_index("d")["CLOSE"]
vxd = np.array(VX.index); vxv = VX.values
vix_prev, vix_med = np.full(D, np.nan), np.full(D, np.nan)
for i, d in enumerate(DAYS):
    j = np.searchsorted(vxd, d) - 1                                # last VIX close strictly before day d
    if j >= 59:
        vix_prev[i] = vxv[j]; vix_med[i] = np.median(vxv[j - 59:j + 1])
year = np.array([d[:4] for d in DAYS])
ix = lambda m: m - 570


def costbp(px, mult=1.0):
    return 2 * mult * (COM + SLIP) / px * 1e4


# ---------------- stats ----------------
def stats(day_bp, trades_bp, days_idx):
    x = day_bp[days_idx]; n = len(x)
    tr = np.asarray(trades_bp, float)
    mean = x.mean(); sd = x.std(ddof=1); t = mean / sd * np.sqrt(n) if sd > 0 else np.nan
    cum = np.cumsum(x); dd = (cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min()
    xs = np.sort(x)[:-2] if n > 2 else x
    months = len({DAYS[i][:7] for i in days_idx})
    return dict(days=n, tdays=int((x != 0).sum()), mean=mean, t=t, se=sd / np.sqrt(n), total=x.sum(), ntr=len(tr),
                pertr=tr.mean() if len(tr) else np.nan, win=(tr > 0).mean() if len(tr) else np.nan,
                pf=tr[tr > 0].sum() / -tr[tr < 0].sum() if (tr < 0).any() else np.nan, maxdd=dd,
                trpm=len(tr) / max(months, 1), no2best=xs.mean())


def fmt(s):
    return (f"days {s['days']:4d} | trade days {s['tdays']:4d} | mean {s['mean']:+6.2f} bp/day (t {s['t']:+5.2f}) | total {s['total']:+8.1f} bp | "
            f"trades {s['ntr']:4d} ({s['trpm']:4.1f}/mo) | per trade {s['pertr']:+6.2f} | win {100 * s['win']:4.1f}% | PF {s['pf']:4.2f} | "
            f"maxDD {s['maxdd']:+7.1f} | w/o 2 best {s['no2best']:+6.2f}")


def pidx(lo, hi):
    return np.array([i for i, d in enumerate(DAYS) if lo <= d <= hi])


# =============== TEST A ===============
print("\n================ TEST A - late-session rest-of-day momentum (15:31 -> 15:59) ================")
p1530, p1500 = C[:, ix(929)], C[:, ix(899)]
rROD, r12 = p1530 / prevc - 1, p1530 / p1500 - 1
cumv = np.where(third, np.nan, np.nansum(V[:, :ix(930)], axis=1))
vmed, sstd = np.full(D, np.nan), np.full(D, np.nan)
r30last = C[:, ix(959)] / C[:, ix(929)] - 1
for i in range(20, D):
    if not third[i]:
        vmed[i] = np.median(cumv[i - 20:i])
    sstd[i] = np.std(r30last[i - 20:i], ddof=1)
elig = np.isfinite(sig20) & np.isfinite(sstd) & np.isfinite(vix_prev)


def outcome(i, side, quotes=False):
    """net bp of a side (+1/-1) trade on day i, entry 15:31 open, catastrophe stop, exit 15:59 close. quotes: real bid/ask."""
    if quotes:
        ent = ASK[i, ix(930)] if side > 0 else BID[i, ix(930)]
    else:
        ent = C[i, ix(930)] if third[i] else O[i, ix(931)]
    path = C[i, ix(931):ix(959)]
    hit = np.where(side * (path / ent - 1) <= -1.5 * sstd[i])[0]
    k = ix(931) + hit[0] if len(hit) else ix(959)
    if quotes:
        ex = BID[i, k] if side > 0 else ASK[i, k]
        return side * (ex / ent - 1) * 1e4 - 2 * COM / ent * 1e4, side * (ex / ent - 1) * 1e4
    return side * (C[i, k] / ent - 1) * 1e4, None


GL = np.full(D, np.nan); GS = np.full(D, np.nan); HOLD = np.full(D, np.nan)
for i in np.where(elig)[0]:
    GL[i] = outcome(i, 1)[0]; GS[i] = outcome(i, -1)[0]
    ent = C[i, ix(930)] if third[i] else O[i, ix(931)]
    HOLD[i] = (C[i, ix(959)] / ent - 1) * 1e4
CST = np.array([costbp(C[i, ix(929)]) for i in range(D)])


def variant_A(k, F):
    sig = elig & (np.abs(rROD) >= k * sig20) & (np.sign(rROD) == np.sign(r12))
    if F == "volume":
        sig &= (cumv >= vmed)                                       # NaN in the third look -> False
    elif F == "vix":
        sig &= (vix_prev > vix_med)
    side = np.sign(rROD)
    gross = np.where(side > 0, GL, GS)
    return sig, side, gross


def run_A(sig, side, gross, idx, mult=1.0, cost=None):
    cost = CST * mult if cost is None else cost
    day = np.zeros(D); day[sig] = (gross - cost)[sig]
    tr = day[idx][sig[idx]]
    return day, tr


D_IDX, C_IDX, T_IDX = (pidx(lo, hi) for _, lo, hi in PER)
grid = []
print("\nDESIGN grid (2022-23), net of SPY share cost:")
for F in ("none", "volume", "vix"):
    for k in (0.50, 0.75, 1.00, 1.25):
        sig, side, gross = variant_A(k, F)
        day, tr = run_A(sig, side, gross, D_IDX)
        s = stats(day, tr, D_IDX); grid.append((s["mean"], k, F, s))
        print(f"  k {k:.2f} filter {F:6s}: {fmt(s)}")
best = max(grid, key=lambda g: g[0]); _, kb, Fb, sb = best
print(f"\nCHOSEN on DESIGN: k {kb:.2f}, filter {Fb}; DESIGN t {sb['t']:+.2f} (needs >= 2.6 for 12 tries)")
gateA = sb["t"] >= 2.6
if not gateA:
    print("  -> Test A STOPS AT DESIGN (prereg). Later periods below are information only; verdict already FAIL.")
sig, side, gross = variant_A(kb, Fb)
resA = {}
for (name, lo, hi), idx in zip(PER, (D_IDX, C_IDX, T_IDX)):
    print(f"\n-- {name} --")
    if name.startswith("THIRD") and Fb == "volume":
        print("  n/a: volume filter not computable in the third look (no volume)"); continue
    day, tr = run_A(sig, side, gross, idx); s = stats(day, tr, idx); resA[name] = s
    print("  actual (SPY cost)     : " + fmt(s))
    d2, t2 = run_A(sig, side, gross, idx, 2.0); s2 = stats(d2, t2, idx); resA[name + "_2x"] = s2
    print("  actual (2x cost)      : " + fmt(s2))
    dm, tm = run_A(sig, side, gross, idx, cost=np.full(D, 0.71)); print("  actual (MES 0.71 bp)  : " + fmt(stats(dm, tm, idx)))
    hold = np.zeros(D); hold[sig] = (HOLD - CST)[sig]
    sh = stats(hold, hold[idx][sig[idx]], idx); resA[name + "_hold"] = sh
    print(f"  always long same days : mean {sh['mean']:+6.2f} bp/day")
    tidx = idx[sig[idx]]
    draws = []
    for _ in range(1000):
        rs = rng.choice([1, -1], len(tidx))
        g = np.where(rs > 0, GL[tidx], GS[tidx]) - CST[tidx]
        draws.append(g.sum() / len(idx))
    p95 = np.percentile(draws, 95); resA[name + "_p95"] = p95
    print(f"  random direction      : mean of means {np.mean(draws):+6.2f}, 95th pct {p95:+6.2f} bp/day")
    for y in sorted(set(year[idx])):
        yi_ = idx[year[idx] == y]; dy, ty = run_A(sig, side, gross, yi_)
        print(f"    {y}: {fmt(stats(dy, ty, yi_))}")
    if name.startswith("THIRD"):
        dq = np.zeros(D); trs = []
        for i in tidx:
            net, _ = outcome(i, int(side[i]), quotes=True); dq[i] = net; trs.append(net)
        print("  REAL QUOTES (ask in / bid out + commission): " + fmt(stats(dq, trs, idx)))


def verdict(res, name_c, name_t, gate=True):
    c, d = res.get(name_c), res.get(PER[0][0])
    if c is None or d is None:
        return "FAIL (not computable)"
    checks = {"DESIGN mean > 0": d["mean"] > 0, "CONFIRM mean > 0": c["mean"] > 0, "CONFIRM t >= 2": c["t"] >= 2.0,
              "beats baseline": c["mean"] > res[name_c + "_hold"]["mean"], "beats random 95th": c["mean"] > res[name_c + "_p95"],
              "CONFIRM > 0 at 2x cost": res[name_c + "_2x"]["mean"] > 0}
    if not gate:
        checks["design gate"] = False
    for k_, v in checks.items():
        print(f"    {k_:24s}: {'yes' if v else 'NO'}")
    th = res.get(name_t)
    if th is not None:
        print(f"    third look t {th['t']:+.2f} -> {'DECAYING (below -1 SE)' if th['t'] < -1 else 'not below -1 SE'}")
    return "PASS" if all(checks.values()) else "FAIL"


print("\nTEST A VERDICT:")
vA = verdict(resA, PER[1][0], PER[2][0], gateA)
print(f"  => TEST A: {vA}")

# =============== TEST B ===============
print("\n================ TEST B - Noise Area + VWAP trailing stop (1x, exact rules) ================")
O930 = O[:, 0]
mv = np.abs(C / O930[:, None] - 1)
SIG = np.full((D, NM), np.nan)
for i in range(14, D):
    SIG[i] = mv[i - 14:i].mean(axis=0)
UB = np.maximum(O930, prevc)[:, None] * (1 + SIG); LB = np.minimum(O930, prevc)[:, None] * (1 - SIG)
TP = (H + L + C) / 3
VW = np.full((D, NM), np.nan)
for i in range(D):
    if third[i]:
        VW[i] = np.cumsum(C[i]) / np.arange(1, NM + 1)              # flagged: time-weighted mid (no volume)
    else:
        cv = np.cumsum(V[i]); VW[i] = np.where(cv > 0, np.cumsum(TP[i] * V[i]) / np.maximum(cv, 1), C[i])


def day_B(i, marks, quotes=False, mult=1.0, flip=None):
    """returns list of (net bp, gross bp) per trade on day i. flip: optional array of +-1 to randomise trade direction."""
    pos, ent, out, n, just = 0, 0.0, [], 0, 0

    def fill(j, side_buy):
        if quotes:
            return ASK[i, j] if side_buy else BID[i, j]
        return C[i, j] if third[i] else O[i, j + 1]

    def close_trade(px):
        nonlocal n
        s = pos if flip is None else pos * flip[n]
        g = s * (px / ent - 1) * 1e4
        c = 2 * COM / ent * 1e4 if quotes else costbp(ent, mult)
        out.append((g - c, g)); n += 1

    for j in marks:
        c = C[i, j]; just = 0
        if pos == 1 and c < max(UB[i, j], VW[i, j]):
            close_trade(fill(j, False)); pos, just = 0, 1
        elif pos == -1 and c > min(LB[i, j], VW[i, j]):
            close_trade(fill(j, True)); pos, just = 0, -1
        if pos == 0:
            if c > UB[i, j] and just != 1:
                pos, ent = 1, fill(j, True)
            elif c < LB[i, j] and just != -1:
                pos, ent = -1, fill(j, False)
    if pos != 0:
        px = (BID[i, ix(959)] if pos > 0 else ASK[i, ix(959)]) if quotes else C[i, ix(959)]
        close_trade(px)
    return out


MARKS = {"30-min (published)": [ix(m) for m in range(599, 930, 30)],
         "5-min (info)": [ix(m) for m in range(574, 955, 5)],
         "1-min (info)": list(range(ix(570), ix(955)))}
eligB = np.isfinite(SIG[:, 0]) & np.isfinite(prevc)
resB = {}
for mname, marks in MARKS.items():
    print(f"\n### cadence {mname}")
    TR = {i: day_B(i, marks) for i in np.where(eligB)[0]}
    for (name, lo, hi), idx in zip(PER, (D_IDX, C_IDX, T_IDX)):
        idx = idx[eligB[idx]]
        day = np.zeros(D); trs = []
        for i in idx:
            day[i] = sum(t[0] for t in TR[i]); trs += [t[0] for t in TR[i]]
        s = stats(day, trs, idx)
        print(f"  {name:20s} actual      : " + fmt(s))
        if not mname.startswith("30"):
            continue
        resB[name] = s
        d2 = np.zeros(D); t2 = []
        for i in idx:
            r = day_B(i, marks, mult=2.0); d2[i] = sum(t[0] for t in r); t2 += [t[0] for t in r]
        resB[name + "_2x"] = stats(d2, t2, idx); print(f"  {'':20s} 2x cost     : " + fmt(resB[name + "_2x"]))
        dm = np.zeros(D); tm = []
        for i in idx:
            r = TR[i]; dm[i] = sum(t[1] - 0.71 for t in r); tm += [t[1] - 0.71 for t in r]
        print(f"  {'':20s} MES 0.71 bp : " + fmt(stats(dm, tm, idx)))
        bh = np.zeros(D); bh[idx] = (C[idx, ix(959)] / O930[idx] - 1) * 1e4 - CST[idx]
        resB[name + "_hold"] = stats(bh, bh[idx], idx); print(f"  {'':20s} buy & hold  : mean {resB[name + '_hold']['mean']:+6.2f} bp/day")
        draws = []
        for _ in range(1000):
            tot = 0.0
            for i in idx:
                if TR[i]:
                    g = np.array([t[1] for t in TR[i]]); net = np.array([t[0] for t in TR[i]])
                    tot += (net - g + g * rng.choice([1, -1], len(g))).sum()
            draws.append(tot / len(idx))
        resB[name + "_p95"] = np.percentile(draws, 95)
        print(f"  {'':20s} random dir  : mean {np.mean(draws):+6.2f}, 95th pct {resB[name + '_p95']:+6.2f} bp/day")
        for y in sorted(set(year[idx])):
            yy = idx[year[idx] == y]; ty = [t[0] for i in yy for t in TR[i]]
            print(f"      {y}: {fmt(stats(day, ty, yy))}")
        if name.startswith("THIRD"):
            dq = np.zeros(D); tq = []
            for i in idx:
                r = day_B(i, marks, quotes=True); dq[i] = sum(t[0] for t in r); tq += [t[0] for t in r]
            print(f"  {'':20s} REAL QUOTES : " + fmt(stats(dq, tq, idx)) + "  [VWAP = time-weighted mid here]")

print("\nTEST B VERDICT (30-min published cadence):")
vB = verdict(resB, PER[1][0], PER[2][0])
print(f"  => TEST B: {vB}")
