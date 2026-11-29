"""Independent check of Antigravity's exit-model v2 hand-back (dip-buy calls v2.0).
Reads only: the raw quote file, the plan, the SPY minute panel, Antigravity's per-trade CSV and summary.
py -3.14 -I -X utf8 check_ag_exit_v2.py
"""
import json
import os

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A = r"D:\0dte\ibkr_analysis\anatomy"
QF = os.path.join(A, "optB_out_v1", "spy_intraday_calls_v2trades_v1.parquet")
PLAN = os.path.join(A, "optB_out_v1", "spy_intraday_v2trades_plan_v1_trades.csv")
TR = os.path.join(A, "ag_exit_trades_v2.csv")
SUM = os.path.join(A, "ag_exit_summary_v2.json")
SPY = r"D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet"
CO = 0.014


def P(*a):
    print(*a, flush=True)


def money(r, yrs):
    r = np.asarray(r, float)
    return float(np.log(np.maximum(1 + 0.10 * r, 1e-9)).sum() / yrs * 100) if len(r) else float("nan")


q = pd.read_parquet(QF)
q["date"] = q["date"].astype(str).str[:10]
q = q.sort_values(["symbol", "date", "minute"], kind="mergesort")
Q = {k: (g["minute"].values.astype(int), g["bid"].values.astype(float)) for k, g in q.groupby(["symbol", "date"], sort=False)}
days_of = {s: sorted(g["date"].unique()) for s, g in q.groupby("symbol", sort=False)}
plan = pd.read_csv(PLAN)
tr = pd.read_csv(TR)
assert len(plan) == len(tr) == 85
P(f"quotes {len(q):,} rows, {q['date'].nunique()} days, {q['symbol'].nunique()} contracts; trades {len(tr)}")

