"""Data audit, SPX option quotes (owner 27 Nov 2026: "make sure no inherent data issue"). train2:
  cd ~/mm/gex && nice -n 10 ~/mm/venv/bin/python -I spx_quote_audit_v1.py ~/mm/gex/friend_spx > spx_quote_audit_v1.out
Per day (same-day SPXW only, the contracts a 0DTE test trades):
- coverage: first / last quote minute (New York), minutes with quotes;
- crossed quotes (bid > ask, both > 0) and zero / missing bids;
- implied SPX each minute from put-call parity at the strike where |call mid - put mid| is smallest (S = K + C - P; same-day, so carry ~0);
  minutes with no two-sided at-the-money pair; one-minute jumps > 0.3% in implied SPX that reverse the next minute (bad-print shape);
- the 09:31 implied SPX against the band centre (SPY 09:30 open x 10.05), and whether price left the +-5% strike band during the day;
- at-the-money spread as % of mid (median)."""
import glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd

D = sys.argv[1]


def one(f):
    day = os.path.basename(f)[:10]; yymmdd = day[2:4] + day[5:7] + day[8:10]
    q = pd.read_parquet(f)
    out = dict(day=day, rows=len(q))
    if not len(q): return out
    s = q.symbol.astype(str)
    q = q.assign(root=s.str[:6].str.strip(), exp=s.str[6:12], right=s.str[12], K=s.str[13:].astype(int) / 1000)
    t = pd.to_datetime(q.ts_recv).dt.tz_convert("America/New_York"); q["min"] = t.dt.hour * 60 + t.dt.minute
    b, a = q.bid_px_00.astype(float), q.ask_px_00.astype(float)
    out.update(first=int(q["min"].min()), last=int(q["min"].max()), crossed=int(((b > a) & (b > 0) & (a > 0)).sum()),
               nobid_share=float((~(b > 0)).mean()))
    z = q[(q.root == "SPXW") & (q.exp == yymmdd)].copy()
    out["dte0_symbols"] = int(z.symbol.nunique())
    if not len(z): return out
    z["mid"] = (z.bid_px_00.astype(float) + z.ask_px_00.astype(float)) / 2
    z = z[(z.bid_px_00 > 0) & (z.ask_px_00 > 0) & (z.ask_px_00 >= z.bid_px_00)]
    c = z[z.right == "C"].set_index(["min", "K"]).mid; p = z[z.right == "P"].set_index(["min", "K"]).mid
    j = pd.concat([c.rename("C"), p.rename("P")], axis=1, join="inner").reset_index()
    j["gap"] = (j.C - j.P).abs(); j = j.loc[j.groupby("min").gap.idxmin()].set_index("min").sort_index()
    S = (j.K + j.C - j.P)
    mins = [m for m in range(571, 960)]
    out["minutes_no_atm_pair"] = int(sum(m not in S.index for m in mins))
    r = S.pct_change() * 100; rr = r.shift(-1)
    out["S_spikes"] = int(((r.abs() > 0.3) & (rr.abs() > 0.3) & (np.sign(r) != np.sign(rr))).sum())
    est = float(q.spx_est_open.iloc[0]); out["est"] = est
    if len(S): out["open_vs_est_pct"] = float((S.iloc[0] / est - 1) * 100); out["max_out_of_band"] = bool(((S / est - 1).abs() > 0.05).any())
    zz = z[(z["min"] >= 600) & (z["min"] <= 900)]
    atm = zz[(zz.K - zz["min"].map(S)).abs() <= 5]
    out["atm_spread_pct"] = float(((atm.ask_px_00 - atm.bid_px_00) / ((atm.ask_px_00 + atm.bid_px_00) / 2)).median() * 100) if len(atm) else np.nan
    return out


files = sorted(glob.glob(os.path.join(D, "*.cbbo.parquet")))
with ProcessPoolExecutor(4) as ex:
    rows = list(ex.map(one, files))
T = pd.DataFrame(rows).sort_values("day"); T.to_csv("spx_quote_audit_v1_days.csv", index=False)
print("days", len(T), T.day.min(), "..", T.day.max())
print("first quote minute counts:", T["first"].value_counts().head(3).to_dict(), "| last:", T["last"].value_counts().head(3).to_dict())
print("days with no same-day SPXW symbols:", list(T[T.dte0_symbols.fillna(0) == 0].day)[:20])
print("crossed quotes: total", int(T.crossed.sum()), "| days with any", int((T.crossed > 0).sum()))
print("share of quote rows with no bid: median", round(T.nobid_share.median(), 3), "(far out-of-the-money options often have no bid)")
print("minutes 09:31-15:59 with no two-sided ATM call/put pair: median", T.minutes_no_atm_pair.median(), "| days with > 10:",
      list(T[T.minutes_no_atm_pair > 10].day)[:20])
print("implied-SPX one-minute spikes that reverse (> 0.3%): total", int(T.S_spikes.sum()), "| days:", list(T[T.S_spikes > 0].day)[:20])
print("09:31 implied SPX vs band centre (SPY open x 10.05), %: median", round(T.open_vs_est_pct.median(), 3), "| 1st / 99th pct",
      round(T.open_vs_est_pct.quantile(0.01), 3), round(T.open_vs_est_pct.quantile(0.99), 3))
print("days where SPX left the +-5% strike band:", list(T[T.max_out_of_band == True].day))
print("ATM spread % of mid (10:00-15:00), median by year:", T.assign(y=T.day.str[:4]).groupby("y").atm_spread_pct.median().round(2).to_dict())
