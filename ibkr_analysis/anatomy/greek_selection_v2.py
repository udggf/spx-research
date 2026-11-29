"""Full Greek check Part 2: gamma / theta / vega / implied volatility in choosing the dip-buy call (PREREG_2026-11-26_greek-edge-0dte_v1.md, Part 2). Same v2.0 trades 2014-2025; only the contract changes.
Laptop:  py -3.14 -I -X utf8 greek_selection_v2.py <anatomy dir> <spy option parquet>"""
import contextlib, io, json, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1:3]; OUT = os.path.join(A, "optB_out_v1", "greek_selection"); os.makedirs(OUT, exist_ok=True); CO = 0.007
LOG = open(os.path.join(OUT, "greek_selection_v2.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_partBE_exit_model_v1.py"), encoding="utf-8").read().split("TRAIN = build_est")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; NS = {}
with contextlib.redirect_stdout(io.StringIO()):
    exec(compile(src, "be", "exec"), NS)
sys.argv = argv0
d, c, entries, base_k, TR, HMAX = (NS[k] for k in ("d", "c", "entries", "base_k", "TR", "HMAX")); n = len(d)
E = entries("2014-01-02", "2025-12-23"); P(f"v2.0 trades 2014-2025: {len(E)} (A {sum(t == 'A' for _, t in E)}, B {sum(t == 'B' for _, t in E)}, C {sum(t == 'C' for _, t in E)})")
need = set()
for i, tg in E:
    need |= set(d[i:min(i + HMAX, n - 1) + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask", "delta", "gamma", "theta", "vega", "implied_volatility"],
                                              filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas().drop_duplicates(["date", "expiry", "strike"])
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
BID = Q.set_index(["date", "expiry", "strike"]).bid.sort_index(); BYDAY = {k: g for k, g in Q.groupby("date")}
P(f"call quotes loaded: {len(Q):,} rows on {len(BYDAY)} days")
H = {"A": 7, "B": 5, "C": 5}


def pick(i, tg, cell):
    day = BYDAY.get(d[i])
    if day is None:
        return None
    ch = day[(day.ask >= 0.05) & (day.ask >= day.bid) & (day.bid >= 0)].copy(); ch["dte"] = (pd.to_datetime(ch.expiry) - pd.Timestamp(d[i])).dt.days
    T = TR[tg]
    if cell in ("G1", "G2", "G3", "G4"):
        cand = ch[(ch.dte >= 7) & (ch.dte <= 45) & (ch.delta >= 0.20) & (ch.delta <= 0.60) & (ch.theta < 0) & (ch.implied_volatility > 0)]
        if not len(cand):
            return None
        if cell == "G1":
            j = (cand.gamma / cand.theta.abs()).idxmax()
        elif cell == "G2":
            j = (cand.vega / cand.delta).idxmin()
        elif cell == "G3":
            j = cand.implied_volatility.idxmin()
        else:
            bp = pick(i, tg, "BASE")
            if bp is None:
                return None
            bd = float(bp[2].delta); best = None
            for ex_, g_ in cand.groupby("expiry"):
                jj = (g_.delta - bd).abs().idxmin()
                if best is None or g_.loc[jj, "implied_volatility"] < cand.loc[best, "implied_volatility"]:
                    best = jj
            j = best
        r = cand.loc[j]; return r.expiry, float(r.strike), r
    if cell == "CPD":
        cand = ch[(ch.dte >= 7) & (ch.dte <= 60) & (ch.delta >= 0.25) & (ch.delta <= 0.85)]
        if not len(cand):
            return None
        cost = ((cand.ask - cand.bid) + cand.theta.abs() * H[tg]) / cand.delta; r = cand.loc[cost.idxmin()]
        return r.expiry, float(r.strike), r
    exps = sorted(e for e in ch.expiry.unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= T["md"])
    if not exps:
        return None
    g = ch[ch.expiry == exps[0]]
    if cell == "BASE":
        tgt = T["m"] * c[i]; j = (g.strike - tgt).abs().idxmin()
        if abs(g.loc[j, "strike"] - tgt) > max(2.0, 0.006 * c[i]):
            return None
    else:
        tgt = {"D30": 0.30, "D50": 0.50, "D70": 0.70}[cell]; g = g[g.delta.notna()]
        if not len(g):
            return None
        j = (g.delta - tgt).abs().idxmin()
    r = g.loc[j]; return r.expiry, float(r.strike), r


CELLS = ["BASE", "G1", "G2", "G3", "G4"]; ROWS = []
for i, tg in E:
    k = min(base_k(i, tg), i + HMAX, n - 1); row = dict(date=d[i], tg=tg, year=d[i][:4])
    for cell in CELLS:
        p = pick(i, tg, cell)
        if p is None:
            continue
        ex, K, r = p; kk = k if d[k] <= ex else max((j for j in range(i + 1, k + 1) if d[j] <= ex), default=None)
        if kk is None:
            continue
        try:
            b = float(np.atleast_1d(BID.loc[(d[kk], ex, K)])[0])
        except KeyError:
            continue
        paid = float(r.ask); row.update({f"{cell}_r": (b - paid - 2 * CO) / paid, f"{cell}_delta": float(r.delta), f"{cell}_vega_pct": float(r.vega) / paid,
                                         f"{cell}_dte": int((pd.Timestamp(ex) - pd.Timestamp(d[i])).days), f"{cell}_mny": K / c[i] - 1, f"{cell}_paid": paid})
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "greek_selection_v2_trades.csv"), index=False)
b = T.BASE_r.dropna(); P(f"\nBASE (today's contracts): n {len(b)} mean {100 * b.mean():+.1f}% (v2.0 real-quote reference: +26.2% on 100) win {100 * (b > 0).mean():.0f}%")
if abs(100 * b.mean() - 26.2) > 6:
    P("STOP: BASE does not reproduce v2.0 within 6 points; nothing is read"); sys.exit(1)
