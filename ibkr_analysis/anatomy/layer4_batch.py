"""Layers 1c / 4 / 5 / 8 batch - tests C (gap fade), D (VWAP trend), E (volatility surprise momentum), F (meta-model v2
entries on SPY shares, exit choice). Rules: PREREG_2026-11-21_layers4-5-8-batch.md (+ Layer 3 prereg conventions).
python -I layer4_batch.py <spy 1m parquet> <spy_bt dir> <spy_daily.csv> <VIX_History.csv>"""
import glob
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
PARQ, BT, DAILY, VIXF = sys.argv[1:5]
QDIR = os.path.join(BT, "data")
SEAL, NM, COM, SLIP = "2026-07-10", 390, 0.0035, 0.001
PER = (("DESIGN 2022-23", "2022-01-01", "2023-12-31"), ("CONFIRM 2024-Oct25", "2024-01-01", "2025-10-31"),
       ("THIRD Nov25-Jul26", "2025-11-01", "2026-07-09"))
rng = np.random.default_rng(21)

# ---------------- panel (same construction as layer3_momentum.py) ----------------
A = pd.read_parquet(PARQ, columns=["d", "m", "open", "high", "low", "close", "volume"]); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
full_main = sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)
A = A[A.d.isin(full_main)]
Y = pd.read_csv(DAILY); Y["date"] = Y["date"].astype(str).str[:10]; Y = Y.set_index("date")
qdays = sorted(os.path.basename(f)[4:14] for f in glob.glob(os.path.join(QDIR, "spy_*.csv")))
DAYS = full_main + [d for d in qdays if d > full_main[-1] and d < SEAL]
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
        keep[i] = False; continue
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
yd = list(Y.index); yi = {d: i for i, d in enumerate(yd)}; yc = Y["close"].values
prevc = np.array([yc[yi[d] - 1] for d in DAYS])
VX = pd.read_csv(VIXF); VX["d"] = pd.to_datetime(VX["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vxd, vxv = np.array(VX["d"]), VX["CLOSE"].values
vix_prev = np.array([vxv[np.searchsorted(vxd, d) - 1] for d in DAYS])
year = np.array([d[:4] for d in DAYS])
TP = (H + L + C) / 3
VW = np.full((D, NM), np.nan)
for i in range(D):
    if third[i]:
        VW[i] = np.cumsum(C[i]) / np.arange(1, NM + 1)
    else:
        cv = np.cumsum(V[i]); VW[i] = np.where(cv > 0, np.cumsum(TP[i] * V[i]) / np.maximum(cv, 1), C[i])
print(f"days: {D} ({(~third).sum()} parquet, {third.sum()} quote days to {DAYS[-1]})")


def fill_open(i, j):                       # open of bar j (third look: last quote of minute j-1)
    return (C[i, j - 1], j - 1) if third[i] else (O[i, j], None)


def fill_close(i, j):
    return C[i, j], j


def trade(i, side, fin, fout):
    return dict(i=i, side=side, pin=fin[0], pout=fout[0], qin=fin[1], qout=fout[1])


def gross(t):
    return t["side"] * (t["pout"] / t["pin"] - 1) * 1e4


def cost(t, mult=1.0):
    return 2 * mult * (COM + SLIP) / t["pin"] * 1e4


def quotes_net(t):
    i, s = t["i"], t["side"]
    pin = ASK[i, t["qin"]] if s > 0 else BID[i, t["qin"]]
    pout = BID[i, t["qout"]] if s > 0 else ASK[i, t["qout"]]
    return s * (pout / pin - 1) * 1e4 - 2 * COM / pin * 1e4


def stats(day_bp, tr, idx):
    x = day_bp[idx]; n = len(x); tr = np.asarray(tr, float)
    sd = x.std(ddof=1) if n > 1 else np.nan
    cum = np.cumsum(x); dd = (cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min() if n else np.nan
    months = len({DAYS[i][:7] for i in idx})
    return dict(days=n, mean=x.mean() if n else np.nan, t=x.mean() / sd * np.sqrt(n) if sd and sd > 0 else np.nan,
                total=x.sum(), ntr=len(tr), pertr=tr.mean() if len(tr) else np.nan,
                win=(tr > 0).mean() if len(tr) else np.nan,
                pf=tr[tr > 0].sum() / -tr[tr < 0].sum() if (tr < 0).any() else np.nan, maxdd=dd,
                trpm=len(tr) / max(months, 1), no2best=np.sort(x)[:-2].mean() if n > 2 else np.nan)


def fmt(s):
    return (f"days {s['days']:4d} | mean {s['mean']:+6.2f} bp/day (t {s['t']:+5.2f}) | total {s['total']:+8.1f} | trades {s['ntr']:4d} "
            f"({s['trpm']:5.1f}/mo) | per trade {s['pertr']:+6.2f} | win {100 * s['win']:4.1f}% | PF {s['pf']:4.2f} | maxDD {s['maxdd']:+7.1f} | "
            f"w/o 2 best {s['no2best']:+6.2f}")


def pidx(lo, hi, mask):
    return np.array([i for i, d in enumerate(DAYS) if lo <= d <= hi and mask[i]], int)


def day_sum(trs, f):
    a = np.zeros(D)
    for t in trs:
        a[t["i"]] += f(t)
    return a


def evaluate(TR, BASE, mask, base_label, full=True, quotes=True):
    """TR, BASE: lists of trades. mask: eligible days. returns res dict for verdict."""
    res = {}
    for name, lo, hi in PER:
        idx = pidx(lo, hi, mask)
        if len(idx) == 0:
            print(f"  {name}: no days"); continue
        sel = set(idx.tolist()); T = [t for t in TR if t["i"] in sel]; B = [t for t in BASE if t["i"] in sel]
        net = lambda t: gross(t) - cost(t)
        s = stats(day_sum(T, net), [net(t) for t in T], idx); res[name] = s
        print(f"  {name:20s} actual      : " + fmt(s))
        if not full:
            continue
        s2 = stats(day_sum(T, lambda t: gross(t) - cost(t, 2)), [gross(t) - cost(t, 2) for t in T], idx); res[name + "_2x"] = s2
        print(f"  {'':20s} 2x cost     : " + fmt(s2))
        sm = stats(day_sum(T, lambda t: gross(t) - 0.71), [gross(t) - 0.71 for t in T], idx)
        print(f"  {'':20s} MES 0.71 bp : " + fmt(sm))
        sb = stats(day_sum(B, net), [net(t) for t in B], idx); res[name + "_hold"] = sb
        print(f"  {'':20s} {base_label:12s}: mean {sb['mean']:+6.2f} bp/day (t {sb['t']:+5.2f})")
        g = np.array([gross(t) for t in T]); c = np.array([cost(t) for t in T]); ti = np.array([t["i"] for t in T])
        draws = [((g * rng.choice([1, -1], len(g))) - c).sum() / len(idx) for _ in range(1000)] if len(g) else [0.0]
        res[name + "_p95"] = np.percentile(draws, 95)
        print(f"  {'':20s} random dir  : mean {np.mean(draws):+6.2f}, 95th pct {res[name + '_p95']:+6.2f} bp/day")
        for y in sorted(set(year[idx])):
            yy = idx[year[idx] == y]; sy = set(yy.tolist()); Ty = [t for t in T if t["i"] in sy]
            print(f"      {y}: " + fmt(stats(day_sum(Ty, net), [net(t) for t in Ty], yy)))
        if name.startswith("THIRD") and quotes and T:
            sq = stats(day_sum(T, quotes_net), [quotes_net(t) for t in T], idx)
            print(f"  {'':20s} REAL QUOTES : " + fmt(sq))
    return res


def verdict(res, gate_t=None, gate_need=None):
    d, c = res.get(PER[0][0]), res.get(PER[1][0])
    if d is None or c is None:
        return "FAIL (not computable)"
    ch = {"DESIGN mean > 0": d["mean"] > 0, "CONFIRM mean > 0": c["mean"] > 0, "CONFIRM t >= 2": c["t"] >= 2,
          "beats baseline": c["mean"] > res[PER[1][0] + "_hold"]["mean"], "beats random 95th": c["mean"] > res[PER[1][0] + "_p95"],
          "CONFIRM > 0 at 2x cost": res[PER[1][0] + "_2x"]["mean"] > 0}
    if gate_need is not None:
        ch[f"DESIGN gate t >= {gate_need:.2f}"] = gate_t >= gate_need
    for k, v in ch.items():
        print(f"    {k:26s}: {'yes' if v else 'NO'}")
    th = res.get(PER[2][0])
    if th is not None and np.isfinite(th["t"]):
        print(f"    third look t {th['t']:+.2f} -> {'DECAYING (below -1 SE)' if th['t'] < -1 else 'not below -1 SE'}")
    return "PASS" if all(ch.values()) else "FAIL"


def bonf(n):
    return norm.ppf(1 - 0.05 / n)


VERD = {}
base_mask = np.array([i >= 20 for i in range(D)]) & np.isfinite(prevc)

# =============== TEST C - gap fade ===============
print("\n================ TEST C - overnight gap fade (enter 9:31 open against the gap, target prior close) ================")
gap = O[:, 0] / prevc - 1
TIDX = {"12:00": 149, "15:59": 389}


def gap_trades(G, T):
    TR, BASE = [], []
    for i in np.where(base_mask & (np.abs(gap) >= G))[0]:
        s = -int(np.sign(gap[i])); fin = fill_open(i, 1); te = TIDX[T]
        hit = np.where(s * (C[i, 1:te + 1] - prevc[i]) >= 0)[0]
        j = 1 + hit[0] if len(hit) else te
        TR.append(trade(i, s, fin, fill_close(i, j))); BASE.append(trade(i, -s, fin, fill_close(i, te)))
    return TR, BASE


grid = []
d_idx = pidx(PER[0][1], PER[0][2], base_mask)
for G in (0.0025, 0.005, 0.0075):
    for T in ("12:00", "15:59"):
        TR, B = gap_trades(G, T)
        s = stats(day_sum(TR, lambda t: gross(t) - cost(t)), [gross(t) - cost(t) for t in TR if t["i"] in set(d_idx.tolist())], d_idx)
        grid.append((s["mean"], G, T, s["t"])); print(f"  DESIGN G {100 * G:.2f}% exit {T}: " + fmt(s))
_, Gb, Tb, tb = max(grid, key=lambda g: g[0])
print(f"CHOSEN on DESIGN: G {100 * Gb:.2f}%, exit {Tb}, t {tb:+.2f} (gate {bonf(6):.2f})")
TR, B = gap_trades(Gb, Tb)
res = evaluate(TR, B, base_mask, "with the gap")
VERD["C gap fade"] = verdict(res, tb, bonf(6))

# =============== TEST D - VWAP trend ===============
print("\n================ TEST D - VWAP trend (long above VWAP, short below, flips at next open; exact published rule) ================")


def vwap_trades(step):
    TR = []
    for i in np.where(base_mask)[0]:
        pos, fin = 0, None
        for j in range(step if step > 1 else 1, 389, step):
            want = int(np.sign(C[i, j] - VW[i, j]))
            if want != 0 and want != pos:
                f = fill_open(i, j + 1)
                if pos != 0:
                    TR.append(trade(i, pos, fin, f))
                pos, fin = want, f
        if pos != 0:
            TR.append(trade(i, pos, fin, fill_close(i, 389)))
    return TR


BH = [trade(i, 1, (O[i, 0], 0 if third[i] else None), fill_close(i, 389)) for i in np.where(base_mask)[0]]
for step, label in ((1, "1-min (published)"), (5, "5-min (info)"), (30, "30-min (info)")):
    print(f"\n### cadence {label}")
    TR = vwap_trades(step)
    res = evaluate(TR, BH, base_mask, "buy & hold", full=(step == 1))
    if step == 1:
        VERD["D VWAP trend"] = verdict(res)

# =============== TEST E - volatility surprise momentum ===============
print("\n================ TEST E - volatility surprise (top tercile RV 9:30-10:00 vs 20-day mean) -> first-30-min direction ================")
lr = np.diff(np.log(np.c_[O[:, :1], C[:, :30]]), axis=1)
rv30 = (lr ** 2).sum(axis=1)
ratio = np.full(D, np.nan)
for i in range(20, D):
    ratio[i] = rv30[i] / rv30[i - 20:i].mean()
dmask = np.array([PER[0][1] <= d <= PER[0][2] for d in DAYS])
cut = np.nanpercentile(ratio[dmask & base_mask], 200 / 3)
print(f"  surprise cut (DESIGN top tercile): ratio > {cut:.2f}")
dir30 = np.sign(C[:, 29] / O[:, 0] - 1)
for lab, m in (("SURPRISE days (tested)", ratio > cut), ("non-surprise days (info only)", ratio <= cut)):
    print(f"\n### {lab}")
    mk = base_mask & m & (dir30 != 0)
    TR = [trade(i, int(dir30[i]), fill_open(i, 31), fill_close(i, 389)) for i in np.where(mk)[0]]
    BL = [trade(i, 1, fill_open(i, 31), fill_close(i, 389)) for i in np.where(mk)[0]]
    res = evaluate(TR, BL, base_mask, "always long", full=lab.startswith("SURPRISE"))
    if lab.startswith("SURPRISE"):
        VERD["E vol surprise"] = verdict(res)

# =============== TEST F - meta-model v2 entries on SPY shares ===============
print("\n================ TEST F - meta-model v2 entries (frozen) on SPY shares, exit choice ================")
MT = pd.read_csv(os.path.join(BT, sys.argv[5] if len(sys.argv) > 5 else "meta_model_v2_trades.csv")); MT["src"] = "oos"
MQ = pd.read_csv(os.path.join(BT, sys.argv[6] if len(sys.argv) > 6 else "meta_model_v2_bidask_trades.csv")); MQ["src"] = "third"
M = pd.concat([MT[["day", "m", "right", "hold", "pnl", "src"]], MQ[["day", "m", "right", "hold", "pnl", "src"]]])
M = M[M.day.isin(di)].reset_index(drop=True)
print(f"  entries found in panel: {len(M)} ({(M.src == 'oos').sum()} OOS 2023-25, {(M.src == 'third').sum()} third look)")
sig60 = vix_prev / 100 / np.sqrt(252) * np.sqrt(60 / 390) * 1e4          # bp
EXITS = {"F0 own hold": ("own", None), "F1 time 20": ("time", 20), "F2 time 60": ("time", 60), "F3 time 90": ("time", 90),
         "F4 TB 1/1 sd": ("tb", (1, 1)), "F5 TB 1/2 sd": ("tb", (1, 2)), "F6 TB 0.5/1.5 sd": ("tb", (0.5, 1.5))}


def meta_trades(ex, flip=False):
    kind, par = EXITS[ex]; TR = []
    for r in M.itertuples():
        i = di[r.day]; s = 1 if r.right == "C" else -1
        s = -s if flip else s
        j0 = int(r.m) + 1
        if j0 > 388:
            continue
        fin = fill_open(i, j0)
        if kind == "own":
            j = min(int(r.m) + int(r.hold), 389)
        elif kind == "time":
            j = min(int(r.m) + par, 389)
        else:
            te = min(int(r.m) + 60, 389); seg = s * (C[i, j0:te + 1] / fin[0] - 1) * 1e4
            hit = np.where((seg <= -par[0] * sig60[i]) | (seg >= par[1] * sig60[i]))[0]
            j = j0 + hit[0] if len(hit) else te
        TR.append(trade(i, s, fin, fill_close(i, j)))
    return TR


emask = np.zeros(D, bool); emask[[di[d] for d in M.day]] = True
year_of = lambda lo, hi: np.array([i for i in np.where(emask)[0] if lo <= DAYS[i] <= hi], int)
F_PER = (("DESIGN 2023", "2023-01-01", "2023-12-31"), ("CONFIRM 2024-25", "2024-01-01", "2025-10-31"),
         ("THIRD Nov25-Jul26", "2025-11-01", "2026-07-09"))
fgrid = []
for ex in EXITS:
    TR = meta_trades(ex); idx = year_of(F_PER[0][1], F_PER[0][2]); sel = set(idx.tolist())
    T = [t for t in TR if t["i"] in sel]
    s = stats(day_sum(T, lambda t: gross(t) - cost(t)), [gross(t) - cost(t) for t in T], idx)
    fgrid.append((s["mean"], ex, s["t"])); print(f"  DESIGN 2023 {ex:17s}: " + fmt(s))
_, exb, tfb = max(fgrid, key=lambda g: g[0])
print(f"CHOSEN on DESIGN 2023: {exb}, t {tfb:+.2f} (gate {bonf(7):.2f})")
PER_SAVE = PER
PER = F_PER
TR = meta_trades(exb); BL = [dict(t, side=1) for t in TR]
res = evaluate(TR, BL, emask, "always long")
VERD["F meta-model on SPY shares"] = verdict(res, tfb, bonf(7))
opt = M.assign(y=M.day.str[:4]).groupby("y").pnl.agg(["size", "mean"])
print("  for comparison, the same entries as 0DTE options ($ per contract, earlier estimate / real quotes):")
print("   " + opt.round(2).to_string().replace("\n", "\n   "))
PER = PER_SAVE

print("\n================ BATCH VERDICTS ================")
for k, v in VERD.items():
    print(f"  {k:28s}: {v}")
