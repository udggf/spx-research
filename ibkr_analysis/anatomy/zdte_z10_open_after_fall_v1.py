"""Z10: are puts overpriced at the open after a big fall? Measurement at mid, then a gated put credit spread, quotes 2016-2023
(PREREG_2026-11-26_zdte-search_v1.md, section Z10). Laptop.
py -3.14 -I -X utf8 zdte_z10_open_after_fall_v1.py <rev0_mm dir> <stitched_daily_now.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

MM, PX, OUT = sys.argv[1:4]; sys.path.insert(0, MM)
from context_lib import Panel  # noqa: E402

np.seterr(all="ignore"); OPTD = f"{MM}/in/opra_0dte"; NS = 392; CO = 0.007; TOL = 2
LOG = open(os.path.join(OUT, "z10.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


PAN = Panel(f"{MM}/in/spy_1m_2016_2023_panel.parquet"); GC = PAN.G["close"]; DAYS = [str(x) for x in PAN.DAYS]
D = pd.read_csv(PX); dd = D.date.values; cc = D.close.values.astype(float); prev_ret = dict(zip(dd[1:], cc[1:] / cc[:-1] - 1))      # date -> that day's close-to-close return
prior = {dd[k + 1]: float(cc[k] / cc[k - 1] - 1) for k in range(1, len(dd) - 1)}                                                      # date -> the PREVIOUS session's return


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


STAMPS = {"0932": 2, "0935": 5, "0945": 15, "1000": 30}
ROWS = []
for i, date in enumerate(DAYS):
    if date not in prior:
        continue
    Q = load_day(date)
    if Q is None:
        continue
    K = Q["K"]; S = float(GC[i, 0]); ka = int(np.argmin(np.abs(K - S))); row = dict(date=date, year=date[:4], prior=prior[date], fall=prior[date] <= -0.015, spy_bp=1e4 * (float(GC[i, 29]) / S - 1))
    qs = {nm: at(Q, [(0, ka), (1, ka)], s) for nm, s in STAMPS.items()}
    if qs["0932"] is None or qs["1000"] is None:
        continue
    for nm, q in qs.items():
        if q is not None:
            row[f"str_{nm}"] = sum((b + a) / 2 for b, a in q); row[f"put_{nm}"] = (q[1][0] + q[1][1]) / 2; row[f"call_{nm}"] = (q[0][0] + q[0][1]) / 2
    row["str_spr"] = sum(a - b for b, a in qs["0932"]) / row["str_0932"]
    kl = ka - 2                                                               # step-2 legs, kept aside: short put at K, long put $2 lower
    if kl >= 0 and K[ka] - K[kl] == 2:
        q0 = at(Q, [(1, ka), (1, kl)], 2); q1 = at(Q, [(1, ka), (1, kl)], 30)
        if q0 is not None and q1 is not None:
            credit = q0[0][0] - q0[1][1]; back = q1[0][1] - q1[1][0]
            row.update(ps_credit=credit, ps_usd=(credit - back - 4 * CO) * 100, ps_mid_usd=(((q0[0][0] + q0[0][1]) - (q0[1][0] + q0[1][1])) / 2 - ((q1[0][0] + q1[0][1]) - (q1[1][0] + q1[1][1])) / 2) * 100,
                       ps_risk=(2 - credit) * 100)
    ROWS.append(row)
T = pd.DataFrame(ROWS); T.to_csv(os.path.join(OUT, "z10_days.csv"), index=False)
for k in ("str", "put", "call"):
    for nm in ("0935", "0945", "1000"):
        T[f"{k}_chg_{nm}"] = 100 * (T[f"{k}_{nm}"] / T[f"{k}_0932"] - 1)
F, C = T[T.fall], T[~T.fall]; RES = dict(n_fall=int(len(F)), n_control=int(len(C)))
P(f"expiry days with quotes at 09:32 and 10:00: {len(T)}; after a fall of 1.5%+: {len(F)}; control: {len(C)}")
P(f"SPY 09:31 -> 10:00: after a fall {F.spy_bp.mean():+.1f} bp (abs {F.spy_bp.abs().mean():.0f}); control {C.spy_bp.mean():+.1f} bp (abs {C.spy_bp.abs().mean():.0f})")
P(f"straddle at 09:32: after a fall ${100 * F.str_0932.mean():.0f} (spread {100 * F.str_spr.median():.1f}% of mid); control ${100 * C.str_0932.mean():.0f} ({100 * C.str_spr.median():.1f}%)")
for k, lab in (("str", "straddle"), ("put", "put"), ("call", "call")):
    for nm in ("0935", "0945", "1000"):
        a, b = F[f"{k}_chg_{nm}"].dropna(), C[f"{k}_chg_{nm}"].dropna(); se = float(np.sqrt(a.var() / len(a) + b.var() / len(b)))
        RES[f"{k}_{nm}"] = dict(fall=round(float(a.mean()), 2), control=round(float(b.mean()), 2), diff=round(float(a.mean() - b.mean()), 2), se=round(se, 2), fall_median=round(float(a.median()), 1), control_median=round(float(b.median()), 1))
        P(f"   {lab:8s} mid, 09:32 -> {nm[:2]}:{nm[2:]}: after a fall {a.mean():+6.2f}% (median {a.median():+6.1f}%), control {b.mean():+6.2f}% (median {b.median():+6.1f}%), difference {a.mean() - b.mean():+6.2f} points (se {se:.2f})")
gate = RES["str_1000"]["diff"] <= -5.0; RES["gate_passes"] = bool(gate)
P(f"\nGATE (straddle falls at least 5 points more after a fall): {'PASSES' if gate else 'FAILS'} (difference {RES['str_1000']['diff']:+.2f} points)")
if gate:
    rng = np.random.default_rng(26); g = F.dropna(subset=["ps_usd"]); x = g.ps_usd.values; bm = x[rng.integers(0, len(x), (10000, len(x)))].mean(1); yr = g.groupby("year").ps_usd.mean()
    h1, h2 = g[g.year <= "2019"].ps_usd.values, g[g.year >= "2020"].ps_usd.values; cx = C.dropna(subset=["ps_usd"]).ps_usd
    s = dict(n=int(len(x)), win=round(100 * float((x > 0).mean()), 1), mean_usd=round(float(x.mean()), 2), mid_usd=round(float(g.ps_mid_usd.mean()), 2), risk=round(float(g.ps_risk.mean()), 0), lb95=round(float(np.percentile(bm, 5)), 2),
             h1=round(float(h1.mean()), 2) if len(h1) else None, h2=round(float(h2.mean()), 2) if len(h2) else None, wo2=round(float(np.sort(x)[:-2].mean()), 2), years_pos=int((yr > 0).sum()), years=int(len(yr)), control_usd=round(float(cx.mean()), 2))
    RES["step2"] = s; lead = bool(s["mean_usd"] > 0 and s["lb95"] > 0 and s["h1"] is not None and s["h1"] > 0 and s["h2"] > 0 and s["wo2"] > 0 and s["years_pos"] >= 5); RES["LEAD"] = lead
    P(f"STEP 2 put credit spread 09:32 -> 10:00 after a fall: N {s['n']} win {s['win']}% mean ${s['mean_usd']:+.2f} (mid ${s['mid_usd']:+.2f}) on ${s['risk']:.0f} of risk | bound95 {s['lb95']:+.2f} | halves {s['h1']} / {s['h2']} | wo2 {s['wo2']:+.2f} | "
      f"years+ {s['years_pos']}/{s['years']} | control days ${s['control_usd']:+.2f}")
    P(f"LEAD: {lead}")
else:
    P("step 2 not run (gate)")
json.dump(RES, open(os.path.join(OUT, "z10_result.json"), "w"), indent=1, default=str); P("done")
