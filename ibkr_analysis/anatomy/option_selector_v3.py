"""Option selector stage A, v3 (forecast size and volatility change; PREREG_2026-11-26_vol-forecast-tests_v1.md; PREREG_2026-11-26_option-selector_v1.md, section v2): per trade, reprice every call and call spread under that trade's
scenarios (same trigger, 1994-2013, VIX-scaled) and pick by expected return / return per risk. Realised on real quotes 2014-2025.
Laptop:  py -3.14 -I -X utf8 option_selector_v3.py <anatomy dir> <spy option parquet> <alpha> <from> <to> [calib]"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1:3]; ALPHA = float(sys.argv[3]); LO, HI = sys.argv[4], sys.argv[5]; CALIB = len(sys.argv) > 6 and sys.argv[6] == "calib"; OUT = os.path.join(A, "optB_out_v1", "option_selector"); os.makedirs(OUT, exist_ok=True); CO = 0.007; R = 0.02
LOG = open(os.path.join(OUT, f"option_selector_v3_{ALPHA}_{LO[:4]}_{CALIB}.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, vix, entries, base_k, TR, HMAX, dt_ = (NS[k] for k in ("d", "c", "vix", "entries", "base_k", "TR", "HMAX", "dt_")); n = len(d)
# ---- scenarios from 1994-2013 trades of the same trigger
SC = {}
for i, tg in entries("1994-01-03", "2013-12-31"):
    k = min(base_k(i, tg), i + HMAX, n - 1)
    if np.isfinite(vix[i]) and np.isfinite(vix[k]):
        SC.setdefault(tg, []).append((c[k] / c[i] - 1, (dt_[k] - dt_[i]).days, vix[k] / vix[i], vix[i]))
POOL = [x for v in SC.values() for x in v]
P("scenario trades 1994-2013: " + ", ".join(f"{t} {len(v)}" for t, v in SC.items()) + f"; pooled {len(POOL)}")
# ---- v3: size and volatility-change models, fit on every day 1994-2013 (5-day horizon)
lr_ = np.r_[np.nan, np.diff(np.log(c))]; rv5 = pd.Series(lr_).rolling(5).std().values * np.sqrt(252); rv20 = pd.Series(lr_).rolling(20).std().values * np.sqrt(252)
v252 = pd.Series(vix).rolling(252, min_periods=200).mean().values; a1 = np.abs(lr_)
fwd = np.r_[np.abs(np.log(c[5:] / c[:-5])), [np.nan] * 5]; vfw = np.r_[np.log(vix[5:] / vix[:-5]), [np.nan] * 5]
XS = np.c_[np.ones(n), np.log(vix), np.log(rv5), np.log(rv20), a1]; XV = np.c_[np.ones(n), np.log(vix / v252), np.log(vix), rv5 / vix]
fit = (d >= "1994-01-03") & (d <= "2013-12-31")
m1 = fit & np.isfinite(XS).all(1) & np.isfinite(fwd) & (fwd > 0); ws = np.linalg.lstsq(XS[m1], np.log(fwd[m1]), rcond=None)[0]
m2 = fit & np.isfinite(XV).all(1) & np.isfinite(vfw); wv = np.linalg.lstsq(XV[m2], vfw[m2], rcond=None)[0]
SIG = np.exp(XS @ ws) * np.exp(0.5 * np.var(np.log(fwd[m1]) - XS[m1] @ ws)); VFIT = XV @ wv
tst = (d >= "2014-01-02") & (d <= "2025-12-23") & np.isfinite(SIG) & np.isfinite(fwd) & np.isfinite(VFIT) & np.isfinite(vfw)
P(f"size model fit on {int(m1.sum())} days; 2014-25: corr(sigma_hat, realised 5-day |move|) {np.corrcoef(SIG[tst], fwd[tst])[0, 1]:.3f} "
  f"(VIX alone {np.corrcoef(vix[tst], fwd[tst])[0, 1]:.3f}); corr(fitted VIX change, realised) {np.corrcoef(VFIT[tst], vfw[tst])[0, 1]:.3f}")
SCZ = {}
for i_, tg_ in entries("1994-01-03", "2013-12-31"):
    k_ = min(base_k(i_, tg_), i_ + HMAX, n - 1)
    if np.isfinite(SIG[i_]) and np.isfinite(VFIT[i_]) and np.isfinite(vix[k_]):
        SCZ.setdefault(tg_, []).append(((c[k_] / c[i_] - 1) / SIG[i_], (dt_[k_] - dt_[i_]).days, np.log(vix[k_] / vix[i_]) - VFIT[i_], 0.0))
POOLZ = [x for v in SCZ.values() for x in v]
for t in "ABC":
    if len(SCZ.get(t, [])) < 15:
        SCZ[t] = POOLZ
SC = SCZ
for t in "ABC":
    if len(SC.get(t, [])) < 15:
        SC[t] = POOL; P(f"  trigger {t}: fewer than 15 past trades, pooled")
E = entries(LO, HI)
need = set()
for i, tg in E:
    need |= set(d[i:min(i + HMAX, n - 1) + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask", "delta", "implied_volatility"],
                                              filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas().drop_duplicates(["date", "expiry", "strike"])
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
BID = Q.set_index(["date", "expiry", "strike"]).bid.sort_index(); BYDAY = {k: g for k, g in Q.groupby("date")}
P(f"call quotes: {len(Q):,} rows")
try:
    from scipy.special import ndtr as Nc
except Exception:  # noqa: BLE001
    from math import erf
    Nc = np.vectorize(lambda x: 0.5 * (1 + erf(x / 2 ** 0.5)))


def bs_call(S, K, T, sig):
    T = np.maximum(T, 0.0); v = sig * np.sqrt(np.maximum(T, 1e-12)); d1 = (np.log(S / K) + (R + 0.5 * sig * sig) * T) / v
    val = S * Nc(d1) - K * np.exp(-R * T) * Nc(d1 - v)
    return np.where(T <= 0, np.maximum(S - K, 0.0), val)


def candidates(i):
    day = BYDAY.get(d[i])
    if day is None:
        return None
    ch = day[(day.ask >= 0.05) & (day.ask >= day.bid) & (day.bid >= 0) & (day.implied_volatility > 0) & day.delta.notna()].copy()
    ch["dte"] = (pd.to_datetime(ch.expiry) - pd.Timestamp(d[i])).dt.days; ch = ch[(ch.dte >= 7) & (ch.dte <= 60)]
    singles = ch[(ch.delta >= 0.10) & (ch.delta <= 0.90)]
    sp = []
    for ex, g in ch.groupby("expiry"):
        g = g.sort_values("strike"); ks = g.strike.values
        for _, L in g[(g.delta >= 0.20) & (g.delta <= 0.80)].iterrows():
            for w in (0.01, 0.02, 0.03, 0.05):
                j = int(np.argmin(np.abs(ks - (L.strike + w * c[i]))))
                if ks[j] > L.strike:
                    S_ = g.iloc[j]; sp.append((L, S_))
    return singles, sp


def evaluate(i, tg, legs):
    """legs: list of (row, sign). Returns array of scenario returns on the money paid."""
    sc = np.array(SC[tg]); r = ALPHA * sc[:, 0] * SIG[i]; days = sc[:, 1]; vr = np.clip(np.exp(VFIT[i] + sc[:, 2]), 0.3, 3.0)
    S1 = c[i] * (1 + r); paid = 0.0; val = np.zeros(len(sc))
    for row, sg in legs:
        T0 = row.dte / 365; T1 = (row.dte - days) / 365; hs = (row.ask - row.bid) / 2; v1 = bs_call(S1, row.strike, T1, row.implied_volatility * vr)
        if sg > 0:
            paid += row.ask; val += np.maximum(v1 - hs, 0.0)
        else:
            paid -= row.bid; val -= v1 + hs
    if paid <= 0:
        return None
    return (val - paid - 2 * len(legs) * CO) / paid


CELLS = ["BASE", "SEL-EV", "SEL-SR", "SEL-EV+S"]; ROWS = []
for q, (i, tg) in enumerate(E):
    k = min(base_k(i, tg), i + HMAX, n - 1); row = dict(date=d[i], tg=tg, year=d[i][:4]); cand = candidates(i)
    if cand is None:
        ROWS.append(row); continue
    singles, spreads = cand; choice = {}
    # BASE as in the v2.0 engine
    T = TR[tg]; ch = singles.assign()  # noqa
    day = BYDAY[d[i]]; dd = day[(day.ask >= 0.05) & (day.ask >= day.bid)]; exps = sorted(e for e in dd.expiry.unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= T["md"])
    if exps:
        g = dd[dd.expiry == exps[0]].copy(); g["dte"] = (pd.Timestamp(exps[0]) - pd.Timestamp(d[i])).days; j = (g.strike - T["m"] * c[i]).abs().idxmin()
        if abs(g.loc[j, "strike"] - T["m"] * c[i]) <= max(2.0, 0.006 * c[i]):
            choice["BASE"] = [(g.loc[j], 1)]
    ev = []
    if CALIB:
        singles = singles.iloc[0:0]; spreads = []
    for _, rw in singles.iterrows():
        x = evaluate(i, tg, [(rw, 1)])
        if x is not None:
            ev.append((x.mean(), x.mean() / (x.std() + 1e-9), [(rw, 1)]))
    evs = []
    for L, S_ in spreads:
        x = evaluate(i, tg, [(L, 1), (S_, -1)])
        if x is not None:
            evs.append((x.mean(), x.mean() / (x.std() + 1e-9), [(L, 1), (S_, -1)]))
    if ev:
        choice["SEL-EV"] = max(ev, key=lambda z: z[0])[2]; choice["SEL-SR"] = max(ev, key=lambda z: z[1])[2]
        choice["SEL-EV+S"] = max(ev + evs, key=lambda z: z[0])[2]
        row["pred_EV"] = max(z[0] for z in ev); row["pred_EVS"] = max(z[0] for z in ev + evs)
    for cell, legs in choice.items():
        ex = legs[0][0].expiry; kk = k if d[k] <= ex else max((j_ for j_ in range(i + 1, k + 1) if d[j_] <= ex), default=None)
        if kk is None:
            continue
        try:
            paid = 0.0; got = 0.0
            for rw, sg in legs:
                b = float(np.atleast_1d(BID.loc[(d[kk], ex, float(rw.strike))])[0])
                if sg > 0:
                    paid += rw.ask; got += b
                else:                                                         # buy back the short leg at its ask on the exit day
                    a_ = Q[(Q.date == d[kk]) & (Q.expiry == ex) & (Q.strike == float(rw.strike))].ask
                    if not len(a_):
                        raise KeyError
                    paid -= rw.bid; got -= float(a_.iloc[0])
        except KeyError:
            continue
        if paid <= 0:
            continue
        pe = evaluate(i, tg, legs)
        row.update({f"{cell}_r": (got - paid - 2 * len(legs) * CO) / paid, f"{cell}_pred": float(pe.mean()) if pe is not None else np.nan,
                    f"{cell}_delta": float(legs[0][0].delta), f"{cell}_dte": int(legs[0][0].dte) if "dte" in legs[0][0] else np.nan, f"{cell}_spread": len(legs) == 2})
    ROWS.append(row)
    if q % 20 == 0:
        P(f"... {q + 1} of {len(E)}")
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, f"option_selector_v3_{ALPHA}_{LO[:4]}_trades.csv"), index=False)
rng = np.random.default_rng(26); RES = {}
b = T.BASE_r.dropna(); P(f"\nBASE: n {len(b)} mean {100 * b.mean():+.1f}% (v2.0 reference +26.2% on 100; earlier Greek tests +28.5% on 98)")
for cell in CELLS:
    g = T.dropna(subset=[f"{cell}_r"]); x = g[f"{cell}_r"].values
    hs = {h: round(float(v.mean() / v.std()), 3) for h, v in (("first half", g[g.year <= ("2016" if LO < "2020" else "2022")][f"{cell}_r"]), ("second half", g[g.year >= ("2017" if LO < "2020" else "2023")][f"{cell}_r"]))}
    cal = np.corrcoef(g[f"{cell}_pred"], g[f"{cell}_r"])[0, 1] if g[f"{cell}_pred"].notna().sum() > 5 else np.nan
    res = dict(n=int(len(x)), mean=round(100 * float(x.mean()), 1), win=round(100 * float((x > 0).mean()), 0), sharpe=round(float(x.mean() / x.std()), 3), halves_sharpe=hs,
               pred_mean=round(100 * float(g[f"{cell}_pred"].mean()), 1), pred_real_corr=round(float(cal), 3), delta=round(float(g[f"{cell}_delta"].median()), 2),
               dte=float(g[f"{cell}_dte"].median()), share_spreads=round(100 * float(g[f"{cell}_spread"].mean()), 0),
               by_trigger={t: round(100 * float(g[g.tg == t][f"{cell}_r"].mean()), 1) for t in "ABC"})
    line = (f"{cell:9s} n {res['n']:3d} mean {res['mean']:+6.1f}% win {res['win']:3.0f}% mean/sd {res['sharpe']:+.2f} halves {hs} | predicted {res['pred_mean']:+.1f}% "
            f"(corr with realised {res['pred_real_corr']:+.2f}) | delta {res['delta']} days {res['dte']} spreads {res['share_spreads']:.0f}% | A/B/C {res['by_trigger']}")
    if cell != "BASE":
        pr = T.dropna(subset=[f"{cell}_r", "BASE_r"]); df = (pr[f"{cell}_r"] - pr.BASE_r).values
        lb = float(np.percentile(df[rng.integers(0, len(df), (20000, len(df)))].mean(1), 1.67)); h1 = df[(pr.year <= "2022").values]; h2 = df[(pr.year >= "2023").values]
        wo2 = float(np.sort(df)[:-2].mean()); beats = bool(df.mean() > 0 and lb > 0 and h1.mean() > 0 and h2.mean() > 0 and wo2 > 0)
        steadier = bool(all(hs[h] > RES["BASE"]["halves_sharpe"][h] for h in hs))
        res.update(diff=round(100 * float(df.mean()), 1), bound9833=round(100 * lb, 1), diff_h1=round(100 * float(h1.mean()), 1), diff_h2=round(100 * float(h2.mean()), 1),
                   diff_wo2=round(100 * wo2, 1), beats=beats, steadier=steadier)
        line += f" || vs BASE {res['diff']:+.1f} (bound {res['bound9833']:+.1f}, halves {res['diff_h1']:+.1f} / {res['diff_h2']:+.1f}, wo2 {res['diff_wo2']:+.1f}) BEATS {beats} steadier {steadier}"
    RES[cell] = res; P(line)
json.dump(RES, open(os.path.join(OUT, f"option_selector_v3_{ALPHA}_{LO[:4]}_result.json"), "w"), indent=1, default=str); P("done")
