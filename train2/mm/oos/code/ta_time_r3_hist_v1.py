"""History check (descriptive) of R3, PREREG_2026-11-26_ta-time-rules_v1.md Amendment 1.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore ta_time_r3_hist_v1.py ~/mm/in/lockbox_build ~/fwdB/data/VIX_History.csv <out json>"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ta_time_rules_lib import R3_TIME, EXIT_CLOSE, ema_stack, r3_signal  # noqa: E402

BD, VXF, OUTJ = sys.argv[1:4]
YEARS = [str(y) for y in range(2016, 2027)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); ND = len(days); dord = {d: i for i, d in enumerate(days)}
inn = (b.minute >= 570) & (b.minute <= 959); C = np.full((ND, 390), np.nan)
C[b.date.map(dord).values[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; C = pd.DataFrame(C.T).ffill().bfill().values.T
E = np.arange(4, 390, 5); STK = ema_stack(C[:, E].ravel())               # 78 completed 5m bars a day
dc = C[:, 389]; e200 = pd.Series(dc).ewm(span=200, adjust=False).mean().values
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = V.set_index("date").CLOSE
T = []
for i, d in enumerate(days):
    if d in EARLY or i < 200:
        continue
    j = R3_TIME - 570; k = int(np.searchsorted(E, j, side="right")) - 1; st = STK[i * 78 + k]; pv = vix.get(days[i - 1], np.nan)
    bp = (C[i, EXIT_CLOSE - 570] / C[i, j] - 1) * 1e4
    s_on = r3_signal(dc[i - 1], e200[i - 1], pv, st, True); s_all = r3_signal(dc[i - 1], e200[i - 1], pv, st, False)
    if s_on:
        T.append(dict(rule="R3 stress days", date=d, side=s_on, bp=s_on * bp))
    if s_all:
        T.append(dict(rule="R3 all days", date=d, side=s_all, bp=s_all * bp))
        if not s_on:
            T.append(dict(rule="R3 non-stress days", date=d, side=s_all, bp=s_all * bp))
T = pd.DataFrame(T); T["yr"] = T.date.str[:4]; T["per"] = np.where(T.yr <= "2019", "2016-19", np.where(T.yr <= "2023", "2020-23", "2024-25"))
rng = np.random.default_rng(5); OUT = {}
for rule, g in T.groupby("rule"):
    OUT[rule] = {}; print(rule)
    for p, h in list(g.groupby("per")) + [("all", g)]:
        bs = [rng.choice(h.bp.values, len(h)).mean() for _ in range(2000)]
        OUT[rule][p] = dict(trades=len(h), hit=round(float((h.bp > 0).mean() * 100), 1), mean_bp=round(float(h.bp.mean()), 2), median_bp=round(float(h.bp.median()), 2),
                            ci90=[round(float(np.percentile(bs, 5)), 2), round(float(np.percentile(bs, 95)), 2)], long_share=round(float((h.side > 0).mean() * 100), 1))
        r = OUT[rule][p]
        print(f"  {p}: {r['trades']} trades, hit {r['hit']}%, mean {r['mean_bp']:+.2f} bp (median {r['median_bp']:+.2f}) 90% [{r['ci90'][0]:+.2f}, {r['ci90'][1]:+.2f}], long {r['long_share']}%")
    OUT[rule]["by_year"] = {y: [len(h), round(float(h.bp.mean()), 1), round(float((h.bp > 0).mean() * 100), 1)] for y, h in g.groupby("yr")}
    print("  by year [trades, mean bp, hit%]:", OUT[rule]["by_year"])
json.dump(OUT, open(OUTJ, "w"), indent=1); T.to_csv(OUTJ.replace(".json", "_trades.csv"), index=False); print("done")