# ---------------------------------------------------------------- 1. every reported sale against the raw file
bad = []
for row, pl in zip(tr.itertuples(), plan.itertuples()):
    sym = row.symbol
    assert sym == pl.symbol and str(pl.entry)[:10] == row.entry_date
    if abs(row.paid - pl.paid_ask_close) > 1e-9:
        bad.append((row.entry_date, "paid differs from the plan"))
    dl = days_of[sym]
    if dl[0] != row.entry_date:
        bad.append((row.entry_date, f"first quote day {dl[0]} is not the entry day"))
    for fam in ("base", "f1", "f2", "f3"):
        ed = getattr(row, f"{fam}_exit_date")
        em = int(getattr(row, f"{fam}_exit_min"))
        eb = float(getattr(row, f"{fam}_exit_bid"))
        rp = float(getattr(row, "base_ret_pct" if fam == "base" else f"{fam}_ret_pct"))
        k = int(getattr(row, f"{fam}_exit_day"))
        if ed <= row.entry_date:
            bad.append((row.entry_date, fam, "sold on or before the entry day"))
        if ed > str(pl.last_day)[:10]:
            bad.append((row.entry_date, fam, "sold after the last allowed day"))
        if dl.index(ed) != k:
            bad.append((row.entry_date, fam, f"day number {k} is not session {dl.index(ed)}"))
        m, b = Q[(sym, ed)]
        hit = np.flatnonzero(m == em)
        if not len(hit) or not np.isfinite(b[hit[0]]) or abs(b[hit[0]] - eb) > 0.0006:
            bad.append((row.entry_date, fam, f"bid {eb} at {ed} minute {em} is not in the raw file ({b[hit[0]] if len(hit) else 'no row'})"))
            continue
        r = (b[hit[0]] - row.paid - CO) / row.paid * 100
        if abs(r - rp) > 0.02:
            bad.append((row.entry_date, fam, f"return {rp} vs recomputed {r:.2f}"))
        fin = np.isfinite(b)
        last_fin = int(m[fin][-1])
        if fam == "base" and em != last_fin:
            bad.append((row.entry_date, fam, f"baseline minute {em} is not the last bid of the day ({last_fin})"))
        if fam != "base" and em != last_fin:
            # a model sale during the day: the decision bar T is the newest 574 + 5n at or before em - 1
            T = 574 + 5 * ((em - 1 - 574) // 5)
            if T < 574:
                bad.append((row.entry_date, fam, f"sale at minute {em} before any decision bar"))
                continue
            dec = np.flatnonzero(m <= T)
            if not len(dec) or not (np.isfinite(b[dec[-1]]) and b[dec[-1]] > 0):
                bad.append((row.entry_date, fam, f"no positive bid at the decision bar {T}"))
            between = (m > T) & (m < em) & np.isfinite(b) & (b > 0)
            if between.any():
                bad.append((row.entry_date, fam, f"an earlier positive bid existed between bar {T} and the fill {em}"))
P(f"\n1. sales checked against the raw quote file: {85 * 4} sales, problems: {len(bad)}")
for x in bad[:20]:
    P("   ", x)

# ---------------------------------------------------------------- 2. the headline table from the per-trade file
tr["yr"] = tr.entry_date.str[:4].astype(int)
ab = tr[tr.trigger.isin(["A", "B"])]
P(f"\n2. A+B trades {len(ab)} ({(ab.yr <= 2019).sum()} in 2016-19, {(ab.yr >= 2020).sum()} in 2020-25)")
S = json.load(open(SUM, encoding="utf-8"))
for fam, col in (("baseline", "base_ret_pct"), ("F1", "f1_ret_pct"), ("F2", "f2_ret_pct"), ("F3", "f3_ret_pct")):
    r = ab[col].values / 100
    m1, m2 = (ab.yr <= 2019).values, (ab.yr >= 2020).values
    held = ab["f%s_held_mins" % fam[1]].mean() if fam != "baseline" else float("nan")
    P(f"   {fam:8s} winners {np.mean(r > 0) * 100:5.1f}%  mean {r.mean() * 100:+6.1f}%  money a year {money(r[m1], 4):+6.2f} / {money(r[m2], 6):+6.2f} / {money(r, 10):+6.2f}"
      f"  without the 2 best {money(np.sort(r)[:-2], 10):+6.2f}  1 minute late "
      + (f"{money(ab['f%s_ret_1m_late_pct' % fam[1]].values / 100, 10):+6.2f}  minutes held {held:.0f}" if fam != "baseline" else "-"))
for g in ("A", "B", "C"):
    s = tr[tr.trigger == g]
    m1, m2 = (s.yr <= 2019).values, (s.yr >= 2020).values
    P(f"   {g} n {len(s)}: " + " | ".join(f"{nm} {money(s[col].values[m1] / 100, 4):+.2f} / {money(s[col].values[m2] / 100, 6):+.2f} (winners {np.mean(s[col] > 0) * 100:.0f}%)"
                                   for nm, col in (("base", "base_ret_pct"), ("F1", "f1_ret_pct"), ("F2", "f2_ret_pct"), ("F3", "f3_ret_pct"))))

# step 0.4 descriptive
bb = ab.best_ret_before_base_pct.values
los = ab[ab.base_ret_pct <= 0]
P(f"   best bid before the baseline sale, A+B: median {np.median(bb):+.1f}%, mean {bb.mean():+.1f}%, >= +50%: {np.mean(bb >= 50) * 100:.0f}%, >= +100%: {np.mean(bb >= 100) * 100:.0f}%;"
  f" losers {len(los)}, of them up >= +25% first: {(los.best_ret_before_base_pct >= 25).sum()}")

# how the models sold
for fam in ("f1", "f2", "f3"):
    em = ab[f"{fam}_exit_min"].values
    intr = em < 955
    mor = (em < 660) & intr
    mid = (em >= 660) & (em < 840) & intr
    aft = (em >= 840) & intr
    early = (ab[f"{fam}_held_mins"].values < ((ab.base_exit_day.values - 1) * 389 + ab.base_exit_min.values - 570))
    P(f"   {fam}: sold during the day {intr.sum()} of {len(ab)} ({intr.mean() * 100:.0f}%): before 11:00 {mor.sum()}, 11:00-14:00 {mid.sum()}, after 14:00 {aft.sum()}; sold before the baseline {early.sum()} ({early.mean() * 100:.0f}%)")
for e in ("2021-09-30", "2020-03-23", "2019-10-02", "2021-07-19", "2020-06-12", "2024-12-19"):
    r = tr[tr.entry_date == e].iloc[0]
    P(f"   {e} {r.trigger} paid {r.paid}: baseline day {r.base_exit_day} {r.base_ret_pct:+.1f}% | F1 {r.f1_ret_pct:+.1f}% | F2 {r.f2_ret_pct:+.1f}% | F3 day {r.f3_exit_day} {r.f3_exit_time_et} {r.f3_ret_pct:+.1f}%")

# ---------------------------------------------------------------- 3. the profit + give-back rule, written again from the brief
need = sorted(set(q["date"].unique()))
sp = ds.dataset(SPY, format="parquet").to_table(columns=["d", "m", "high", "close"], filter=ds.field("d").isin(need)).to_pandas()
sp["d"] = sp["d"].astype(str).str[:10]
sp = sp[(sp.m >= 570) & (sp.m <= 959)].sort_values(["d", "m"], kind="mergesort")
SP = {k: (g["m"].values.astype(int), g["high"].values.astype(float), g["close"].values.astype(float)) for k, g in sp.groupby("d", sort=False)}
P(f"\n3. SPY minute days loaded {len(SP)} of {len(need)}")

TRD = []
for row in tr.itertuples():
    sym = row.symbol
    dl = days_of[sym]
    base_el = (row.base_exit_day - 1) * 389 + (row.base_exit_min - 570)
    # all positive bids in elapsed minutes from day 1 09:30
    el_pos, bid_pos = [], []
    for t in range(1, len(dl)):
        m, b = Q[(sym, dl[t])]
        ok = np.isfinite(b) & (b > 0)
        el_pos.append((t - 1) * 389 + m[ok] - 570)
        bid_pos.append(b[ok])
    el_pos, bid_pos = np.concatenate(el_pos), np.concatenate(bid_pos)
    # check points before the baseline sale: (elapsed, call return at T, SPY give-back from the highest price since day 1)
    cps = []
    hi = -1e18
    for t in range(1, row.base_exit_day + 1):
        m, b = Q[(sym, dl[t])]
        sm, sh, sc = SP[dl[t]]
        rh = np.maximum.accumulate(sh)
        for T in range(574, int(m[-1]), 5):
            si = np.searchsorted(sm, T, side="right") - 1
            qi = np.searchsorted(m, T, side="right") - 1
            if si < 0:
                continue
            hi_T = max(hi, rh[si])
            el = (t - 1) * 389 + T - 570
            if el >= base_el or qi < 0 or not (np.isfinite(b[qi]) and b[qi] > 0):
                continue
            f = np.searchsorted(el_pos, el + 1, side="left")
            if f >= len(el_pos):
                continue
            cps.append((el, (b[qi] - row.paid - CO) / row.paid, (hi_T - sc[si]) / hi_T, (bid_pos[f] - row.paid - CO) / row.paid, int(el_pos[f])))
        hi = max(hi, rh[-1])
    TRD.append(dict(e=row.entry_date, yr=row.yr, tg=row.trigger, base=row.base_ret_pct / 100, base_el=base_el, cps=np.array(cps).reshape(-1, 5),
                    el_pos=el_pos, bid_pos=bid_pos, paid=row.paid))


def f3(t, x, y):
    """(return, minutes held) under the rule; (None, None) = the baseline sale."""
    if x is None:
        return t["base"], t["base_el"]
    c = t["cps"]
    hit = np.flatnonzero((c[:, 1] >= x) & (c[:, 2] >= y))
    return (c[hit[0], 3], int(c[hit[0], 4])) if len(hit) else (t["base"], t["base_el"])


GRID = [(None, None)] + [(x, y) for x in (0.40, 0.60, 0.80, 1.00) for y in (0.002, 0.004, 0.006, 0.010)]
mine, held, picks = {}, {}, {}
for yv in sorted(set(t["yr"] for t in TRD)):
    trn = [t for t in TRD if t["yr"] != yv and t["tg"] in "AB"]
    best, bo = (None, None), -1e18
    for x, y in GRID:
        o = float(np.log(np.maximum(1 + 0.10 * np.array([f3(t, x, y)[0] for t in trn]), 1e-9)).sum())
        if o > bo + 1e-12:
            bo, best = o, (x, y)
    picks[yv] = best
    for t in TRD:
        if t["yr"] == yv:
            mine[t["e"]], held[t["e"]] = f3(t, *best)
P("   settings picked in each held-out year (profit, SPY give-back): " + ", ".join(f"{k}: {v}" for k, v in picks.items()))
ag_f3 = dict(zip(tr.entry_date, tr.f3_ret_pct / 100))
dif = [(e, mine[e], ag_f3[e]) for e in mine if abs(mine[e] - ag_f3[e]) > 0.0002]
P(f"   my version of the rule against Antigravity's per-trade results: {len(mine) - len(dif)} of {len(mine)} trades identical")
for x in dif[:10]:
    P("    differs:", x)
abT = [t for t in TRD if t["tg"] in "AB"]
r3 = np.array([mine[t["e"]] for t in abT])
rb = np.array([t["base"] for t in abT])
y3 = np.array([t["yr"] for t in abT])
P(f"   my F3, A+B: winners {np.mean(r3 > 0) * 100:.1f}%, money a year {money(r3[y3 <= 2019], 4):+.2f} / {money(r3[y3 >= 2020], 6):+.2f} / {money(r3, 10):+.2f}"
  f"  (baseline {money(rb[y3 <= 2019], 4):+.2f} / {money(rb[y3 >= 2020], 6):+.2f} / {money(rb, 10):+.2f})")

P("\n   the whole grid with hindsight (all 39 A+B trades, no held-out year): money a year 2016-19 / 2020-25 / all, trades changed")
for x, y in GRID:
    rr = np.array([f3(t, x, y)[0] for t in abT])
    ch = int(np.sum(np.abs(rr - rb) > 1e-9))
    tag = "  <- above the baseline in both halves" if (money(rr[y3 <= 2019], 4) > money(rb[y3 <= 2019], 4) and money(rr[y3 >= 2020], 6) > money(rb[y3 >= 2020], 6)) else ""
    P(f"    profit {x}, give-back {y}: {money(rr[y3 <= 2019], 4):+6.2f} / {money(rr[y3 >= 2020], 6):+6.2f} / {money(rr, 10):+6.2f}  changed {ch}{tag}")

# ---------------------------------------------------------------- 4. placebo again, own random numbers
rng = np.random.default_rng(7)
for fam in ("f1", "f2", "f3"):
    h = ab[f"{fam}_held_mins"].values.astype(int)
    real = money(ab[f"{fam}_ret_pct"].values / 100, 10)
    sc = []
    for _ in range(2000):
        hp = rng.permutation(h)
        rr = []
        for t, ht in zip(abT, hp):
            f = np.searchsorted(t["el_pos"], ht, side="left")
            if f < len(t["el_pos"]):
                rr.append((t["bid_pos"][f] - t["paid"] - CO) / t["paid"])
            else:
                rr.append((t["bid_pos"][-1] - t["paid"] - CO) / t["paid"])
        sc.append(money(rr, 10))
    sc = np.array(sc)
    P(f"\n4. placebo {fam}: model {real:+.2f}, shuffled holding times median {np.median(sc):+.2f}, model beats {np.mean(real > sc) * 100:.1f}% of 2,000 (Antigravity: {S['families'][{'f1': 'F1_optstop', 'f2': 'F2_logit', 'f3': 'F3_rules'}[fam]]['placebo']['pct_beat']}% of 300)")

# ---------------------------------------------------------------- 5. model minus baseline, trade by trade
P("\n5. model minus the simple exits, the same 39 trades paired (money a year at 10% sizing, 10 years)")
rng = np.random.default_rng(11)
ub = np.log(np.maximum(1 + 0.10 * ab.base_ret_pct.values / 100, 1e-9))
for fam in ("f1", "f2", "f3"):
    um = np.log(np.maximum(1 + 0.10 * ab[f"{fam}_ret_pct"].values / 100, 1e-9))
    dlt = (um - ub) * 10  # each trade's part of the yearly figure (x100 / 10 years)
    n = len(dlt)
    bs = np.array([dlt[rng.integers(0, n, n)].sum() for _ in range(20000)])
    ch = np.abs(dlt) > 1e-9
    P(f"   {fam}: difference {dlt.sum():+.2f} a year; 90% range {np.percentile(bs, 5):+.2f} to {np.percentile(bs, 95):+.2f}; share of resamples below zero {np.mean(bs < 0) * 100:.0f}%;"
      f" trades changed {ch.sum()}: better {int((dlt > 1e-9).sum())}, worse {int((dlt < -1e-9).sum())};"
      f" three worst {np.round(np.sort(dlt)[:3], 2).tolist()}, three best {np.round(np.sort(dlt)[-3:], 2).tolist()}")
    by = pd.Series(dlt).groupby(ab.yr.values).sum()
    P(f"       by year: " + ", ".join(f"{k} {v:+.1f}" for k, v in by.items()) + f" | years better {int((by > 1e-9).sum())}, worse {int((by < -1e-9).sum())}")
P("\ndone")
