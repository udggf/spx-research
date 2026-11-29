"""Z9: the six Z8 day-type candidates as same-day at-the-money calls, 09:35 -> 15:55, on 2016-2023 quotes
(PREREG_2026-11-26_zdte-search_v1.md, section Z9). Uses z6_trades.csv (every expiry day's call result). Laptop.
py -3.14 -I -X utf8 zdte_z9_candidates_calls_v1.py <stitched_daily_now.csv> <VIX_History.csv> <zdte_v1 out dir>"""
import json, os, sys
import numpy as np, pandas as pd

PX, VIXF, OUT = sys.argv[1:4]; np.seterr(all="ignore")
LOG = open(os.path.join(OUT, "z9.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


D = pd.read_csv(PX); V = pd.read_csv(VIXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
D = D.merge(V[["date", "CLOSE"]].rename(columns={"CLOSE": "vix"}), on="date", how="left").reset_index(drop=True)
d = D.date.values; o, h, l, c, vix = (D[k].values.astype(float) for k in ("open", "high", "low", "close", "vix")); n = len(D)
ret = np.r_[np.nan, c[1:] / c[:-1] - 1]; ret5 = np.r_[[np.nan] * 5, c[5:] / c[:-5] - 1]; rng_pos = (c - l) / np.where(h > l, h - l, np.nan)
gap = np.r_[o[1:] / c[:-1] - 1, np.nan]                                        # the NEXT session's opening gap, attached to day D
COND = {"05 day down 2%+": ret <= -0.02, "09 five-day return -5%": ret5 <= -0.05, "14 VIX 30+ and a down day": (vix >= 30) & (ret < 0),
        "10 close in bottom tenth of range": rng_pos <= 0.10, "22 open 1%+ above prior close": gap >= 0.01, "24 open 1%+ above, prior VIX 25+": (gap >= 0.01) & (vix >= 25)}
nxt_day = np.r_[d[1:], [""]]
T = pd.read_csv(os.path.join(OUT, "z6_trades.csv"), dtype={"date": str, "year": str}); T = T.dropna(subset=["0935_1555_r"]).copy()
T["r"] = T["0935_1555_r"]; T["mid"] = T["0935_1555_mid"]; T["usd"] = T["0935_1555_usd"]; A_days = set(T[T.sig.astype(bool)].date)
P(f"expiry days with a 09:35 -> 15:55 call result: {len(T)}; trigger-A trade days among them: {len(A_days)}; all days mean {100 * T.r.mean():+.1f}% (mid {100 * T.mid.mean():+.1f}%)")
rng = np.random.default_rng(26)


def stats(g):
    x = g.r.values
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (20000, len(x)))].mean(1); yr = g.groupby("year").r.mean(); h1, h2 = g[g.year <= "2019"].r.values, g[g.year >= "2020"].r.values
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 1), median=round(100 * float(np.median(x)), 1), mid=round(100 * float(g.mid.mean()), 1),
                usd=round(float(g.usd.mean()), 1), lb95=round(100 * float(np.percentile(bm, 5)), 1), lb9917=round(100 * float(np.percentile(bm, 0.83)), 1),
                h1=round(100 * float(h1.mean()), 1) if len(h1) else None, h2=round(100 * float(h2.mean()), 1) if len(h2) else None, n1=int(len(h1)), n2=int(len(h2)),
                wo2=round(100 * float(np.sort(x)[:-2].mean()), 1), years_pos=int((yr > 0).sum()), years=int(len(yr)), spy_bp=round(1e4 * float(g.spy_0935_1555.mean()), 1),
                by_year={y: round(100 * float(v), 0) for y, v in yr.items()})


def verdict(s):
    if not s or s["h1"] is None or s["h2"] is None:
        return "too few"
    base = s["mean"] > 0 and s["h1"] > 0 and s["h2"] > 0 and s["wo2"] > 0 and s["years_pos"] >= 5
    return "LEAD" if base and s["lb9917"] > 0 else ("observation" if base and s["lb95"] > 0 else "no")


RES = {}
for nm, m in COND.items():
    days = set(nxt_day[np.asarray(m, bool)]); g_all = T[T.date.isin(days)]; g_new = g_all[~g_all.date.isin(A_days)]
    for lab, g in (("(a) all days", g_all), ("(b) without trigger-A days", g_new)):
        s = stats(g); RES[f"{nm}|{lab}"] = s
        if s:
            P(f"{nm:34s} {lab:27s} N {s['n']:3d} win {s['win']:5.1f}% mean {s['mean']:+6.1f}% (median {s['median']:+6.1f}%, mid {s['mid']:+6.1f}%, ${s['usd']:+6.1f}) | bound95 {s['lb95']:+6.1f} bound99.17 {s['lb9917']:+6.1f} | "
              f"halves {s['h1']} ({s['n1']}) / {s['h2']} ({s['n2']}) | wo2 {s['wo2']:+6.1f} | years+ {s['years_pos']}/{s['years']} | SPY {s['spy_bp']:+.1f} bp" + (f"  ==> {verdict(s)}" if lab.startswith("(b)") else ""))
            if lab.startswith("(b)"):
                P(f"{'':62s} by year: {s['by_year']}")
        else:
            P(f"{nm:34s} {lab:27s} N {len(g)}: too few")
    RES[f"{nm}|verdict"] = verdict(RES.get(f"{nm}|(b) without trigger-A days"))
P("\nverdicts on (b): " + "; ".join(f"{k.split('|')[0]}: {v}" for k, v in RES.items() if k.endswith("|verdict")))
json.dump(RES, open(os.path.join(OUT, "z9_result.json"), "w"), indent=1, default=str); P("done")
