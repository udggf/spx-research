"""'Morning flush, then trend up': plain rule, 2016-2023 and 2024 - Jul 2026 (PREREG_2026-11-26_flush-then-trend-day_v1.md). Laptop:
py -3.14 -I -X utf8 flush_then_trend_day_v1.py <panel parquet> <out dir>"""
import json, os, sys
import numpy as np, pandas as pd

PANEL, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, "flush_then_trend_day.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
A = pd.read_parquet(PANEL); A["d"] = A.d.astype(str)
rows = []; dayrec = []
for d, g in A.groupby("d"):
    if d in EARLY or len(g) < 385:
        continue
    g = g.set_index("m").sort_index(); c = g.close; v = g.volume; lo = g.low
    if 571 not in c.index or 955 not in c.index:
        continue
    o = c[571]; cs = c.loc[571:959]; path = np.abs(np.diff(cs.values)); cum = np.concatenate([[0], np.cumsum(path)]); cmap = dict(zip(cs.index, cum))
    lows = lo.loc[571:959]; run_low = lows.cummin(); argmin = {}
    best_m, best = None, np.inf
    for m_, x in lows.items():
        if x < best:
            best, best_m = x, m_
        argmin[m_] = (best, best_m)
    first_sig = first_ab = None
    for t in range(600, 901, 5):
        if t not in c.index:
            continue
        now = c[t]; er = abs(now - o) / cmap[t] if cmap.get(t, 0) > 0 else np.nan
        L, mL = argmin[t]; upA = now > o
        flushC = (L <= o * (1 - 0.0020)) and (t - mL >= 60)
        v1 = v.loc[max(mL - 29, 571):mL].mean(); v0 = v.loc[max(mL - 59, 571):max(mL - 30, 571)].mean() if mL - 30 >= 571 else np.nan
        dryD = bool(np.isfinite(v0) and v1 < v0)
        rows.append(dict(d=d, t=t, er=er, A=upA, C=flushC, D=dryD, to_close=(c[955] / now - 1) * 1e4))
    dayrec.append(d)
R = pd.DataFrame(rows); R["yr"] = R.d.str[:4]
cut = np.nanquantile(R.loc[R.yr <= "2019", "er"], 2 / 3); R["B"] = R.er >= cut
R["SIG"] = R.A & R.B & R.C & R.D; R["ABC"] = R.A & R.B & R.C; R["AB"] = R.A & R.B
P(f"days {R.d.nunique():,}, decision minutes {len(R):,}; trending-day cut (2016-19 top third of path efficiency) {cut:.3f}")
sigdays = set(R.loc[R.SIG, "d"]); abcdays = set(R.loc[R.ABC, "d"])


def first(mask, exclude=None):
    g = R[mask]
    if exclude is not None:
        g = g[~g.d.isin(exclude)]
    return g.sort_values(["d", "t"]).groupby("d").first().reset_index()


rng = np.random.default_rng(26); RES = {}
PER = {"2016-19": ("2016", "2019"), "2020-23": ("2020", "2023"), "2024-Jul 2026 (unseen)": ("2024", "2026")}
for pn, (a, b) in PER.items():
    m = (R.yr >= a) & (R.yr <= b)
    S = first(m & R.SIG); C_ = first(m & R.AB, exclude=sigdays); S3 = first(m & R.ABC, exclude=None); S3nd = first(m & R.ABC & ~R.D)
    def st(F):
        x = F.to_close.values
        if not len(x):
            return dict(days=0)
        bs = x[rng.integers(0, len(x), (10000, len(x)))]
        return dict(days=int(len(x)), up=round(float((x > 0).mean()), 4), up_ci=[round(float(q), 4) for q in np.percentile((bs > 0).mean(1), [2.5, 97.5])],
                    mean_bp=round(float(x.mean()), 2), mean_ci=[round(float(q), 2) for q in np.percentile(bs.mean(1), [2.5, 97.5])], median_bp=round(float(np.median(x)), 1),
                    first_entry_median=f"{int(F.t.median()) // 60:02d}:{int(F.t.median()) % 60:02d}")
    RES[pn] = dict(signal=st(S), comparison=st(C_), abc_any_volume=st(S3), abc_without_dry_volume=st(S3nd),
                   every_signal_minute=dict(n=int((m & R.SIG).sum()), up=round(float((R.loc[m & R.SIG, "to_close"] > 0).mean()), 4) if (m & R.SIG).any() else None,
                                            mean_bp=round(float(R.loc[m & R.SIG, "to_close"].mean()), 2) if (m & R.SIG).any() else None))
    s, cc = RES[pn]["signal"], RES[pn]["comparison"]
    P(f"\n=== {pn} ===")
    P(f"  SIGNAL days (A+B+C+D, first signal minute -> 15:55): {s['days']} days, up {s.get('up')} {s.get('up_ci')}, mean {s.get('mean_bp')} bp {s.get('mean_ci')}, median {s.get('median_bp')} bp, typical entry {s.get('first_entry_median')}")
    P(f"  comparison days (A+B, never C+D):                    {cc['days']} days, up {cc.get('up')}, mean {cc.get('mean_bp')} bp, typical entry {cc.get('first_entry_median')}")
    P(f"  A+B+C with dry volume or not (first minute):          {RES[pn]['abc_any_volume']['days']} days, up {RES[pn]['abc_any_volume'].get('up')}, mean {RES[pn]['abc_any_volume'].get('mean_bp')} bp")
    P(f"  A+B+C WITHOUT dry volume:                             {RES[pn]['abc_without_dry_volume']['days']} days, up {RES[pn]['abc_without_dry_volume'].get('up')}, mean {RES[pn]['abc_without_dry_volume'].get('mean_bp')} bp")
    P(f"  every signal minute: {RES[pn]['every_signal_minute']}")
    if s["days"]:
        for y in sorted(R.loc[m, "yr"].unique()):
            sy = S[S.d.str[:4] == y]; cy = C_[C_.d.str[:4] == y]
            P(f"    {y}: signal {len(sy)} days up {100 * (sy.to_close > 0).mean():.0f}% ({sy.to_close.mean():+.1f} bp) | comparison {len(cy)} days up {100 * (cy.to_close > 0).mean():.0f}% ({cy.to_close.mean():+.1f} bp)")
u = RES["2024-Jul 2026 (unseen)"]; s, cc = u["signal"], u["comparison"]
carries = bool(RES["2016-19"]["signal"]["up"] > RES["2016-19"]["comparison"]["up"] and RES["2020-23"]["signal"]["up"] > RES["2020-23"]["comparison"]["up"])
confirmed = bool(s["days"] >= 60 and s["up"] >= 0.55 and s["mean_bp"] > 0 and s["up"] - cc["up"] >= 0.05)
RES.update(plain_rule_carries_effect=carries, confirmed_on_unseen=confirmed)
P(f"\nPLAIN RULE CARRIES THE EFFECT ON 2016-2023: {carries}\nCONFIRMED ON 2024 - Jul 2026: {confirmed}")
json.dump(RES, open(os.path.join(OUT, "flush_then_trend_day_result.json"), "w"), indent=1); P("done")
