"""Why did the ~0.6 findings fail on 2024-25? Year-by-year decay of the WVp signal and of its parts, and intraday regime measures by year
(trend continuation, late-day reversal, 30-minute autocorrelation, trending-day share, VIX mix). Descriptive. Laptop:
py -3.14 -I -X utf8 recheck_hidden_reasons_v1.py <holdout build full dir> <VIX_History.csv> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

B, VXF, OUT = sys.argv[1:4]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "recheck_hidden_reasons.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
base = pd.concat([pd.read_parquet(os.path.join(B, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill"]) for y in YEARS], ignore_index=True)
base["cA"] = pd.concat([pd.read_parquet(os.path.join(B, "L3c", f"{y}.parquet"), columns=["L3c_WVp_1m_cA"]) for y in YEARS], ignore_index=True).L3c_WVp_1m_cA.values
base["st15"] = pd.concat([pd.read_parquet(os.path.join(B, "L1", f"{y}.parquet"), columns=["L1_state_15m"]) for y in YEARS], ignore_index=True).L1_state_15m.values
base["date"] = base.date.astype(str).str[:10]; base["minute"] = base.minute.astype(int)
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = V.set_index("date").CLOSE
days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}; prevday = {d: days[i - 1] if i else None for i, d in enumerate(days)}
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
R["er"] = ER; R["yr"] = R.date.str[:4]; R["trend"] = R.er >= np.nanquantile(R.loc[R.yr <= "2019", "er"], 2 / 3)
R["vixprev"] = R.date.map(lambda d: vix.get(prevday[d], np.nan) if prevday[d] else np.nan)
R = R[np.isfinite(R.to_close)]; R["up"] = (R.to_close > 0).astype(float)
RJ = {}
P("=== 1. The WVp signal (on a trending day, up to the close), year by year: signal vs trending day without it ===")
rows = []
for y in YEARS:
    g = R[R.yr == y]; on = g[(g.cA == 1) & g.trend]; off = g[(g.cA != 1) & g.trend & g.cA.notna()]
    rows.append(dict(yr=y, on=round(on.up.mean(), 3), off=round(off.up.mean(), 3), diff=round(on.up.mean() - off.up.mean(), 3), on_days=on.date.nunique(),
                     on_up_open=round(on[on.since_open > 0].up.mean(), 3), off_up_open=round(off[off.since_open > 0].up.mean(), 3)))
    P(f"  {y}: signal {rows[-1]['on']:.3f} vs {rows[-1]['off']:.3f} (diff {rows[-1]['diff']:+.3f}, {rows[-1]['on_days']} days) | up-since-open slice {rows[-1]['on_up_open']:.3f} vs {rows[-1]['off_up_open']:.3f}")
RJ["wvp_by_year"] = rows
P("\n=== 2. Intraday regime by year ===")
reg = []
for y in YEARS:
    g = R[R.yr == y]; tr = g[g.trend]
    # one row per day at 14:00: does the move so far continue to the close?
    d14 = g[g.minute == 840]; cont = np.corrcoef(d14.since_open, d14.to_close)[0, 1] if len(d14) > 30 else np.nan
    # 30-minute return autocorrelation over the session (consecutive 30-min blocks)
    ac = []
    for d_ in g.date.unique():
        s = CL[d_]; px = s.reindex(range(570, 960, 30)).values; r_ = np.diff(np.log(px)); r_ = r_[np.isfinite(r_)]
        if len(r_) > 3:
            ac.append(np.corrcoef(r_[:-1], r_[1:])[0, 1])
    last30 = []
    for d_ in g.date.unique():
        s = CL[d_]
        if all(k in s.index for k in (571, 925, 955)):
            last30.append(np.sign(s[925] / s[571] - 1) * (s[955] / s[925] - 1) * 1e4)
    reg.append(dict(yr=y, trending_share=round(float(g.trend.mean()), 3), up_trend_cont=round(float(tr[tr.since_open > 0].up.mean()), 3), dn_trend_bounce=round(float(tr[tr.since_open < 0].up.mean()), 3),
                    corr_so_far_vs_rest_1400=round(float(cont), 3), autocorr_30min=round(float(np.nanmean(ac)), 3), last30_with_day_bp=round(float(np.mean(last30)), 2),
                    up_to_close_all=round(float(g.up.mean()), 3), vix_median=round(float(g.drop_duplicates("date").vixprev.median()), 1), vix30_days=int((g.drop_duplicates("date").vixprev >= 30).sum())))
    r = reg[-1]
    P(f"  {y}: trending moments {100 * r['trending_share']:.0f}% | up-trend day keeps rising to close {100 * r['up_trend_cont']:.1f}% | down-trend day rises to close {100 * r['dn_trend_bounce']:.1f}% | "
      f"14:00 move-so-far vs rest corr {r['corr_so_far_vs_rest_1400']:+.3f} | 30-min autocorr {r['autocorr_30min']:+.3f} | last 30 min with the day {r['last30_with_day_bp']:+.2f} bp | "
      f"all moments up {100 * r['up_to_close_all']:.1f}% | VIX median {r['vix_median']}, VIX>=30 days {r['vix30_days']}")
RJ["regime_by_year"] = reg
P("\n=== 3. The lean model's confident to-close calls: share of high-VIX days by period (they drove the 61% in 2020-23) ===")
for pn, (a, b) in (("2016-19", ("2016", "2019")), ("2020-23", ("2020", "2023")), ("2024-25", ("2024", "2025"))):
    g = R[(R.yr >= a) & (R.yr <= b)].drop_duplicates("date")
    P(f"  {pn}: days with prior VIX >= 25: {100 * (g.vixprev >= 25).mean():.1f}%, >= 30: {100 * (g.vixprev >= 30).mean():.1f}%")
json.dump(RJ, open(os.path.join(OUT, "recheck_hidden_reasons.json"), "w"), indent=1); P("done")
