"""EXPLORATION X4 (exploratory, not pre-registered): does the model pick single out-of-the-money options on big days?
A. L5-O v1's own single-option trades (the only test where it could choose out-of-the-money strikes), split by how big the day turned out.
B. The exploratory call signal (first signal of the day above the training years' 80th percentile): the same day, the same minute,
   different strikes, all held to the 15:55 quote.
Usage: python -I explore_X4_otm_big_days_v1.py ~/mm
"""
import os
import sys

import numpy as np
import pandas as pd

MM = sys.argv[1]; OPTD = f"{MM}/in/opra_0dte"
NS = 392; COMM = 0.007; XCLOSE = 385; LAT = 1
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 100)
P = lambda *a: print(*a, flush=True)  # noqa: E731

pan = pd.read_parquet(f"{MM}/in/spy_1m_2016_2023_panel.parquet", columns=["d", "m", "open", "high", "low", "close"])
dayx = pan.groupby("d").agg(o=("open", "first"), h=("high", "max"), lo=("low", "min"), c=("close", "last"))
dayx["oc_bp"] = (dayx.c / dayx.o - 1) * 1e4; dayx["range_bp"] = (dayx.h - dayx.lo) / dayx.o * 1e4
optdays = sorted(pd.read_parquet(f"{MM}/out/L5O/L5O_oos_v1.parquet", columns=["date"]).date.unique())
dd = dayx.loc[dayx.index.isin(optdays)].copy()
cut = dd.oc_bp.abs().quantile(0.8)
dd["big"] = dd.oc_bp.abs() >= cut
P(f"days with same-day options: {len(dd)}; a BIG day = the open-to-close move is in the largest fifth (at least {cut:.0f} bp, about {cut / 100:.2f}%); {int(dd.big.sum())} big days")

# ---------------- A. v1's own trades
T = pd.read_csv(f"{MM}/out/L5O/L5O_single_option_trades_readable_v1.csv")
T = T[T.policy.str.startswith("A")].merge(dd[["oc_bp", "big"]], left_on="date", right_index=True, how="left")
T["strike_kind"] = np.where(T.option.str.contains("at the money"), "at the money", np.where(T.option.str.contains("1 strike"), "1 strike out", "2 strikes out"))
T["with_day"] = ((T.side == "call") & (T.oc_bp > 0)) | ((T.side == "put") & (T.oc_bp < 0))


def summ(g):
    return pd.Series(dict(trades=len(g), share_of_days=g.date.nunique(), winners_pct=round((g.result_usd > 0).mean() * 100, 1), mean_return_pct=round(g.return_pct.mean(), 1),
                          median_return_pct=round(g.return_pct.median(), 1), usd_per_trade=round(g.result_usd.mean(), 2), total_usd=round(g.result_usd.sum(), 0),
                          right_side_of_the_day_pct=round(g.with_day.mean() * 100, 1)))


P("\nA. L5-O v1 (held to its own exit, at most 120 minutes): what it bought on big days and on ordinary days")
P(T.groupby(["big", "strike_kind"]).apply(summ).to_string())
sh = T.groupby("big").apply(lambda g: pd.Series(dict(trades=len(g), out_of_the_money_share=round((g.strike_kind != "at the money").mean(), 3),
                                                     trades_per_day=round(len(g) / g.date.nunique(), 2), days=g.date.nunique())))
P("\nshare of its picks that were out of the money, and how often it traded:"); P(sh.to_string())
P(f"big days on which it traded at all: {T[T.big].date.nunique()} of {int(dd.big.sum())}; ordinary days: {T[~T.big].date.nunique()} of {int((~dd.big).sum())}")

# ---------------- B. the exploratory call signal, by strike, held to 15:55
R = pd.read_parquet(f"{MM}/out/X1/X1_rows_v1.parquet", columns=["date", "year", "minute", "spot", "p_call", "call_thr80", "call_thr90"])


