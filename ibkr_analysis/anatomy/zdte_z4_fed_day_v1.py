"""Z4: Fed-decision afternoons with same-day options on quotes, 2016-2023 (PREREG_2026-11-26_zdte-search_v1.md, section Z4). Laptop.
py -3.14 -I -X utf8 zdte_z4_fed_day_v1.py <rev0_mm dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

MM, OUT = sys.argv[1], sys.argv[2]; sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

os.makedirs(OUT, exist_ok=True); np.seterr(all="ignore")
OPTD = f"{MM}/in/opra_0dte"; NS = 392; CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z4.log"), "w", encoding="utf-8")
FOMC = set("""2016-01-27 2016-03-16 2016-04-27 2016-06-15 2016-07-27 2016-09-21 2016-11-02 2016-12-14
2017-02-01 2017-03-15 2017-05-03 2017-06-14 2017-07-26 2017-09-20 2017-11-01 2017-12-13
2018-01-31 2018-03-21 2018-05-02 2018-06-13 2018-08-01 2018-09-26 2018-11-08 2018-12-19
2019-01-30 2019-03-20 2019-05-01 2019-06-19 2019-07-31 2019-09-18 2019-10-30 2019-12-11
2020-01-29 2020-04-29 2020-06-10 2020-07-29 2020-09-16 2020-11-05 2020-12-16
2021-01-27 2021-03-17 2021-04-28 2021-06-16 2021-07-28 2021-09-22 2021-11-03 2021-12-15
2022-01-26 2022-03-16 2022-05-04 2022-06-15 2022-07-27 2022-09-21 2022-11-02 2022-12-14
2023-02-01 2023-03-22 2023-05-03 2023-06-14 2023-07-26 2023-09-20 2023-11-01 2023-12-13""".split())


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DI = {str(d): i for i, d in enumerate(PAN.DAYS)}


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    d = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(d):
        return None
    ts = d.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000); o = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan); arr[typ[ok], ki, si[ok]] = d[col].values[ok].astype(float); o[nm] = arr
    b, a = o["B"], o["A"]; o["V"] = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a)
    return o


def at(Q, legs, s0):
    """first stamp in s0..s0+TOL where all legs are valid -> list of (bid, ask)"""
    for s in range(s0, min(s0 + TOL, NS - 1) + 1):
        if all(Q["V"][t, k, s] for t, k in legs):
            return [(float(Q["B"][t, k, s]), float(Q["A"][t, k, s])) for t, k in legs]
    return None


st = lambda hm: (int(hm[:2]) * 60 + int(hm[3:])) - 570          # stamp index of a clock time
CELLS = {"F1": ("13:55", "14:30", "long_straddle"), "F2": ("13:55", "15:00", "long_straddle"), "F3": ("13:55", "15:55", "long_straddle"),
         "F4": ("14:35", "15:55", "long_straddle"), "F5": ("14:35", "15:55", "short_fly")}
ROWS = []; DROP = {k: 0 for k in CELLS}
weds = [str(d) for d in PAN.DAYS if pd.Timestamp(str(d)).day_of_week == 2]
for date in sorted(set(weds) | (FOMC & set(str(x) for x in PAN.DAYS))):
    Q = load_day(date)
    if Q is None:
        continue
    i = DI[date]; K = Q["K"]; row = dict(date=date, year=date[:4], fed=date in FOMC)
    for cell, (t0, t1, kind) in CELLS.items():
        e = st(t0); S = float(GC[i, e - 1]); ka = int(np.argmin(np.abs(K - S)))          # price at the decision stamp = close of the bar before it
        legs = [(0, ka), (1, ka)]
        if kind == "short_fly":
            if ka + 2 >= len(K) or ka - 2 < 0 or K[ka + 2] - K[ka] != 2 or K[ka] - K[ka - 2] != 2:
                DROP[cell] += 1; continue
            legs += [(0, ka + 2), (1, ka - 2)]
        q0 = at(Q, legs, e + 1); q1 = at(Q, legs, st(t1))
        if q0 is None or q1 is None:
            DROP[cell] += 1; continue
        if kind == "long_straddle":
            paid = q0[0][1] + q0[1][1]; got = q1[0][0] + q1[1][0]; m0 = sum((b + a) / 2 for b, a in q0); m1 = sum((b + a) / 2 for b, a in q1)
            row.update({f"{cell}_r": (got - paid - 4 * CO) / paid, f"{cell}_mid": (m1 - m0) / m0, f"{cell}_usd": (got - paid - 4 * CO) * 100, f"{cell}_cost": paid})
        else:
            credit = q0[0][0] + q0[1][0] - q0[2][1] - q0[3][1]; cost = min(max(q1[0][1] + q1[1][1] - q1[2][0] - q1[3][0], 0.0), 2.0)
            cm = sum((b + a) / 2 for b, a in q0[:2]) - sum((b + a) / 2 for b, a in q0[2:]); xm = sum((b + a) / 2 for b, a in q1[:2]) - sum((b + a) / 2 for b, a in q1[2:])
            if 2 - credit <= 0:
                DROP[cell] += 1; continue
            row.update({f"{cell}_r": (credit - cost - 8 * CO) / (2 - credit), f"{cell}_mid": (cm - xm) / (2 - cm) if 2 - cm > 0 else np.nan, f"{cell}_usd": (credit - cost - 8 * CO) * 100, f"{cell}_cost": 2 - credit})
        row[f"{cell}_move"] = abs(float(GC[i, min(st(t1) - 1, 389)]) / S - 1)
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z4_trades.csv"), index=False)
rng = np.random.default_rng(26)


def stats(g, k):
    if f"{k}_r" not in g:
        return None
    gg = g.dropna(subset=[f"{k}_r"]); x = gg[f"{k}_r"].values
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); h1, h2 = gg[gg.year <= "2019"][f"{k}_r"].values, gg[gg.year >= "2020"][f"{k}_r"].values; yr = gg.groupby("year")[f"{k}_r"].mean()
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 2), median=round(100 * float(np.median(x)), 1), lb95=round(100 * float(np.percentile(bm, 5)), 2),
                lb9875=round(100 * float(np.percentile(bm, 1.25)), 2), h1=round(100 * float(h1.mean()), 2), h2=round(100 * float(h2.mean()), 2), wo2=round(100 * float(np.sort(x)[:-2].mean()), 2),
                years_pos=int((yr > 0).sum()), years=int(len(yr)), mid=round(100 * float(gg[f"{k}_mid"].mean()), 2), usd=round(float(gg[f"{k}_usd"].mean()), 2), cost=round(100 * float(gg[f"{k}_cost"].mean()), 0),
                move_bp=round(1e4 * float(gg[f"{k}_move"].mean()), 1), by_year={y: round(100 * float(v), 1) for y, v in yr.items()})


RES = dict(drops=DROP, fed_days=int(T.fed.sum()), other_wednesdays=int((~T.fed).sum()))
P(f"Fed days with quotes {int(T.fed.sum())} of {len(FOMC)}; other Wednesdays {int((~T.fed).sum())}; drops {DROP}")
for cell, (t0, t1, kind) in CELLS.items():
    for lab, m in (("Fed days", T.fed), ("other Wednesdays", ~T.fed)):
        s = stats(T[m], cell); RES[f"{cell}|{lab}"] = s
        if s:
            P(f"   {cell} {kind:13s} {t0}->{t1} {lab:16s} N {s['n']:3d} win {s['win']:5.1f}% mean {s['mean']:+7.2f}% (median {s['median']:+6.1f}%, mid {s['mid']:+6.2f}%) ${s['usd']:+7.2f} on ${s['cost']:.0f} | bound95 {s['lb95']:+7.2f} "
              f"bound98.75 {s['lb9875']:+7.2f} | halves {s['h1']} / {s['h2']} | wo2 {s['wo2']} | years+ {s['years_pos']}/{s['years']} | SPY |move| {s['move_bp']} bp")
            if lab == "Fed days":
                P(f"         by year: {s['by_year']}")
s = RES["F1|Fed days"]
lead = bool(s and s["mean"] > 0 and s["lb95"] > 0 and s["h1"] > 0 and s["h2"] > 0 and s["wo2"] > 0 and s["years_pos"] >= 5)
RES["F1_LEAD"] = lead; P(f"\nPRIMARY F1 LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z4_result.json"), "w"), indent=1, default=str); P("done")
