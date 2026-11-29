"""Daily data set for options with 1-5 trading days left (owner, 18 Nov 2026). End-of-day chains with REAL bid/ask (Kaggle, CC0),
2014-2023 only; 2024 and 2025 are LOCKED and never read. Decision at today's close; everything used is known by then.
Trades: buy the at-the-money call, put or both at the ASK today; sell at the BID 1, 2 or 3 trading days later, or hold to expiry
(settled on the underlying, no exit cost). Commission $1.04 per leg each time a leg is traded (broker minimum + fees)."""
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).parent
P = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
FEE = 1.04
COLS = ["date", "expiry", "strike", "right", "bid", "ask", "volume", "open_interest", "implied_volatility", "gamma"]
frames = []
for y in range(2014, 2024):
    t = pq.read_table(P, columns=COLS, filters=[("date", ">=", f"{y}-01-01"), ("date", "<", f"{y + 1}-01-01")]).to_pandas()
    t["date"] = t.date.astype(str).str[:10]; t["expiry"] = t.expiry.astype(str).str[:10]
    t = t[(t.date < "2024-01-01")]; t["cal"] = (pd.to_datetime(t.expiry) - pd.to_datetime(t.date)).dt.days
    t = t[(t.cal >= 0) & (t.cal <= 45)]; t["cp"] = np.where(t.right.astype(str).str[0].str.lower() == "c", 1, -1).astype("int8")
    frames.append(t.drop(columns=["right"])); print(y, len(t), flush=True)
A = pd.concat(frames, ignore_index=True); del frames
assert A.date.max() < "2024-01-01"
days = sorted(A.date.unique()); di = {d: i for i, d in enumerate(days)}
A["mid"] = (A.bid + A.ask) / 2
# underlying at the option close, from put-call parity on the nearest expiry that is not today
S = {}
for d, g in A[A.cal >= 1].groupby("date"):
    e = g.expiry.min(); h = g[g.expiry == e]
    c = h[h.cp == 1].groupby("strike").mid.mean(); p = h[h.cp == -1].groupby("strike").mid.mean()
    j = pd.concat([c.rename("c"), p.rename("p")], axis=1).dropna(); j = j[(j.c > 0.05) & (j.p > 0.05)]
    if len(j):
        k = (j.c - j.p).abs().idxmin(); S[d] = float(k + j.c[k] - j.p[k])
Sser = pd.Series(S).sort_index(); lr = np.log(Sser).diff()
feat_day = pd.DataFrame({"S": Sser, "ret1": lr * 100, "ret5": np.log(Sser / Sser.shift(5)) * 100, "ret20": np.log(Sser / Sser.shift(20)) * 100,
                         "rv5": lr.rolling(5).std() * np.sqrt(252), "rv10": lr.rolling(10).std() * np.sqrt(252), "rv20": lr.rolling(20).std() * np.sqrt(252),
                         "absret1": lr.abs() * 100, "dd20": (Sser / Sser.rolling(20).max() - 1) * 100})
px = A.set_index(["date", "expiry", "strike", "cp"])[["bid", "ask", "implied_volatility"]]; px = px[~px.index.duplicated()].sort_index()
rows = []
for d, g in A.groupby("date"):
    if d not in S or di[d] < 25:
        continue
    s = S[d]; K = float(round(s)); i = di[d]
    near = g[(g.cal <= 7)]; cv, pv = near[near.cp == 1].volume.sum(), near[near.cp == -1].volume.sum()
    w = g[(g.strike > s * 0.9) & (g.strike < s * 1.1)]
    gl = w.gamma.to_numpy(float) * w.open_interest.to_numpy(float) * 100 * s * s * 0.01 / 1e9
    gx_net = float((gl * w.cp.to_numpy()).sum()); gx_abs = float(np.abs(gl).sum())
    m30 = g[(g.cal >= 25) & (g.cal <= 40) & (g.strike == K)]; iv30 = float(m30.implied_volatility.mean()) if len(m30) else np.nan
    for e in sorted(g[g.cal >= 1].expiry.unique()):
        if e not in di:
            continue
        b = di[e] - i
        if not 1 <= b <= 5:
            continue
        try:
            c0, p0 = px.loc[(d, e, K, 1)], px.loc[(d, e, K, -1)]
        except KeyError:
            continue
        if not (c0.ask > 0.05 and p0.ask > 0.05 and c0.ask >= c0.bid and p0.ask >= p0.bid):
            continue
        cost_c, cost_p = c0.ask * 100 + FEE, p0.ask * 100 + FEE
        r = dict(date=d, expiry=e, bdte=b, S=s, K=K, c_ask=float(c0.ask), p_ask=float(p0.ask), cost_c=cost_c, cost_p=cost_p,
                 f_bdte=b, f_dow=pd.Timestamp(d).dayofweek, f_strad_pct=(c0.ask + p0.ask) / s * 100, f_iv=float((c0.implied_volatility + p0.implied_volatility) / 2),
                 f_iv_over_30=float((c0.implied_volatility + p0.implied_volatility) / 2) / iv30 if iv30 == iv30 and iv30 > 0 else np.nan,
                 f_spread_pct=float(((c0.ask - c0.bid) + (p0.ask - p0.bid)) / (c0.ask + p0.ask) * 100), f_cp_price=float(np.log(c0.ask / p0.ask)), f_money=(s - K) / s * 100,
                 f_pc_vol=float(pv / max(1.0, cv + pv)), f_vol_tot=float(np.log1p(cv + pv)), f_gx_net=gx_net, f_gx_norm=gx_net / gx_abs if gx_abs > 0 else np.nan, f_gx_abs=gx_abs)
        for kk, nm in ((2, "w2"), (5, "w5")):                       # smile: wing prices relative to the at-the-money straddle
            try:
                r[f"f_curv_{nm}"] = float((px.loc[(d, e, K + kk, 1)].ask + px.loc[(d, e, K - kk, -1)].ask) / (c0.ask + p0.ask)); r[f"f_skew_{nm}"] = float(np.log(max(0.01, px.loc[(d, e, K - kk, -1)].ask) / max(0.01, px.loc[(d, e, K + kk, 1)].ask)))
            except KeyError:
                r[f"f_curv_{nm}"] = r[f"f_skew_{nm}"] = np.nan
        for h in (1, 2, 3):                                         # sell at the bid h trading days later (only while the option is still alive)
            if h < b and i + h < len(days):
                d2 = days[i + h]
                try:
                    cb, pb = float(px.loc[(d2, e, K, 1)].bid), float(px.loc[(d2, e, K, -1)].bid)
                    r[f"c_h{h}"] = ((cb * 100 - FEE) - cost_c) / cost_c * 100; r[f"p_h{h}"] = ((pb * 100 - FEE) - cost_p) / cost_p * 100
                    r[f"s_h{h}"] = ((cb + pb) * 100 - 2 * FEE - cost_c - cost_p) / (cost_c + cost_p) * 100
                except KeyError:
                    pass
        if e in S:                                                  # hold to expiry: settled on the underlying at the expiry close
            se = S[e]; ci, pi = max(0.0, se - K) * 100, max(0.0, K - se) * 100
            r["c_exp"] = (ci - cost_c) / cost_c * 100; r["p_exp"] = (pi - cost_p) / cost_p * 100; r["s_exp"] = (ci + pi - cost_c - cost_p) / (cost_c + cost_p) * 100
            r["move_exp_pct"] = abs(se / s - 1) * 100
        rows.append(r)
