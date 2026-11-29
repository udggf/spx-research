"""Z11: same-day options on CPI and jobs-report mornings, quotes 2018-2023 (PREREG_2026-11-26_zdte-search_v1.md, section Z11). Laptop.
py -3.14 -I -X utf8 zdte_z11_release_mornings_v1.py <rev0_mm dir> <us_events_2018_2024.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

MM, EVF, OUT = sys.argv[1:4]; sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); OPTD = f"{MM}/in/opra_0dte"; NS = 392; CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z11.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


E = pd.read_csv(EVF); E["date"] = E.date.astype(str).str[:10]; E = E[(E.unscheduled == 0) & E.event.isin(["CPI", "NFP"])]
EV = E.groupby("date").event.apply(lambda x: "+".join(sorted(set(x)))).to_dict()
PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DAYS = [str(x) for x in PAN.DAYS]


def load_day(date):
    f = os.path.join(OPTD, f"{date}.parquet")
    if not os.path.exists(f):
        return None
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = q["symbol"].astype(str); typ = np.where(sym.str[12].values == "C", 0, 1); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0); K = np.unique(k1000[ok] // 1000); ki = np.searchsorted(K, k1000[ok] // 1000); o = dict(K=K)
    for nm, col in (("B", "bid_px_00"), ("A", "ask_px_00")):
        arr = np.full((2, len(K), NS), np.nan); arr[typ[ok], ki, si[ok]] = q[col].values[ok].astype(float); o[nm] = arr
    b, a = o["B"], o["A"]; o["V"] = np.isfinite(b) & np.isfinite(a) & (a > 0) & (b >= 0) & (b <= a)
    return o


def at(Q, legs, s0):
    for s in range(s0, min(s0 + TOL, NS - 1) + 1):
        if all(Q["V"][t, k, s] for t, k in legs):
            return [(float(Q["B"][t, k, s]), float(Q["A"][t, k, s])) for t, k in legs]
    return None


st = lambda hm: int(hm[:2]) * 60 + int(hm[3:]) - 570
CELLS = {"H1": ("09:35", "15:55", "long_straddle"), "H2": ("09:35", "15:55", "short_fly"), "H3": ("09:35", "12:00", "long_straddle")}
ROWS = []; DROP = {k: 0 for k in CELLS}
for i, date in enumerate(DAYS):
    if not ("2018-01-01" <= date <= "2023-12-31"):
        continue
    Q = load_day(date)
    if Q is None:
        continue
    K = Q["K"]; row = dict(date=date, year=date[:4], rel=date in EV, event=EV.get(date, ""))
    for cell, (t0, t1, kind) in CELLS.items():
        e = st(t0); S = float(GC[i, e - 1]); ka = int(np.argmin(np.abs(K - S))); legs = [(0, ka), (1, ka)]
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
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z11_trades.csv"), index=False); rng = np.random.default_rng(26)


def stats(g, k):
    gg = g.dropna(subset=[f"{k}_r"]); x = gg[f"{k}_r"].values
    if len(x) < 8:
        return None
    bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); h1, h2 = gg[gg.year <= "2020"][f"{k}_r"].values, gg[gg.year >= "2021"][f"{k}_r"].values; yr = gg.groupby("year")[f"{k}_r"].mean()
    return dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean=round(100 * float(x.mean()), 2), median=round(100 * float(np.median(x)), 1), lb95=round(100 * float(np.percentile(bm, 5)), 2),
                lb9833=round(100 * float(np.percentile(bm, 1.67)), 2), h1=round(100 * float(h1.mean()), 2), h2=round(100 * float(h2.mean()), 2), wo2=round(100 * float(np.sort(x)[:-2].mean()), 2),
                years_pos=int((yr > 0).sum()), years=int(len(yr)), mid=round(100 * float(gg[f"{k}_mid"].mean()), 2), usd=round(float(gg[f"{k}_usd"].mean()), 2), cost=round(100 * float(gg[f"{k}_cost"].mean()), 0),
                move_bp=round(1e4 * float(gg[f"{k}_move"].mean()), 1), by_year={y: round(100 * float(v), 1) for y, v in yr.items()})


RES = dict(drops=DROP, release_days=int(T.rel.sum()), other_days=int((~T.rel).sum()))
P(f"release days with quotes {int(T.rel.sum())} (CPI {int(T.event.str.contains('CPI').sum())}, jobs {int(T.event.str.contains('NFP').sum())}); other expiry days {int((~T.rel).sum())}; drops {DROP}")
for cell, (t0, t1, kind) in CELLS.items():
    for lab, m in (("release days", T.rel), ("other days", ~T.rel), ("CPI days", T.event.str.contains("CPI")), ("jobs days", T.event.str.contains("NFP"))):
        s = stats(T[m], cell); RES[f"{cell}|{lab}"] = s
        if s:
            P(f"   {cell} {kind:13s} {t0}->{t1} {lab:12s} N {s['n']:4d} win {s['win']:5.1f}% mean {s['mean']:+7.2f}% (median {s['median']:+6.1f}%, mid {s['mid']:+6.2f}%) ${s['usd']:+7.2f} on ${s['cost']:.0f} | bound95 {s['lb95']:+7.2f} "
              f"bound98.33 {s['lb9833']:+7.2f} | halves {s['h1']} / {s['h2']} | wo2 {s['wo2']} | years+ {s['years_pos']}/{s['years']} | SPY |move| {s['move_bp']} bp")
            if lab == "release days":
                P(f"         by year: {s['by_year']}")
s = RES["H1|release days"]
lead = bool(s and s["mean"] > 0 and s["lb95"] > 0 and s["h1"] > 0 and s["h2"] > 0 and s["wo2"] > 0 and s["years_pos"] >= 4)
RES["H1_LEAD"] = lead; P(f"\nPRIMARY H1 LEAD: {lead}")
json.dump(RES, open(os.path.join(OUT, "z11_result.json"), "w"), indent=1, default=str); P("done")
