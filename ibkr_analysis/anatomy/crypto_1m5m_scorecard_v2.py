"""v2 (8 Dec, label fix: start average = the 60 s BEFORE the open). PREREG_2026-12-08_crypto-1m5m-scorecard_v1.md: seven votes from 1-minute / 5-minute bars (SPY hourly card style), points fitted on BTC + ETH 2025,
checked on Jan - Oct 2026, then used as a skip (C1) or stake (C2) rule on the 574 trades. train2 ~/mm/crypto1s. Rules fixed before this ran."""
import datetime as dt
import os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

B = os.path.expanduser("~/mm/crypto1s")
VOTES = ["rsi_turn", "boll_turn", "contraction_break", "solid_5m", "hour_turn", "heavy_vol", "run_1m"]


def day_parts(coin, day):
    f = f"{B}/{coin}/{day}.parquet"
    if not os.path.exists(f): return None, None
    d = pd.read_parquet(f); ts = d.ts.values; mid = ((d.high + d.low) / 2).values; vol = d.volume.values
    g = ts // 900; sec = ts % 900
    lab = pd.DataFrame({"first": pd.Series(mid[sec < 60]).groupby(g[sec < 60]).mean(), "last": pd.Series(mid[sec >= 840]).groupby(g[sec >= 840]).mean()})
    one = pd.DataFrame({"id": (ts + 5) // 60, "ts": ts, "mid": mid, "vol": vol}).groupby("id").agg(
        t_first=("ts", "min"), o=("mid", "first"), c=("mid", "last"), h=("mid", "max"), l=("mid", "min"), v=("vol", "sum"))
    return lab, one


def build(coin, d0, d1):
    """Votes and proxy label for every window of coin with t0 in [d0, d1] (dates)."""
    days = [d0 - dt.timedelta(days=2) + dt.timedelta(days=i) for i in range((d1 - d0).days + 3)]
    labs, ones = [], []
    for d in days:
        lb, on = day_parts(coin, d.isoformat())
        if lb is not None: labs.append(lb); ones.append(on)
    if not ones: return None
    lab = pd.concat(labs); one = pd.concat(ones).sort_values("t_first")
    one = one.groupby(level=0).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))   # bars across midnight
    one = one.reindex(np.arange(one.index.min(), one.index.max() + 1))
    five = one.groupby(one.index // 5).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
    five = five.reindex(np.arange(five.index.min(), five.index.max() + 1))
    c5 = five.c
    dlt = c5.diff(); up_ = dlt.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn_ = (-dlt.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + up_ / dn_)
    m20 = c5.rolling(20).mean(); s20 = c5.rolling(20).std(); lo_b, hi_b = m20 - 2 * s20, m20 + 2 * s20
    body5 = five.c - five.o; rng5 = five.h - five.l
    v12 = five.v.shift(1).rolling(12).mean()
    body1 = one.c - one.o
    r60h = one.h.rolling(60).max(); r60l = one.l.rolling(60).min(); rng60 = r60h - r60l
    pre_h = one.h.shift(5).rolling(55).max(); pre_l = one.l.shift(5).rolling(55).min()
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()),
                    int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 900)
    i1 = t0s // 60 - 1; i5 = t0s // 300 - 1
    W = pd.DataFrame({"coin": coin, "t0": t0s})
    g = lambda s, i: s.reindex(i).values  # noqa: E731
    r_now, r_prev = g(rsi, i5), g(rsi, i5 - 1)
    W["rsi_turn"] = np.where((r_prev < 30) & (r_now > r_prev), 1, np.where((r_prev > 70) & (r_now < r_prev), -1, 0))
    cp, cn = g(c5, i5 - 1), g(c5, i5)
    W["boll_turn"] = np.where((cp < g(lo_b, i5 - 1)) & (cn >= g(lo_b, i5)), 1, np.where((cp > g(hi_b, i5 - 1)) & (cn <= g(hi_b, i5)), -1, 0))
    rg = pd.Series(g(rng60, i1)); pct = rg.rolling(97).apply(lambda x: (x[:-1] < x[-1]).mean() if np.isfinite(x).all() else np.nan, raw=True).values
    quiet = pct < 0.2
    W["contraction_break"] = np.where(quiet & (cn > g(pre_h, i1)), 1, np.where(quiet & (cn < g(pre_l, i1)), -1, 0))
    b5, r5 = g(body5, i5), g(rng5, i5)
    W["solid_5m"] = np.where((r5 > 0) & (np.abs(b5) >= 0.7 * r5), np.sign(b5), 0)
    c1 = one.c; last60 = g(c1, i1) - g(c1, i1 - 60); prev60 = g(c1, i1 - 60) - g(c1, i1 - 120)
    W["hour_turn"] = np.where(np.sign(last60) * np.sign(prev60) < 0, np.sign(last60), 0)
    W["heavy_vol"] = np.where(g(five.v, i5) >= 2 * g(v12, i5), np.sign(b5), 0)
    b1a, b1b, b1c = g(body1, i1), g(body1, i1 - 1), g(body1, i1 - 2)
    W["run_1m"] = np.where((b1a > 0) & (b1b > 0) & (b1c > 0), 1, np.where((b1a < 0) & (b1b < 0) & (b1c < 0), -1, 0))
    W["label"] = (lab["last"].reindex(t0s // 900).values >= lab["last"].reindex(t0s // 900 - 1).values).astype(float)   # v2: start = the 60 s BEFORE the open
    W.loc[np.isnan(lab["last"].reindex(t0s // 900).values) | np.isnan(lab["last"].reindex(t0s // 900 - 1).values), "label"] = np.nan
    W[VOTES] = W[VOTES].fillna(0).astype(int)
    return W


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def span(coins, a, b):
    return pd.concat([w for c in coins for x, y in months(a, b) if (w := build(c, x, y)) is not None], ignore_index=True)


BUILD = span(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)).dropna(subset=["label"])
CHECK = span(["BTC", "ETH"], dt.date(2026, 1, 1), dt.date(2026, 10, 31)).dropna(subset=["label"])
print(f"build windows {len(BUILD)}, check windows {len(CHECK)}; votes non-zero share on build: " + ", ".join(f"{v} {np.mean(BUILD[v] != 0):.0%}" for v in VOTES))
lr = LogisticRegression(C=1e6, max_iter=1000).fit(BUILD[VOTES], BUILD.label)
pts = np.round(lr.coef_[0], 1); print("points:", dict(zip(VOTES, pts)))
S_b = BUILD[VOTES].values @ pts; T = float(np.quantile(np.abs(S_b[S_b != 0]), 0.8)); print(f"T = {T:.2f}")
for nm, Wd in (("build 2025", BUILD), ("check Jan-Oct 2026", CHECK)):
    S = Wd[VOTES].values @ pts; m = np.abs(S) >= T - 1e-9
    hit = np.mean((S[m] > 0) == (Wd.label.values[m] == 1))
    print(f"{nm}: acts on {m.mean():.1%} of windows, hit rate {hit:.1%} ({m.sum()} windows); all non-zero scores: {np.mean((S[S != 0] > 0) == (Wd.label.values[S != 0] == 1)):.1%}")

# ---- the 574 trades
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T (trades), HOLD, stats  (note: rebinds T)
TR = T  # noqa: F821
NOW = span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 15), dt.date(2026, 12, 5))
TR = TR.merge(NOW[["coin", "t0"] + VOTES], on=["coin", "t0"], how="left"); assert len(TR) == 574
print(f"trades without votes: {TR[VOTES[0]].isna().sum()}")
Thr = float(np.quantile(np.abs(S_b[S_b != 0]), 0.8))
s = (TR[VOTES].fillna(0).values @ pts) * np.where(TR.side == "Up", 1, -1)
agree, disagree = s >= Thr - 1e-9, s <= -Thr + 1e-9
print(f"trades the card strongly agrees with {agree.sum()}, disagrees with {disagree.sum()}")
for nm, m in (("agrees", agree), ("disagrees", disagree), ("neither", ~agree & ~disagree)):
    print(f"  {nm}: trades {m.sum()}, won {TR.win[m].mean():.0%}, {HOLD[m].mean():+.1%} a trade, total {HOLD[m].sum():+.1f}")  # noqa: F821
H = stats(HOLD); L = TR.win.values == 0  # noqa: F821
days = np.arange(TR.t0.min() // 86400, TR.t0.max() // 86400 + 1)


def extra(r):
    d = pd.Series(np.nan_to_num(r), index=TR.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)
    pw = pd.Series(np.nan_to_num(r), index=TR.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    return d.min(), (np.maximum.accumulate(cum) - cum).max()


wH, dH = extra(HOLD)  # noqa: F821
k = ~disagree; r = np.where(k, HOLD, np.nan); S1 = stats(r); wd, dd = extra(r); better = sum(a > b for a, b in zip(S1["wk"], H["wk"]))  # noqa: F821
rng = np.random.default_rng(0); rnd = []
for _ in range(2000):
    kk = np.zeros(len(TR), bool); kk[rng.choice(len(TR), k.sum(), replace=False)] = True; rnd.append(stats(np.where(kk, HOLD, np.nan))["sharpe"])  # noqa: F821
pct = float(np.mean(np.array(rnd) < S1["sharpe"]))
q1 = S1["sharpe"] >= H["sharpe"] + 1.0 and S1["total"] >= 0.9 * H["total"] and dd <= dH + 1e-9 and better >= 2 and pct >= 0.95
print(f"HOLD: total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, worst day {wH:+.1f}, drop {dH:.1f}, weeks {H['wk']}")
print(f"C1 skip strong disagreement: trades {S1['n']} | removed losses {int((~k & L).sum())}, wins {int((~k & ~L).sum())} | total {S1['total']:+.1f} "
      f"({100 * S1['total'] / H['total']:.0f}%) | Sharpe {S1['sharpe']:.1f} | worst day {wd:+.1f} | drop {dd:.1f} | weeks {S1['wk']} ({better}/3) | "
      f"beats {pct:.0%} of random skips | {'QUALIFIES' if q1 else 'no'}")
st = np.where(agree, 1.5, np.where(disagree, 0.5, 1.0)); st = st / st.mean(); r2 = HOLD * st; S2 = stats(r2); wd2, dd2 = extra(r2)  # noqa: F821
b2 = sum(a > b for a, b in zip(S2["wk"], H["wk"]))
q2 = S2["sharpe"] >= H["sharpe"] + 1.0 and S2["total"] >= 0.9 * H["total"] and b2 >= 2
print(f"C2 stake by the card: total {S2['total']:+.1f} ({100 * S2['total'] / H['total']:.0f}%) | Sharpe {S2['sharpe']:.1f} | worst day {wd2:+.1f} | "
      f"drop {dd2:.1f} | weeks {S2['wk']} ({b2}/3) | {'QUALIFIES' if q2 else 'no'}")