D = pd.DataFrame(rows).merge(feat_day.drop(columns=["S"]).add_prefix("f_").reset_index().rename(columns={"index": "date"}), on="date", how="left")
D["f_strad_vs_rv"] = D.f_strad_pct / (D.f_rv10 * 100 * np.sqrt(D.bdte / 252) * 0.8)
# daily volatility indices (today's close), SqueezeMetrics (yesterday's), event and earnings calendars (scheduled in advance)
R = r"D:\0dte\market_data\hf_gemini"
def cb(name, col="CLOSE"):
    c = pd.read_csv(R + rf"\cboe_{name}_daily_pre20251103.csv"); c.columns = [x.upper() for x in c.columns]; c["date"] = pd.to_datetime(c.DATE).dt.strftime("%Y-%m-%d")
    return c[c.date < "2024-01-01"].set_index("date")[col]
vix, v9, v3, vv, sk = cb("vix"), cb("vix9d"), cb("vix3m"), cb("vvix", "VVIX"), cb("skew", "SKEW")
V = pd.DataFrame({"f_vix": vix, "f_vix_chg1": vix.pct_change() * 100, "f_9d_over_vix": v9 / vix, "f_vix_over_3m": vix / v3, "f_vvix": vv, "f_skewidx": sk}).reset_index()
D = D.merge(V, on="date", how="left")
sq = pd.read_csv(R + r"\batch4\squeezemetrics_dix_gex.csv"); sq["date"] = sq.date.astype(str).str[:10]; sq = sq[sq.date < "2024-01-01"].sort_values("date")
sq["f_sq_dix"] = sq.dix.shift(1); sq["f_sq_gex"] = sq.gex.shift(1) / 1e9
D = D.merge(sq[["date", "f_sq_dix", "f_sq_gex"]], on="date", how="left")
ev = pd.read_csv(R + r"\us_events_2018_2024.csv"); ev = ev[(ev.unscheduled != 1) & (ev.date < "2024-02-01")]
er = pd.read_csv(R + r"\batch3\earnings_megacap.csv"); er = er[er.date < "2024-02-01"]
def count_between(dates, lo, hi):          # scheduled events strictly after today and up to the expiry day
    return int(((dates > lo) & (dates <= hi)).sum())
for nm, sel in (("fomc", ev[ev.event == "FOMC_RATE"].date), ("cpi", ev[ev.event == "CPI"].date), ("nfp", ev[ev.event == "NFP"].date)):
    arr = np.array(sorted(sel)); D[f"f_ev_{nm}_in_life"] = [count_between(arr, a, b) if a >= "2018-01-01" else np.nan for a, b in zip(D.date, D.expiry)]
ea = np.array(sorted(er.date))
D["f_earn_tonight"] = [float((ea == a).sum()) if a >= "2018-01-01" else np.nan for a in D.date]             # after-close reports tonight move tomorrow's open
D["f_earn_in_life"] = [count_between(ea, a, b) + float((ea == a).sum()) if a >= "2018-01-01" else np.nan for a, b in zip(D.date, D.expiry)]
D.to_parquet(HERE / "daily_2014_2023.parquet", index=False)
print("rows", len(D), "days", D.date.nunique(), D.date.min(), D.date.max(), "| by bdte", D.bdte.value_counts().sort_index().to_dict())
print("blind buyer, mean return %:", {c: round(float(D[c].mean()), 2) for c in ("s_h1", "s_exp", "c_h1", "c_exp", "p_h1", "p_exp")})
