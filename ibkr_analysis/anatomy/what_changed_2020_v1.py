"""What changed around 2020 for call buyers (PREREG_2026-11-25_what-changed-2020-calls_v1.md). Laptop.
py -3.14 -I -X utf8 what_changed_2020_v1.py <anatomy dir>
"""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); RD = os.path.join(A, "rev0_mm")
P = lambda *a: print(*a, flush=True)  # noqa: E731

# ---- daily SPY (dividend-adjusted) + VIX ----
S = pd.read_csv(os.path.join(OUTD, "stitched_daily_now.csv")); S["date"] = S.date.astype(str).str[:10]
dv = pd.read_csv(os.path.join(OUTD, "stitched_div_now.csv"))
d = S.date.values; c = S.close.values.astype(float); n = len(d); Dv = np.zeros(n)
for e, am in zip(dv.ex_date, dv.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
lr = np.r_[np.nan, np.log(ac[1:] / ac[:-1])]
rv20 = pd.Series(lr).rolling(20).std().values * np.sqrt(252) * 100
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
M = rv20 / vix
DI = {x: i for i, x in enumerate(d)}
base = (d >= "1994-01-03") & (d <= "2013-12-31") & np.isfinite(M)
CUT = float(np.median(M[base]))
P(f"CUT (median RV20 / VIX, 1994-2013, {base.sum()} days): {CUT:.3f}")

# ---- Part A2: daily, by year ----
P("\nPART A2 - daily, by year: mean RV20 | mean VIX | mean RV20/VIX | share of days 'cheap' (M >= cut)")
yrs = np.array([x[:4] for x in d]); A2 = {}
for y in sorted(set(yrs)):
    m = (yrs == y) & np.isfinite(M)
    if y < "2005" or not m.sum():
        continue
    A2[y] = dict(rv20=round(float(np.mean(rv20[m])), 1), vix=round(float(np.mean(vix[m])), 1), ratio=round(float(np.mean(M[m])), 3), cheap=round(float(np.mean(M[m] >= CUT) * 100)))
    P(f"   {y}: RV20 {A2[y]['rv20']:5.1f} | VIX {A2[y]['vix']:5.1f} | ratio {A2[y]['ratio']:.3f} | cheap {A2[y]['cheap']:3d}%")

# ---- Part A1: same day, by year ----
pan = pd.read_parquet(os.path.join(RD, "in", "spy_1m_2016_2023_panel.parquet"), columns=["d", "m", "close"]); pan["d"] = pan.d.astype(str)
PC = pan.pivot_table(index="d", columns="m", values="close")
rows = []
for f in sorted(glob.glob(os.path.join(RD, "in", "opra_0dte", "*.parquet"))):
    day = os.path.basename(f)[:10]
    if day not in PC.index or 599 not in PC.columns or 954 not in PC.columns:
        continue
    s10, s1555 = PC.at[day, 599], PC.at[day, 954]
    if not (np.isfinite(s10) and np.isfinite(s1555)):
        continue
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        continue
    ts = q.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values - 570
    sym = q.symbol.astype(str); right = sym.str[12].values; K = sym.str[13:21].astype(int).values / 1000
    q = pd.DataFrame(dict(si=si, right=right, K=K, b=q.bid_px_00.values, a=q.ask_px_00.values))
    q = q[(q.K % 1 == 0)]
    k0 = q.K.values[np.argmin(np.abs(q.K.values - s10))] if len(q) else np.nan

    def px(r, t, col):
        x = q[(q.right == r) & (q.K == k0) & (q.si == t)][col]
        return float(x.iloc[0]) if len(x) and np.isfinite(x.iloc[0]) else np.nan
    cm = (px("C", 30, "b") + px("C", 30, "a")) / 2; pm = (px("P", 30, "b") + px("P", 30, "a")) / 2
    ca, cb = px("C", 31, "a"), px("C", 385, "b")
    rows.append(dict(day=day, year=day[:4], straddle=cm + pm, move=abs(s1555 - s10), spot=s10,
                     call_r=(cb - ca - 0.014) / ca if np.isfinite(ca) and np.isfinite(cb) and ca >= 0.05 else np.nan))
A1 = pd.DataFrame(rows)
P("\nPART A1 - same day (0DTE), by year: days | ATM straddle at 10:00 (% of spot) | |SPY move| 10:00-15:55 (% of spot) | realised / priced | ATM call 10:00 -> 15:55 mean net")
A1r = {}
for y, g in A1.groupby("year"):
    g = g.dropna(subset=["straddle"])
    st, mv = (g.straddle / g.spot * 100).mean(), (g.move / g.spot * 100).mean()
    A1r[y] = dict(days=int(len(g)), straddle_pct=round(float(st), 3), move_pct=round(float(mv), 3), ratio=round(float(mv / st), 3), call=round(float(g.call_r.mean() * 100), 1))
    P(f"   {y}: {len(g):4d} days | straddle {st:.3f}% | move {mv:.3f}% | ratio {mv / st:.3f} | ATM call {A1r[y]['call']:+.1f}%")

# ---- Part A3 + B: dip-buy calls ----
T = pd.read_csv(os.path.join(OUTD, "optB_partAN_trades_v1.csv"))
CELLS = [f"{v} | all | {cn}" for v in ("v1.1", "v1.2") for cn in ("1.00x >=7d", "0.99x >=21d")]
P("\nPART A3 - dip-buy calls, by year: SPY move signal -> exit (%) | premium at the ask (% of spot) | move / premium | call mean")
A3 = {}
for cell in CELLS:
    g = T[T.line == cell].copy(); g["i"] = g.signal.map(DI); g["x"] = g.exit.map(DI)
    g["move"] = (ac[g.x.values] / ac[g.i.values] - 1) * 100; g["prem"] = g.ask / c[g.i.values] * 100; g["M"] = M[g.i.values]; g["year"] = g.signal.str[:4]
    A3[cell] = g
    if cell.endswith(">=7d"):
        P(f"  {cell}")
        for y, h in g.groupby("year"):
            P(f"     {y}: n {len(h):2d} | move {h.move.mean():+.2f}% | premium {h.prem.mean():.2f}% | ratio {h.move.mean() / h.prem.mean():+.2f} | call {h.r.mean() * 100:+6.1f}%")
# reversal calls: M at the PREVIOUS close
R = pd.read_csv(os.path.join(OUTD, "rev0", "trades_R_main_ATM_E1.csv")); R = R[R.dir > 0].copy(); R["date"] = R.date.astype(str)
R["M"] = [M[DI[x] - 1] if x in DI else np.nan for x in R.date]; R["signal"] = R.date

P(f"\nPART B - cheap (M >= {CUT:.3f}) vs dear signals: mean call return (n) per half")
RES = {}; sep_n = 0; cheap_pos_n = 0
for cell, g, halves in [(c_, A3[c_], (("2014-19", "2014", "2019-12-31"), ("2020-25", "2020", "2025-12-31"))) for c_ in CELLS] + \
        [("reversal R_main ATM E1 calls", R, (("2016-19", "2016", "2019-12-31"), ("2020-23", "2020", "2023-12-31")))]:
    out = {}; sep = True; cpos = True
    for nm, a, b in halves:
        h = g[(g.signal >= a) & (g.signal <= b) & np.isfinite(g.M)]
        ch, de = h[h.M >= CUT].r, h[h.M < CUT].r
        out[nm] = dict(cheap=round(float(ch.mean() * 100), 1) if len(ch) else None, n_cheap=int(len(ch)), dear=round(float(de.mean() * 100), 1) if len(de) else None, n_dear=int(len(de)))
        ok = len(ch) >= 8 and len(de) >= 8 and ch.mean() > de.mean()
        sep &= bool(ok); cpos &= bool(len(ch) >= 8 and ch.mean() > 0)
    out["separates"], out["cheap_pos_both"] = sep, cpos; RES[cell] = out; sep_n += sep; cheap_pos_n += cpos
    P(f"   {cell:34s} " + " | ".join(f"{nm}: cheap {o['cheap']}% ({o['n_cheap']}) vs dear {o['dear']}% ({o['n_dear']})" for nm, o in out.items() if isinstance(o, dict))
      + f" -> separates {sep}, cheap > 0 in both {cpos}")
conf = sep_n >= 4 and cheap_pos_n >= 3
P(f"\nREADING (fixed): separates in {sep_n}/5 cells, cheap > 0 in both halves in {cheap_pos_n}/5 -> CONFIRMED: {conf}")
json.dump(dict(cut=CUT, A1=A1r, A2=A2, B=RES, confirmed=conf), open(os.path.join(OUTD, "what_changed_2020_result_v1.json"), "w"), indent=1)
P("done")
