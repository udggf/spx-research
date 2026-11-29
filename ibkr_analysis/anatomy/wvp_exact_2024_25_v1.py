"""The exact sweep signal (L3c_WVp_1m_cA = 1 on a trending day, SPY up to 15:55) on 2024-01-02 .. 2025-10-31 from the earlier holdout build
(PREREG_2026-11-26_flush-then-trend-day_v1.md, amendment). Laptop:
py -3.14 -I -X utf8 wvp_exact_2024_25_v1.py <build full dir> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

B, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "wvp_exact_2024_25.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
base = pd.concat([pd.read_parquet(os.path.join(B, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
sig = pd.concat([pd.read_parquet(os.path.join(B, "L3c", f"{y}.parquet"), columns=["L3c_WVp_1m_cA"]) for y in YEARS], ignore_index=True)
assert len(sig) == len(base); base["cA"] = sig.L3c_WVp_1m_cA.values
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
CL = {d: g.set_index("minute").B_close.sort_index() for d, g in base.groupby("date")}
ok = (~base.date.isin(EARLY)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
o = {d: s.get(571, np.nan) for d, s in CL.items()}
R["to_close"] = [(CL[d_].get(955, np.nan) / CL[d_].get(m_) - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
R["since_open"] = [(CL[d_].get(m_) / o[d_] - 1) * 1e4 for d_, m_ in zip(R.date, R.minute)]
ER = []
for d_, m_ in zip(R.date, R.minute):
    s = CL[d_]; seg = s[(s.index >= 571) & (s.index <= m_)].values; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0
    ER.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
R["er"] = ER; R["yr"] = R.date.str[:4]
R["trend"] = R.er >= np.nanquantile(R.loc[R.yr <= "2019", "er"], 2 / 3)
R = R[np.isfinite(R.to_close)]
R["on"] = (R.cA == 1) & R.trend; R["off"] = (R.cA != 1) & R.trend & R.cA.notna(); R["hit"] = (R.to_close > 0).astype(float)
dayid = R.date.map(dord).values; rng = np.random.default_rng(26)


def boot(on, off=None):
    a = R[on].groupby("date").hit.agg(["sum", "size"])
    ud = np.array(sorted(set(a.index) | (set(R[off].date) if off is not None else set())))
    A = a.reindex(ud).fillna(0).values; idx = rng.integers(0, len(ud), (5000, len(ud))); ha = A[idx, 0].sum(1) / np.maximum(A[idx, 1].sum(1), 1)
    if off is None:
        return np.percentile(ha, [2.5, 97.5])
    b = R[off].groupby("date").hit.agg(["sum", "size"]).reindex(ud).fillna(0).values; hb = b[idx, 0].sum(1) / np.maximum(b[idx, 1].sum(1), 1)
    return np.percentile(ha, [2.5, 97.5]), np.percentile(ha - hb, [2.5, 97.5])


RES = {}
for pn, (a, b) in (("2016-19", ("2016", "2019")), ("2020-23", ("2020", "2023")), ("2024-25 (unseen for this signal)", ("2024", "2025"))):
    m = (R.yr >= a) & (R.yr <= b); on, off = R.on & m, R.off & m
    ci, dci = boot(on, off)
    first = R[on].sort_values(["date", "minute"]).groupby("date").first()
    upo = R[on & (R.since_open > 0)]; upf = R[off & (R.since_open > 0)]
    RES[pn] = dict(on_minutes=int(on.sum()), on_days=int(R[on].date.nunique()), on_hit=round(float(R[on].hit.mean()), 4), ci=[round(float(x), 4) for x in ci],
                   off_hit=round(float(R[off].hit.mean()), 4), diff_ci=[round(float(x), 4) for x in dci], on_bp=round(float(R[on].to_close.mean()), 2), off_bp=round(float(R[off].to_close.mean()), 2),
                   day_vote=round(float((R[on].groupby("date").to_close.mean() > 0).mean()), 4),
                   first_entry=dict(days=int(len(first)), up=round(float((first.to_close > 0).mean()), 4), mean_bp=round(float(first.to_close.mean()), 2), median_bp=round(float(first.to_close.median()), 1)),
                   up_since_open=dict(on_hit=round(float(upo.hit.mean()), 4), off_hit=round(float(upf.hit.mean()), 4), on_bp=round(float(upo.to_close.mean()), 2)),
                   by_year={y: dict(on=round(float(R[on & (R.yr == y)].hit.mean()), 4), off=round(float(R[off & (R.yr == y)].hit.mean()), 4)) for y in sorted(R[m].yr.unique())})
    r = RES[pn]
    P(f"\n=== {pn} ===\n  signal on a trending day: {r['on_minutes']:,} minutes on {r['on_days']} days, up to close {r['on_hit']:.3f} {r['ci']} ({r['on_bp']:+.2f} bp); "
      f"trending day without it {r['off_hit']:.3f} ({r['off_bp']:+.2f} bp); difference {r['diff_ci']}; one vote per day {r['day_vote']:.3f}")
    P(f"  one trade a day at the first signal minute: {r['first_entry']}")
    P(f"  'up since the open' slice: signal {r['up_since_open']['on_hit']:.3f} ({r['up_since_open']['on_bp']:+.2f} bp) vs without {r['up_since_open']['off_hit']:.3f}")
    P(f"  by year: {r['by_year']}")
u = RES["2024-25 (unseen for this signal)"]
conf = bool(u["on_hit"] >= 0.58 and u["ci"][0] > 0.5 and u["diff_ci"][0] > 0 and all(v["on"] > 0.55 for v in u["by_year"].values()))
RES["CONFIRMED"] = conf; P(f"\nCONFIRMED ON 2024-25: {conf}")
json.dump(RES, open(os.path.join(OUT, "wvp_exact_2024_25_result.json"), "w"), indent=1); P("done")
