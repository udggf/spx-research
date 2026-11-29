"""Trend-break exits for R1 / R2 / R3 (PREREG_2026-11-26_trend-exits_v1.md).
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore trend_exits_v1.py ~/mm/in/lockbox_build ~/fwdB/data/VIX_History.csv <out json>"""
import json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ta_time_rules_lib import R1_TIME, R2_TIMES, R3_TIME, EXIT_CLOSE, rsi14, ema_stack, r1_signal, r2_signal, r3_signal  # noqa: E402

BD, VXF, OUTJ = sys.argv[1:4]
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); ND = len(days); dord = {d: i for i, d in enumerate(days)}
inn = (b.minute >= 570) & (b.minute <= 959); C = np.full((ND, 390), np.nan)
C[b.date.map(dord).values[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; C = pd.DataFrame(C.T).ffill().bfill().values.T
TF = {}
for tf, Lm in (("1m", 1), ("5m", 5), ("15m", 15)):
    E = np.arange(Lm - 1, 390, Lm); fl = C[:, E].ravel()
    TF[tf] = dict(E=E, nb=len(E), close=fl, ema20=pd.Series(fl).ewm(span=20, adjust=False).mean().values, stack=ema_stack(fl))
RSI15 = rsi14(TF["15m"]["close"])
dc = C[:, 389]; e200 = pd.Series(dc).ewm(span=200, adjust=False).mean().values
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = V.set_index("date").CLOSE
wd = pd.to_datetime(pd.Series(days)).dt.weekday.values


def flat_at(tf, i, j):
    t = TF[tf]; return i * t["nb"] + int(np.searchsorted(t["E"], j, side="right")) - 1


TR = []
for i, d in enumerate(days):
    if d in EARLY or i < 200:
        continue
    pv = vix.get(days[i - 1], np.nan); j = R1_TIME - 570; f = flat_at("15m", i, j)
    for nm, s in (("R1", r1_signal(pv, RSI15[f])), ("R1 no VIX condition", r1_signal(22.0, RSI15[f]))):
        if s:
            TR.append((nm, i, j, EXIT_CLOSE - 570, s))
    for mnt in R2_TIMES:
        j = mnt - 570; st = TF["15m"]["stack"][flat_at("15m", i, j)]
        for nm, s in (("R2", r2_signal(wd[i] == 4, st)), ("R2 every weekday", r2_signal(True, st))):
            if s:
                TR.append((nm, i, j, j + 60, s))
    j = R3_TIME - 570; st = TF["5m"]["stack"][flat_at("5m", i, j)]
    for nm, s in (("R3", r3_signal(dc[i - 1], e200[i - 1], pv, st, True)), ("R3 all days", r3_signal(dc[i - 1], e200[i - 1], pv, st, False))):
        if s:
            TR.append((nm, i, j, EXIT_CLOSE - 570, s))
EXITS = ["X0", "XS-1m", "XS-5m", "XS-15m", "XE-1m", "XE-5m", "XE-15m", "XP-25", "XP-50"]
rows = []
for nm, i, j0, j1, s in TR:
    e = C[i, j0]; path = C[i, j0 + 1:j1 + 1]; js = np.arange(j0 + 1, j1 + 1)
    res = {"X0": (C[i, j1], j1)}
    for tf in ("1m", "5m", "15m"):
        t = TF[tf]; E = t["E"]; done = js[np.isin(js, E)]                   # minutes where a bar of this timeframe completes
        if len(done) == 0:
            res[f"XS-{tf}"] = res[f"XE-{tf}"] = (C[i, j1], j1); continue
        fi = i * t["nb"] + np.searchsorted(E, done, side="right") - 1
        bs = t["stack"][fi] != 4 * s; be = s * (t["close"][fi] - t["ema20"][fi]) < 0
        for key, br in ((f"XS-{tf}", bs), (f"XE-{tf}", be)):
            k = np.argmax(br) if br.any() else -1
            res[key] = (C[i, done[k]], done[k]) if k >= 0 and done[k] < j1 else (C[i, j1], j1)
    adv = s * (path / e - 1)
    for key, lim in (("XP-25", -0.0025), ("XP-50", -0.005)):
        hit = np.where(adv <= lim)[0]; res[key] = (path[hit[0]], js[hit[0]]) if len(hit) else (C[i, j1], j1)
    for key, (x, jx) in res.items():
        rows.append(dict(rule=nm, date=days[i], exit=key, bp=s * (x / e - 1) * 1e4, hold=int(jx - j0)))
T = pd.DataFrame(rows); T["per"] = np.where(T.date <= "2019-12-31", "2016-19", np.where(T.date <= "2023-12-31", "2020-23", "2024-25"))
rng = np.random.default_rng(9); OUT = {}
for (rule, ex), g in T.groupby(["rule", "exit"]):
    o = {}
    for p, h in list(g.groupby("per")) + [("all", g)]:
        v = h.bp.values; bs = [rng.choice(v, len(v)).mean() for _ in range(1000)]
        o[p] = dict(n=len(v), hit=round(float((v > 0).mean() * 100), 1), mean=round(float(v.mean()), 2), median=round(float(np.median(v)), 2),
                    lo90=round(float(np.percentile(bs, 5)), 2), hold=round(float(h.hold.mean()), 1))
    OUT.setdefault(rule, {})[ex] = o
for rule in OUT:
    print(f"\n{rule}  (mean bp per trade: 2016-19 / 2020-23 / 2024-25 | all: mean, 90% low, hit, median, average hold min)")
    base = OUT[rule]["X0"]
    for ex in EXITS:
        o = OUT[rule][ex]; better = all(o[p]["mean"] > base[p]["mean"] for p in ("2016-19", "2020-23", "2024-25")) and ex != "X0"
        imp = better and o["all"]["mean"] > 0 and o["all"]["lo90"] > 0
        print(f"  {ex:7s} {o['2016-19']['mean']:+7.2f} / {o['2020-23']['mean']:+7.2f} / {o['2024-25']['mean']:+7.2f} | all {o['all']['mean']:+6.2f} (low {o['all']['lo90']:+6.2f}), "
              f"hit {o['all']['hit']:4.1f}%, median {o['all']['median']:+6.2f}, hold {o['all']['hold']:5.1f}" + ("  better in all 3" if better else "") + ("  <== IMPROVES" if imp else ""))
json.dump(OUT, open(OUTJ, "w"), indent=1); print("done")