rng = np.random.default_rng(26); RES = {}
for cell in CELLS:
    g = T.dropna(subset=[f"{cell}_r"]); x = g[f"{cell}_r"].values
    line = (f"{cell:4s} n {len(x):3d} mean {100 * x.mean():+6.1f}% win {100 * (x > 0).mean():3.0f}% mean/sd {x.mean() / x.std():+.2f} | delta {g[f'{cell}_delta'].median():.2f} "
            f"| strike {100 * g[f'{cell}_mny'].median():+.1f}% from price | {g[f'{cell}_dte'].median():.0f} days | vega {100 * g[f'{cell}_vega_pct'].median():.1f}% of price per vol point | "
            + " ".join(f"{t} {100 * g[g.tg == t][f'{cell}_r'].mean():+.1f}%" for t in "ABC"))
    res = dict(n=int(len(x)), mean=round(100 * float(x.mean()), 1), sharpe=round(float(x.mean() / x.std()), 3),
               by_trigger={t: round(100 * float(g[g.tg == t][f"{cell}_r"].mean()), 1) for t in "ABC"},
               halves_sharpe={h: round(float(v.mean() / v.std()), 3) for h, v in (("2014-19", g[g.year <= "2019"][f"{cell}_r"]), ("2020-25", g[g.year >= "2020"][f"{cell}_r"]))})
    if cell != "BASE":
        pr = T.dropna(subset=[f"{cell}_r", "BASE_r"]); df = (pr[f"{cell}_r"] - pr.BASE_r).values
        lb = float(np.percentile(df[rng.integers(0, len(df), (20000, len(df)))].mean(1), 1.25)); h1 = df[(pr.year <= "2019").values]; h2 = df[(pr.year >= "2020").values]
        wo2 = float(np.sort(df)[:-2].mean()); beats = bool(df.mean() > 0 and lb > 0 and h1.mean() > 0 and h2.mean() > 0 and wo2 > 0)
        hs_c = res["halves_sharpe"]; hs_b = RES["BASE"]["halves_sharpe"]; steadier = bool(all(hs_c[h] > hs_b[h] for h in hs_c))
        res.update(diff=round(100 * float(df.mean()), 1), diff_bound9875=round(100 * lb, 1), diff_h1=round(100 * float(h1.mean()), 1), diff_h2=round(100 * float(h2.mean()), 1),
                   diff_wo2=round(100 * wo2, 1), beats=beats, steadier=steadier)
        line += f" || vs BASE {res['diff']:+.1f} pts (bound {res['diff_bound9875']:+.1f}, halves {res['diff_h1']:+.1f} / {res['diff_h2']:+.1f}, wo2 {res['diff_wo2']:+.1f}) BEATS {beats} | steadier {steadier}"
    line += f" | mean/sd halves {res['halves_sharpe']}"
    RES[cell] = res; P(line)
json.dump(RES, open(os.path.join(OUT, "greek_selection_v2_result.json"), "w"), indent=1); P("done")