def load_day(date):
    d = pd.read_parquet(os.path.join(OPTD, f"{date}.parquet"), columns=["bid_px_00", "ask_px_00", "symbol"])
    ts = d.index.tz_convert("America/New_York"); si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str); k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0) & (sym.str[12].values == "C")
    return pd.DataFrame(dict(k=k1000[ok] // 1000, s=si[ok], b=d["bid_px_00"].values[ok], a=d["ask_px_00"].values[ok])).set_index(["k", "s"])


OFFS = (-3, -2, -1, 0, 1, 2, 3)
LAB = {-3: "3 in the money", -2: "2 in the money", -1: "1 in the money", 0: "at the money", 1: "1 strike out", 2: "2 strikes out", 3: "3 strikes out"}
for nm, col in (("80th", "call_thr80"), ("90th", "call_thr90")):
    F1 = R[(R.p_call >= R[col]) & (R.minute <= 899)].sort_values(["date", "minute"]).groupby("date").head(1)
    rec = []
    for r_ in F1.itertuples(index=False):
        q = load_day(r_.date); k0 = int(np.floor(r_.spot + 0.5)); e = int(r_.minute) + 1 - 570 + LAT
        for off in OFFS:
            try:
                be, ae = q.loc[(k0 + off, e)]; bx, ax = q.loc[(k0 + off, XCLOSE)]
            except KeyError:
                continue
            if not (np.isfinite(ae) and np.isfinite(be) and ae >= 0.05 and ae >= be and np.isfinite(bx) and bx >= 0):
                continue
            rec.append((r_.date, r_.year, off, ae, (bx - ae - 2 * COMM) / ae, (bx - ae - 2 * COMM) * 100))
    E = pd.DataFrame(rec, columns=["date", "year", "off", "ask", "r", "usd"]).merge(dd[["oc_bp", "big"]], left_on="date", right_index=True, how="left")
    full = E.groupby("date").off.nunique(); keep = full[full == len(OFFS)].index         # the same days for every strike
    E = E[E.date.isin(keep)]
    rs = np.random.default_rng(1)
    P(f"\nB. THE CALL SIGNAL (first signal of the day above the {nm} percentile), one call held to 15:55, by strike; the same {E.date.nunique()} days for every strike "
      f"({int(E[E.off == 0].big.sum())} of them turned out big; {int((E[E.off == 0].big & (E[E.off == 0].oc_bp > 0)).sum())} big UP days)")
    for off in OFFS:
        g = E[E.off == off]; v = g.r.values
        bs = np.array([v[rs.integers(0, len(v), len(v))].mean() for _ in range(2000)])
        by = g.groupby("year").r.mean(); dy = g.groupby("year").usd.sum()
        no2 = g.groupby("year").r.apply(lambda s: s.sort_values().iloc[:-2].mean() if len(s) > 4 else np.nan)
        up = g[g.big & (g.oc_bp > 0)]; rest = g[~(g.big & (g.oc_bp > 0))]
        P(f"{LAB[off]:<15} premium ${g.ask.mean() * 100:>4.0f} | mean {v.mean() * 100:+6.1f}% [{np.percentile(bs, 2.5) * 100:+.1f}, {np.percentile(bs, 97.5) * 100:+.1f}] | median {np.median(v) * 100:+5.0f}% | "
              f"winners {float((v > 0).mean()):.2f} | at least doubled {float((v >= 1).mean()):.2f} | lost over 90% {float((v <= -0.9).mean()):.2f} | $ a trade {g.usd.mean():+6.2f} | "
              f"total ${g.usd.sum():+7,.0f} | positive years {int((by > 0).sum())}/{len(by)} | without each year's 2 best days {no2.mean() * 100:+6.1f}% | "
              f"on big up days {up.r.mean() * 100:+6.0f}% (${up.usd.mean():+.0f}), other days {rest.r.mean() * 100:+5.0f}% (${rest.usd.mean():+.0f})")
P("\ndone")
