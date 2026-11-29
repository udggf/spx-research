"""Gemini's pre-registered dip-buy tests, run by Claude (PREREG_2026-11-25_gemini-dip-filter_v1.md). Laptop.
python -I -X utf8 optB_gemini_dip_filter_v1.py <anatomy dir>

Data, indicators, dividend handling and edge a year are the engine of optB_partY_dip_vs_continuation_v1.py / optB_partZ (copied here).
Readings of points the plan leaves open (fixed before running):
- "Decision day" t0 = the signal day (or the re-entry day for a re-entry). Close execution fills at c[t0]; next-open execution fills at
  o[t0+1]. Exits are decided at closes t > t0 and fill at that close (close mode) or at the next open (next-open mode).
- Candle-reading exit: S_init and broken are built on the decision day t0, as the plan writes them, in both modes.
- No entry decision on a day a position is closed (close mode) or while a position or a pending order exists (next-open mode),
  as in Part Z.
- A watch only exists while flat; a re-entry trade keeps the ORIGINAL skipped signal date as its signal (for false-positive tables).
- Winners are trades with return > 0, losers <= 0 (as in every earlier part).
- Mann-Whitney p: two-sided, normal approximation with tie correction (no scipy on this laptop). Rank-biserial r =
  P(loser > winner) - P(loser < winner): positive means losers have the higher value.
- days_since_50d_high: the most recent day in t-49..t whose high equals the window's maximum high.
- Each period is run on its own (fresh account), as in every earlier part; Track 1 uses the full 1994-2026 run of v1.1 (266 trades).
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); COMM = 0.009
VIXF = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"; VIX3F = r"D:\0dte\market_data\hf_gemini\cboe_vix3m_daily_pre20251103.csv"
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily_now.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div_now.csv"))
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
vol = S.volume.values.astype(float)
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = ac / c; ao, ah, al = o * fac, h * fac, l * fac; cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5); above200 = B0(ac > sma200)
EL = (20, 60, 120, 250); E = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    E[L][:L] = np.nan
pc = shift(ac, 1)
BRK = {L: B0((pc > shift(E[L], 1)) & (ac < E[L])) for L in EL}
REJ = {L: B0((pc < shift(E[L], 1)) & (ah >= E[L]) & (np.maximum(ao, ac) <= E[L])) for L in EL}
two = sum(BRK[L].astype(int) for L in EL) >= 2
v11 = book & ~two
rej2060 = REJ[20] | REJ[60]
skip12 = B0(pd.Series(rej2060.astype(float)).rolling(6, min_periods=1).max().values)


def last_true(x):
    out = np.full(n, -10 ** 6); last = -10 ** 6
    for k in range(n):
        if x[k]:
            last = k
        out[k] = last
    return out


last20, last60, last_rej = last_true(REJ[20]), last_true(REJ[60]), last_true(rej2060)
estar = np.where(last20 >= last60, 20, 60)                                       # tie -> EMA20
lost5 = sum(B0((shift(ac, 5) > shift(E[L], 5)) & (ac < E[L])).astype(int) for L in EL)
cool3 = B0(pd.Series(two.astype(float)).rolling(4, min_periods=1).max().values)    # any two-EMA break in [t-3, t]

LINES = (("v1.1 baseline", dict(skip=None)), ("v1.2 reference", dict(skip=skip12)),
         ("v1.3a re-entry body reclaim N=3", dict(skip=skip12, reentry=3, mode="body")),
         ("v1.3b re-entry body reclaim N=5", dict(skip=skip12, reentry=5, mode="body")),
         ("v1.3c re-entry green close N=5", dict(skip=skip12, reentry=5, mode="green")),
         ("v1.4a 3-day two-EMA cooldown", dict(skip=cool3)), ("v1.4b 5-day two-EMA loss", dict(skip=lost5 >= 2)),
         ("v1.5a v1.2 + candle-reading exit", dict(skip=skip12, exit="candle")),
         ("v1.5b v1.3b + candle-reading exit", dict(skip=skip12, reentry=5, mode="body", exit="candle")),
         ("v1.5c v1.1 + second-EMA exit only", dict(skip=None, exit="second")))


def run(lo, hi, cfg, nxt=False):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    skip, N, mode, xmode = cfg.get("skip"), cfg.get("reentry"), cfg.get("mode"), cfg.get("exit", "normal")
    eq, pos, T, EQ, go_in, go_out, watch, nre = 1.0, None, [], [], None, None, None, 0

    def book_trade(t, px_raw):
        nonlocal eq, pos
        i = pos["i"]; raw = (px_raw + cumDv[t] - cumDv[i] - pos["px"] - COMM) / pos["px"]; eq = pos["eq0"] * (1 + raw)
        T.append(dict(signal=d[pos["sig"]], decided=d[pos["dec"]], entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=pos["why"], kind=pos["kind"]))
        pos = None

    def new_pos(dec, sig, kind, i, px, adj):
        S0 = {L for L in EL if np.isfinite(E[L][dec - 1]) and ac[dec - 1] > E[L][dec - 1]}
        return dict(dec=dec, sig=sig, kind=kind, i=i, px=px, adj=adj, eq0=eq, S0=S0, broken={L for L in S0 if ac[dec] < E[L][dec]}, why=None)

    for t in range(t0, t1 + 1):
        if nxt and go_in is not None and pos is None:
            pos = new_pos(go_in["dec"], go_in["sig"], go_in["kind"], t, o[t], ao[t]); go_in = None
        if nxt and go_out is not None and pos is not None:
            pos["why"] = go_out; go_out = None; book_trade(t, o[t])
        done = False
        if pos is not None and t > pos["dec"] and go_out is None:
            why = None
            if ex5[t]:
                why = "normal"
            elif xmode in ("candle", "second"):
                for L in pos["S0"]:
                    if BRK[L][t]:
                        pos["broken"].add(L)
                if len(pos["broken"]) >= 2 and sum(ac[t] < E[L][t] for L in pos["broken"]) >= 2:
                    why = "second_ema"
                elif xmode == "candle" and any(REJ[L][t] for L in pos["broken"]):
                    why = "rejection"
            if why:
                if nxt:
                    if t < t1:
                        go_out = why
                else:
                    pos["why"] = why; book_trade(t, c[t]); done = True
        EQ.append(eq if pos is None else pos["eq0"] * ac[t] / pos["adj"])
        if pos is None and go_in is None and not done and t < t1:
            enter = None
            if v11[t]:
                watch = None
                if skip is not None and skip[t]:
                    if N:
                        watch = dict(t0=t, e=int(estar[t]))
                else:
                    enter = (t, t, "signal")
            elif watch is not None:
                if t > watch["t0"] + N or ex5[t] or not above200[t] or two[t]:
                    watch = None
                else:
                    ev = E[watch["e"]][t]
                    ok = (min(ao[t], ac[t]) > ev) if mode == "body" else (ac[t] > ev and ac[t] > ao[t])
                    if ok:
                        enter = (t, watch["t0"], "reentry"); watch = None; nre += 1
            if enter is not None:
                if nxt:
                    go_in = dict(dec=enter[0], sig=enter[1], kind=enter[2])
                else:
                    pos = new_pos(enter[0], enter[1], enter[2], t, c[t], ac[t])
    D = pd.DataFrame(T, columns=["signal", "decided", "entry", "exit", "raw", "exc", "why", "kind"]); Eq = pd.Series(EQ)
    dd = float((1 - Eq / Eq.cummax()).max())
    st = dict(trades=int(len(D)), reentries=int((D.kind == "reentry").sum()), E=round(float(D.exc.sum() * 100 / yrs), 2) if len(D) else 0.0,
              cagr=round(float((Eq.iloc[-1] ** (1 / yrs) - 1) * 100), 2), maxdd=round(dd * 100, 1), total=round(float((Eq.iloc[-1] - 1) * 100), 1),
              worst=round(float(D.raw.min() * 100), 2) if len(D) else 0.0, win=round(float((D.raw > 0).mean() * 100), 1) if len(D) else 0.0,
              exits=D.why.value_counts().to_dict())
    return st, D


PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"), ("P3 2016-2023", "2016-01-01", "2023-12-31"),
       ("P4 2024-20 Nov 2026", "2024-01-01", "2026-11-20"), ("R 2020-20 Nov 2026", "2020-01-01", "2026-11-20"), ("Full 1994-20 Nov 2026", "1994-01-01", "2026-11-20"))
P4 = [p[0] for p in PER[:4]]
RES, ALLT = {}, {}
for mode in ("close", "next open"):
    P(f"\n================ EXECUTION: {'SIGNAL CLOSE (primary)' if mode == 'close' else 'NEXT OPEN'} ================")
    for lab, cfg in LINES:
        key = f"{lab} | {mode}"; RES[key] = {}; ALLT[key] = {}
        P(f"\n{lab}")
        for nm, lo, hi in PER:
            s, D = run(lo, hi, cfg, nxt=(mode != "close")); RES[key][nm] = s; ALLT[key][nm] = D
            P(f"   {nm:22s} trades {s['trades']:3d} (re-entries {s['reentries']:2d}) | edge/yr {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | max drop {s['maxdd']:5.1f}%"
              f" | win {s['win']:5.1f}% | worst {s['worst']:+6.2f}% | exits {s['exits']}")
    base = RES[f"v1.1 baseline | {mode}"]
    P(f"\nREADING ({mode}): edge a year above v1.1 ({mode}) in all four periods AND worst trade no worse in any"
      + ("  [PRIMARY]" if mode == "close" else "  [comparison only]"))
    for lab, cfg in LINES[1:]:
        r = RES[f"{lab} | {mode}"]; e4 = sum(r[p]["E"] > base[p]["E"] for p in P4); w4 = all(r[p]["worst"] >= base[p]["worst"] for p in P4)
        rare = cfg.get("reentry") and r["Full 1994-20 Nov 2026"]["reentries"] < 10
        verdict = "TOO RARE TO JUDGE" if rare else ("BETTER" if e4 == 4 and w4 else "not better")
        r["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), verdict=verdict)
        P(f"   {lab:36s} edge above in {e4}/4 | worst no worse: {w4!s:5s} | 2020-now CAGR {r['R 2020-20 Nov 2026']['cagr']:+5.2f}% drop {r['R 2020-20 Nov 2026']['maxdd']:4.1f}%"
          f" | re-entries {r['Full 1994-20 Nov 2026']['reentries']} -> {verdict}")

    P(f"\nFALSE POSITIVES ({mode}): against v1.1 ({mode}) per period (by signal date)")
    for lab, cfg in LINES[1:]:
        for nm in P4 + ["R 2020-20 Nov 2026"]:
            b = ALLT[f"v1.1 baseline | {mode}"][nm]; z = ALLT[f"{lab} | {mode}"][nm]
            miss = b[~b.signal.isin(z.signal)]; w = miss[miss.raw > 0]; ls = miss[miss.raw <= 0]
            line = (f"   {lab:36s} {nm:20s} winners dropped {len(w):3d} (gave up {w.raw.sum() * 100:+6.1f}%) | losers avoided {len(ls):3d} (saved {-ls.raw.sum() * 100:+6.1f}%)")
            if cfg.get("reentry"):
                re_ = z[z.kind == "reentry"].merge(b[["signal", "raw"]], on="signal", how="left", suffixes=("", "_v11"))
                rw = re_[re_.raw_v11 > 0]; rl = re_[re_.raw_v11 <= 0]; rn = re_[re_.raw_v11.isna()]
                line += (f" | re-entries {len(re_)}: v1.1 winners recovered {len(rw)} (re-entry {rw.raw.sum() * 100:+.1f}%, v1.1 had {rw.raw_v11.sum() * 100:+.1f}%),"
                         f" v1.1 losers re-admitted {len(rl)} (re-entry {rl.raw.sum() * 100:+.1f}%, v1.1 had {rl.raw_v11.sum() * 100:+.1f}%), not a v1.1 trade {len(rn)}")
            if cfg.get("exit", "normal") != "normal":
                m = z.merge(b[["signal", "raw"]], on="signal", suffixes=("", "_v11")); ch = m[m.why != "normal"]
                line += f" | early exits {len(ch)}: saved {int((ch.raw > ch.raw_v11).sum())}, cost {int((ch.raw < ch.raw_v11).sum())} (net {(ch.raw - ch.raw_v11).sum() * 100:+.1f}%)"
            P(line)

    P(f"\nAUDIT ({mode}, full 1994-2026 runs): x = not traded; @date = bought later; [why] = non-normal exit")
    LOS = ("2022-01-18", "2023-09-20", "2023-02-17", "2023-10-19", "2020-02-25", "2024-04-15", "2020-10-27", "2020-09-18", "2025-02-24", "2025-11-14")
    WOR = ("2011-07-28", "2007-02-26", "2012-05-07", "2018-02-02", "2022-01-18", "2018-03-20", "2007-07-25", "2023-09-20", "2018-10-05", "1994-03-25",
           "2006-05-12", "2023-02-17", "1997-10-24", "1999-07-30", "1998-07-22")
    for title, lst in (("the ten 2020-now losers", LOS), ("the 15 worst v1.1 trades since 1994", WOR)):
        P(f"  {title}")
        for e in lst:
            cells = []
            for lab, _ in LINES:
                D = ALLT[f"{lab} | {mode}"]["Full 1994-20 Nov 2026"]; x = D[D.signal == e]
                if len(x):
                    r = x.iloc[0]; cells.append(f"{lab.split()[0]} {r.raw * 100:+.2f}%" + (f"@{r.entry[5:]}" if r.entry != e else "") + (f"[{r.why}]" if r.why != "normal" else ""))
                else:
                    cells.append(f"{lab.split()[0]} x")
            P(f"   {e}: " + " | ".join(cells))

# ---------------- Track 1: feature audit on the 266 v1.1 trades (close, full run)
tr = np.maximum.reduce([ah - al, np.abs(ah - pc), np.abs(al - pc)]); tr[0] = ah[0] - al[0]
atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().values
dsh = np.full(n, np.nan)
for k in range(49, n):
    w = ah[k - 49:k + 1]; m = w.max(); dsh[k] = 49 - int(np.where(w == m)[0][-1])
vix = pd.read_csv(VIXF); vix["date"] = pd.to_datetime(vix.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vmap = dict(zip(vix.date, vix.CLOSE.astype(float))); vx = np.array([vmap.get(x, np.nan) for x in d])
v3 = pd.read_csv(VIX3F); v3map = dict(zip(pd.to_datetime(v3.DATE).dt.strftime("%Y-%m-%d"), v3.CLOSE.astype(float)))
v3a = np.array([v3map.get(x, np.nan) if "2009-09-18" <= x <= "2025-10-31" else np.nan for x in d])
FEAT = {"fall_3d_atr": (shift(ac, 3) - ac) / atr, "fall_5d_atr": (shift(ac, 5) - ac) / atr, "gap_down_atr": (pc - ao) / atr,
        "close_pos_in_range": (ac - al) / np.maximum(ah - al, 1e-9), "dist_below_ema20_atr": (E[20] - ac) / atr, "dist_below_ema60_atr": (E[60] - ac) / atr,
        "days_since_50d_high": dsh, "emas_lost_5d": lost5.astype(float), "days_since_rej_20_60": np.minimum(np.arange(n) - last_rej, 20).astype(float),
        "rel_volume_20": vol / pd.Series(vol).rolling(20).mean().values, "vix_chg_1d": vx - shift(vx, 1), "vix_chg_5d": vx - shift(vx, 5), "vix_vix3m_ratio": vx / v3a}
P(f"\nVIX coverage: VIX_History {vix.date.min()} .. {vix.date.max()}; VIX3M {min(v3map)} .. {max(v3map)} (ratio used 2009-09-18 .. 2025-10-31)")
T11 = ALLT["v1.1 baseline | close"]["Full 1994-20 Nov 2026"].copy(); ix = {x: k for k, x in enumerate(d)}; T11["t"] = T11.entry.map(ix)
for f, arr in FEAT.items():
    T11[f] = arr[T11.t.values]
T11["loser"] = T11.raw <= 0; T11["half"] = np.where(T11.entry < "2020-01-01", "Discovery", "Validation")
T11.to_csv(os.path.join(OUTD, "gemini_track1_features_v1.csv"), index=False)


def mwu(x, y):
    """x = losers, y = winners. Returns (r_rankbiserial, p two-sided)."""
    x, y = np.asarray(x, float), np.asarray(y, float); n1, n2 = len(x), len(y)
    if n1 == 0 or n2 == 0:
        return np.nan, np.nan
    allv = np.concatenate([x, y]); rk = pd.Series(allv).rank().values; U1 = rk[:n1].sum() - n1 * (n1 + 1) / 2
    r = 2 * U1 / (n1 * n2) - 1
    _, cnt = np.unique(allv, return_counts=True); N_ = n1 + n2
    sig = math.sqrt(n1 * n2 / 12 * ((N_ + 1) - (cnt ** 3 - cnt).sum() / (N_ * (N_ - 1))))
    z = (U1 - n1 * n2 / 2) / sig if sig > 0 else 0.0
    return r, math.erfc(abs(z) / math.sqrt(2))


P("\nTRACK 1: losers vs winners at entry (v1.1, 266 trades). Discovery 1994-2019, Validation 2020-now. p descriptive only.")
T1 = {}
for f in FEAT:
    out = {}
    X = T11[np.isfinite(T11[f])]
    for hf in ("Discovery", "Validation"):
        Z = X[X.half == hf]; L_, W_ = Z[Z.loser][f], Z[~Z.loser][f]; r, p = mwu(L_, W_)
        out[hf] = dict(n=len(Z), n_los=len(L_), los_med=float(L_.median()), win_med=float(W_.median()), los_mean=float(L_.mean()), win_mean=float(W_.mean()),
                       r=float(r), p=float(p), sign=float(np.sign(L_.median() - W_.median())))
    Dz = X[X.half == "Discovery"]; dsgn = out["Discovery"]["sign"]
    if dsgn > 0:
        cut = float(np.percentile(Dz[f], 75)); tailf = lambda Z: Z[Z[f] >= cut]; side = f">= {cut:.3f}"  # noqa: E731
    elif dsgn < 0:
        cut = float(np.percentile(Dz[f], 25)); tailf = lambda Z: Z[Z[f] <= cut]; side = f"<= {cut:.3f}"  # noqa: E731
    else:
        tailf = None; side = "undefined"
    for hf in ("Discovery", "Validation"):
        if tailf is None:
            out[hf].update(tail_n=0, tail_los=0, tail_rate=np.nan); continue
        Tz = tailf(X[X.half == hf]); out[hf].update(tail_n=int(len(Tz)), tail_los=int(Tz.loser.sum()), tail_rate=float(Tz.loser.mean()) if len(Tz) else np.nan)
    cons = (tailf is not None and out["Discovery"]["sign"] == out["Validation"]["sign"] != 0 and all(out[hf]["tail_rate"] >= 0.40 and out[hf]["tail_los"] >= 5 for hf in out))
    out.update(side=side, consistent=bool(cons)); T1[f] = out
    for hf in ("Discovery", "Validation"):
        q = out[hf]
        P(f"   {f:22s} {hf:10s} n {q['n']:3d} (losers {q['n_los']:2d}) | median L {q['los_med']:+8.3f} W {q['win_med']:+8.3f} | mean L {q['los_mean']:+8.3f} W {q['win_mean']:+8.3f}"
          f" | r {q['r']:+.2f} p {q['p']:.3f} | tail {side}: {q['tail_los']}/{q['tail_n']} losers ({q['tail_rate'] * 100 if q['tail_n'] else float('nan'):.0f}%)")
    P(f"   {'':22s} -> CONSISTENT: {cons}")
RES["track1"] = T1
json.dump(RES, open(os.path.join(OUTD, "gemini_result_v1.json"), "w"), indent=1, default=str)
for key in ALLT:
    ALLT[key]["Full 1994-20 Nov 2026"].to_csv(os.path.join(OUTD, "gemini_trades_" + key.split(" ")[0].replace(".", "") + ("_close" if key.endswith("close") else "_nextopen") + "_v1.csv"), index=False)
P("\ndone")
