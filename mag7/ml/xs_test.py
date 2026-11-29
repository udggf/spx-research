"""PREREG_2026-11-19_cross-section-g1-g3.md: G1 (RV vs IV), G2 (IV term slope), G3 (earnings sell-through). Train only.
Reads mag7/ml/xs_agg/<TICKER>.parquet (built by xs_build.py; trade dates <= 2023-06-30)."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ML = Path(__file__).parent; AGG = ML / "xs_agg"
SL, FEE, END = 0.02, 0.65, pd.Timestamp("2023-06-30")
U = pd.read_csv("D:/0dte/mag7/data/universe_200.csv")
EA = pd.read_csv("D:/0dte/mag7/data/earnings_broad.csv"); EA = EA[EA.kind == "earnings"]
EA["fd"] = pd.to_datetime(EA.filing_date)
s = pd.read_parquet(r"D:\0dte\two_tier\ml\spy_stock_to2023.parquet", columns=["ts"])
dd = s.ts.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()
nb = dd.value_counts(); DAYS = pd.DatetimeIndex(sorted(nb[nb >= 200].index)); DAYS = DAYS[(DAYS >= "2021-10-01") & (DAYS <= END)]
POS = {d: i for i, d in enumerate(DAYS)}

# weekly entry days: Wednesday, else Tuesday
ENTRY = []
for _, g in pd.Series(DAYS, index=DAYS).groupby(DAYS.to_period("W-SUN")):
    w = [d for d in g if d.dayofweek == 2] or [d for d in g if d.dayofweek == 1]
    if w:
        ENTRY.append(w[0])


def pairs(A, col):
    """(d, expiry) -> parity ATM strike K, C, P, F from column col."""
    x = A[A[col].notna()].pivot_table(index=["d", "expiry", "strike"], columns="right", values=col, aggfunc="last")
    if "C" not in x or "P" not in x:
        return pd.DataFrame()
    x = x.dropna(subset=["C", "P"]).reset_index(); x["gap"] = (x.C - x.P).abs()
    x = x.loc[x.groupby(["d", "expiry"]).gap.idxmin()]
    x["F"] = x.strike + x.C - x.P
    return x.set_index(["d", "expiry"])[["strike", "C", "P", "F"]]


def leg_net_buy(c, p, xc, xp, slip=SL, pct=False):
    if pct:
        cost = c * 105 + FEE + p * 105 + FEE
        proc = sum((v * 95 - FEE) if v * 0.95 >= 0.05 else 0.0 for v in (xc, xp))
    else:
        cost = (c + slip) * 100 + FEE + (p + slip) * 100 + FEE
        proc = sum(((v - slip) * 100 - FEE) if v - slip >= 0.05 else 0.0 for v in (xc, xp))
    return proc / cost - 1


def leg_net_sell(c, p, xc, xp, slip=SL, pct=False):   # seller's return on the credit received
    if pct:
        cred = c * 95 - FEE + p * 95 - FEE
        back = sum((v * 105 + FEE) if v >= 0.05 else 0.0 for v in (xc, xp))
    else:
        cred = (c - slip) * 100 - FEE + (p - slip) * 100 - FEE
        back = sum(((v + slip) * 100 + FEE) if v >= 0.05 else 0.0 for v in (xc, xp))
    return (cred - back) / cred if cred > 0 else np.nan


wk_rows, g3_rows, cnt = [], [], {"g12 ticker-weeks": 0, "no short/long straddle": 0, "earnings inside": 0, "split": 0,
                                  "no exit": 0, "no RV": 0, "g3 events": 0, "g3 no entry": 0, "g3 no exit": 0}
for t in U.ticker:
    f = AGG / f"{t}.parquet"
    if not f.exists():
        continue
    A = pd.read_parquet(f)
    P15 = pairs(A, "c1545")
    if not len(P15):
        continue
    P15 = P15.reset_index(); P15["dte"] = (P15.expiry - P15.d).dt.days
    # daily forward: nearest expiry with >= 7 days
    fw = P15[P15.dte >= 7].sort_values(["d", "dte"]).groupby("d").first().F
    fw = fw[fw.index.isin(POS)]
    lr = np.log(fw).diff(); lr[(fw.index.to_series().map(POS).diff() != 1).values] = np.nan   # consecutive trading days only
    split_days = set(lr[lr.abs() > 0.35].index)
    lr[lr.abs() > 0.35] = np.nan
    rv = lr.rolling(20, min_periods=15).std() * np.sqrt(252)
    Ex = A.set_index(KEY := ["d", "expiry", "strike", "right"])
    c1500, cday, c0945, c1000 = Ex.c1500.dropna().to_dict(), Ex.cday.dropna().to_dict(), Ex.c0945.dropna().to_dict(), Ex.c1000.dropna().to_dict()
    c1545 = Ex.c1545.dropna().to_dict()
    bydate = {d: g for d, g in P15.groupby("d")}
    efd = EA[EA.ticker == t].fd.values
    # ---------- G1 / G2 ----------
    for i in range(len(ENTRY) - 1):
        e, xd = ENTRY[i], ENTRY[i + 1]
        if xd > END:
            break
        g = bydate.get(e)
        if g is None:
            continue
        cnt["g12 ticker-weeks"] += 1
        sh = g[(g.dte >= 7) & (g.dte <= 14)].sort_values("dte"); lg = g[(g.dte >= 40) & (g.dte <= 100)].sort_values("dte")
        if not len(sh) or not len(lg):
            cnt["no short/long straddle"] += 1; continue
        a, b = sh.iloc[0], lg.iloc[0]
        if ((efd >= np.datetime64(e)) & (efd <= np.datetime64(a.expiry))).any():
            cnt["earnings inside"] += 1; continue
        if any(e < sd <= xd for sd in split_days):
            cnt["split"] += 1; continue
        if xd > a.expiry:
            cnt["no exit"] += 1; continue
        k = (xd, a.expiry, a.strike)
        xc = c1500.get(k + ("C",), cday.get(k + ("C",))); xp = c1500.get(k + ("P",), cday.get(k + ("P",)))
        if xc is None or xp is None:
            cnt["no exit"] += 1; continue
        r_v = rv.get(e, np.nan)
        if not np.isfinite(r_v) or r_v <= 0:
            cnt["no RV"] += 1; continue
        ivs = (a.C + a.P) / (0.798 * a.F * np.sqrt(a.dte / 365)); ivl = (b.C + b.P) / (0.798 * b.F * np.sqrt(b.dte / 365))
        wk_rows.append(dict(t=t, e=e, x1=np.log(r_v / ivs), x2=ivl - ivs, R=(xc + xp) / (a.C + a.P) - 1,
                            rb=leg_net_buy(a.C, a.P, xc, xp), rs=leg_net_sell(a.C, a.P, xc, xp),
                            rb5=leg_net_buy(a.C, a.P, xc, xp, pct=True), rs5=leg_net_sell(a.C, a.P, xc, xp, pct=True),
                            straddle=a.C + a.P))
    # ---------- G3 ----------
    for r in EA[(EA.ticker == t) & EA.timing.isin(["after_close", "before_open"])].itertuples():
        fd = pd.Timestamp(r.filing_date)
        if r.timing == "after_close":
            E = fd if fd in POS else (DAYS[DAYS < fd][-1] if (DAYS < fd).any() else None)
        else:
            E = DAYS[DAYS < fd][-1] if (DAYS < fd).any() else None
        if E is None or E not in POS or POS[E] + 1 >= len(DAYS):
            continue
        E1 = DAYS[POS[E] + 1]
        if E1 > END:
            continue
        cnt["g3 events"] += 1
        g = bydate.get(E)
        if g is None:
            cnt["g3 no entry"] += 1; continue
        c_ = g[(g.expiry > E1) & (g.dte <= 14)].sort_values("dte")
        if not len(c_):
            cnt["g3 no entry"] += 1; continue
        a = c_.iloc[0]; k = (E1, a.expiry, a.strike)
        xc = c0945.get(k + ("C",), c1000.get(k + ("C",))); xp = c0945.get(k + ("P",), c1000.get(k + ("P",)))
        if xc is None or xp is None:
            cnt["g3 no exit"] += 1; continue
        W = a.C + a.P
        # beside: iron fly, wings nearest K +/- W with entry trades
        ks = sorted({kk[2] for kk in c1545 if kk[0] == E and kk[1] == a.expiry})
        fly = np.nan
        if ks:
            kc = min(ks, key=lambda z: abs(z - (a.strike + W))); kp = min(ks, key=lambda z: abs(z - (a.strike - W)))
            wc, wp = c1545.get((E, a.expiry, kc, "C")), c1545.get((E, a.expiry, kp, "P"))
            xwc = c0945.get((E1, a.expiry, kc, "C"), c1000.get((E1, a.expiry, kc, "C")))
            xwp = c0945.get((E1, a.expiry, kp, "P"), c1000.get((E1, a.expiry, kp, "P")))
            if None not in (wc, wp) and kc > a.strike and kp < a.strike:
                xwc = xwc if xwc is not None else 0.0; xwp = xwp if xwp is not None else 0.0   # no trade on a far wing: worthless
                credit = ((a.C - SL) + (a.P - SL) - (wc + SL) - (wp + SL)) * 100 - 4 * FEE
                close = sum((v + SL) * 100 + FEE for v in (xc, xp) if v >= 0.05) - sum((v - SL) * 100 - FEE for v in (xwc, xwp) if v - SL >= 0.05)
                fly = credit - close
        g3_rows.append(dict(t=t, E=E, timing=r.timing, r=leg_net_sell(a.C, a.P, xc, xp), r5=leg_net_sell(a.C, a.P, xc, xp, pct=True),
                            gross=1 - (xc + xp) / (a.C + a.P), fly_usd=fly, credit_usd=(a.C + a.P) * 100, dte=a.dte))


def cl_t(x, g):
    x = np.asarray(x, float); m = x.mean(); s_ = pd.Series(x - m).groupby(np.asarray(g)).sum().to_numpy(); G = len(s_)
    return m, m / (np.sqrt((s_ * s_).sum() * G / (G - 1)) / len(x))


out = [f"counts: {cnt}"]
W_ = pd.DataFrame(wk_rows); W_.to_parquet(ML / "xs_g12_rows.parquet")
out.append(f"G1/G2: {len(W_)} ticker-weeks, {W_.e.nunique()} weeks, {W_.t.nunique()} tickers, median straddle ${W_.straddle.median():.2f}")
for name, col in [("G1 ln(RV/IV)", "x1"), ("G2 IV slope", "x2")]:
    ic = W_.groupby("e").apply(lambda g: spearmanr(g[col], g.R)[0] if len(g) >= 20 else np.nan, include_groups=False).dropna()
    m, sd = ic.mean(), ic.std(); tt = m / (sd / np.sqrt(len(ic))); h = len(ic) // 2
    h1, h2 = ic.iloc[:h].mean(), ic.iloc[h:].mean()
    ok = m > 0 and tt >= 2.5 and h1 > 0 and h2 > 0
    out.append(f"{name}: weeks {len(ic)}, mean rank corr {m:+.4f} (SD {sd:.3f}, t {tt:+.2f}), halves {h1:+.4f} / {h2:+.4f} -> layer 1 {'PASS' if ok else 'FAIL'}")
    q = W_.groupby("e")[col].transform(lambda z: pd.qcut(z.rank(method="first"), 5, labels=False) if len(z) >= 20 else np.nan)
    out.append("   gross straddle return by fifth of x (low..high): " + " ".join(f"{W_.R[q == k].mean():+.1%}" for k in range(5)))
    if ok:
        top, bot = W_[q == 4], W_[q == 0]
        lw = pd.concat([top.groupby("e").rb.mean().rename("b"), bot.groupby("e").rs.mean().rename("s")], axis=1).dropna()
        comb = (lw.b + lw.s) / 2; mm, t2 = comb.mean(), comb.mean() / (comb.std() / np.sqrt(len(comb))); hh = len(comb) // 2
        l5 = pd.concat([top.groupby("e").rb5.mean(), bot.groupby("e").rs5.mean()], axis=1).dropna().mean(axis=1).mean()
        ok2 = mm > 0 and t2 >= 2.0 and comb.iloc[:hh].mean() > 0 and comb.iloc[hh:].mean() > 0
        out.append(f"   layer 2: buy top fifth net {lw.b.mean():+.2%}, sell bottom fifth net {lw.s.mean():+.2%}, combined {mm:+.2%} "
                   f"(t {t2:+.2f}, halves {comb.iloc[:hh].mean():+.2%} / {comb.iloc[hh:].mean():+.2%}); at 5% slippage {l5:+.2%} -> {'PASS' if ok2 else 'FAIL'}")
G = pd.DataFrame(g3_rows).sort_values("E").reset_index(drop=True); G.to_parquet(ML / "xs_g3_rows.parquet")
wk = G.E.dt.strftime("%G-%V"); m, tt = cl_t(G.r, wk); h = len(G) // 2; h1, h2 = G.r.iloc[:h].mean(), G.r.iloc[h:].mean()
ok3 = m > 0 and tt >= 2.5 and h1 > 0 and h2 > 0
out.append(f"G3 earnings sell-through: {len(G)} events, {G.t.nunique()} tickers, median credit ${G.credit_usd.median():.0f}; seller net mean {m:+.2%} "
           f"(t {tt:+.2f} clustered by week), median {G.r.median():+.2%}, SD {G.r.std():.0%}, win {np.mean(G.r > 0):.0%}; halves {h1:+.2%} / {h2:+.2%}; "
           f"gross {G.gross.mean():+.2%}; at 5% slippage {G.r5.mean():+.2%} -> {'PASS' if ok3 else 'FAIL'}")
fl = G.fly_usd.dropna()
if len(fl):
    mf, tf = cl_t(fl, wk[fl.index])
    out.append(f"   beside: iron fly (wings +/- straddle) n {len(fl)}, mean ${mf:+.2f} a fly (t {tf:+.2f}), worst ${fl.min():.0f}")
for name, sub in [("Mag 7", G[G.t.isin(U[U.mag7].ticker)]), ("50 most-traded", G[G.t.isin(U[U['rank'] <= 50].ticker)]),
                  ("after-close", G[G.timing == "after_close"]), ("before-open", G[G.timing == "before_open"])]:
    if len(sub) > 5:
        mm, t_ = cl_t(sub.r, sub.E.dt.strftime("%G-%V")); out.append(f"   beside {name}: n {len(sub)}, mean {mm:+.2%} (t {t_:+.2f})")
out.append("   by year: " + "; ".join(f"{y} {v.r.mean():+.2%} n{len(v)}" for y, v in G.groupby(G.E.dt.year)))
print("\n".join(out)); (ML / "xs_test.log").write_text("\n".join(out) + "\n")
