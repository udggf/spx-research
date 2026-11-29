"""Z8: screen of 24 day-types for the NEXT session's open-to-close drift, SPY shares 1994-2026 (PREREG_2026-11-26_zdte-search_v1.md, section Z8). Laptop.
py -3.14 -I -X utf8 zdte_z8_session_drift_screen_v1.py <stitched_daily_now.csv> <VIX_History.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

PX, VIXF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True); np.seterr(all="ignore")
LOG = open(os.path.join(OUT, "z8.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


D = pd.read_csv(PX); V = pd.read_csv(VIXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
D = D.merge(V[["date", "CLOSE"]].rename(columns={"CLOSE": "vix"}), on="date", how="left").reset_index(drop=True)
d = D.date.values; o, h, l, c, vix = (D[k].values.astype(float) for k in ("open", "high", "low", "close", "vix")); n = len(D); cs = pd.Series(c)
ret = np.r_[np.nan, c[1:] / c[:-1] - 1]; sd20 = pd.Series(ret).rolling(20).std().shift(1).values; sma200 = cs.rolling(200).mean().values
r2 = rsi(c, 2); RS = r2 + np.r_[np.nan, r2[:-1]]; v10 = pd.Series(vix).rolling(10).mean().shift(1).values
rng_pos = (c - l) / np.where(h > l, h - l, np.nan); bbl = (cs.rolling(20).mean() - 2 * cs.rolling(20).std(ddof=0)).values
ret5 = np.r_[[np.nan] * 5, c[5:] / c[:-5] - 1]; lo20 = c <= cs.rolling(20).min().values; hi20 = c >= cs.rolling(20).max().values
down3 = (ret < 0) & (np.r_[np.nan, ret[:-1]] < 0) & (np.r_[np.nan, np.nan, ret[:-2]] < 0)
mon = pd.to_datetime(d).month.values; eom = np.r_[mon[1:] != mon[:-1], False]
up, dn = c > sma200, c < sma200
AT_CLOSE = {
    "01 RS<35, above SMA200": (RS < 35) & up, "02 RS<35, below SMA200": (RS < 35) & dn, "03 VIX 20% above its 10-day mean": vix >= 1.2 * v10,
    "04 same, above SMA200": (vix >= 1.2 * v10) & up, "05 day down 2%+": ret <= -0.02, "06 day down 1.5 sd+": ret <= -1.5 * sd20, "07 day up 2%+": ret >= 0.02,
    "08 three down closes": down3, "09 five-day return -5%": ret5 <= -0.05, "10 close in bottom tenth of range": rng_pos <= 0.10, "11 close in top tenth of range": rng_pos >= 0.90,
    "12 lowest close in 20 days": lo20, "13 highest close in 20 days": hi20, "14 VIX 30+ and a down day": (vix >= 30) & (ret < 0), "15 VIX 30+ and below lower band": (vix >= 30) & (c < bbl),
    "16 RS>165, above SMA200": (RS > 165) & up, "17 RS>165, below SMA200": (RS > 165) & dn, "18 last day of the month": eom, "19 VIX 30+ and day up 2%+": (vix >= 30) & (ret >= 0.02),
    "20 trigger A: RS<35 and VIX 30+ (yardstick)": (RS < 35) & (vix >= 30)}
nxt = np.r_[c[1:] / o[1:] - 1, np.nan] * 1e4                                  # next session open -> close, attached to day D
gap = np.r_[o[1:] / c[:-1] - 1, np.nan]                                       # next session's opening gap, attached to day D
AT_OPEN = {"21 open 1%+ below prior close": gap <= -0.01, "22 open 1%+ above prior close": gap >= 0.01,
           "23 open 1%+ below, prior VIX 25+": (gap <= -0.01) & (vix >= 25), "24 open 1%+ above, prior VIX 25+": (gap >= 0.01) & (vix >= 25)}
ok = np.isfinite(nxt) & np.isfinite(sma200) & np.isfinite(vix) & (d >= "1994-01-01")
PER = {"1994-2015": (d >= "1994-01-01") & (d <= "2015-12-31"), "2016-2023": (d >= "2016-01-01") & (d <= "2023-12-31"), "2024-2026": d >= "2024-01-01"}
P(f"days {int(ok.sum())} from {d[ok][0]} to {d[ok][-1]}; all-day next-session open->close: " + "; ".join(f"{k} {nxt[ok & m].mean():+.1f} bp (sd {nxt[ok & m].std():.0f})" for k, m in PER.items()))
RES = {}; CAND = []
for nm, m in {**AT_CLOSE, **AT_OPEN}.items():
    m = np.asarray(m, bool) & ok; row = {}; line = f"{nm:44s}"
    for k, pm in PER.items():
        x = nxt[m & pm]; n_ = len(x)
        if n_ >= 5:
            row[k] = dict(n=int(n_), mean=round(float(x.mean()), 1), sd=round(float(x.std()), 1), ratio=round(float(x.mean() / x.std()), 3), up=round(100 * float((x > 0).mean()), 0))
            line += f" | {k}: n {n_:4d} {x.mean():+7.1f} bp sd {x.std():5.0f} ratio {x.mean() / x.std():+.2f} up {100 * (x > 0).mean():3.0f}%"
        else:
            row[k] = dict(n=int(n_)); line += f" | {k}: n {n_}"
    x = nxt[m & (PER["1994-2015"] | PER["2016-2023"])]; t = float(x.mean() / (x.std() / np.sqrt(len(x)))) if len(x) > 5 else np.nan
    a, b = row["1994-2015"], row["2016-2023"]
    cand = bool("ratio" in a and "ratio" in b and np.sign(a["ratio"]) == np.sign(b["ratio"]) and abs(a["ratio"]) >= 0.10 and abs(b["ratio"]) >= 0.10 and b["n"] >= 30 and abs(t) >= 2)
    row.update(pooled_t=round(t, 2), candidate=cand); RES[nm] = row; P(line + f" | pooled t {t:+.2f}" + ("  <== CANDIDATE" if cand else ""))
    if cand and not nm.startswith("20"):
        CAND.append(nm)
P(f"\nCANDIDATES other than the yardstick: {CAND if CAND else 'none'}")
json.dump(dict(conditions=RES, candidates=CAND), open(os.path.join(OUT, "z8_result.json"), "w"), indent=1); P("done")
