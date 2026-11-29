"""Dip-buy calls v2.0 (STRATEGY_2026-11-25_dip-buy-calls-v2.0.md) on the unseen year with REAL option quotes (owner's Databento SPY chain,
cbbo-1m), US$5,000, sizes 15 / 10 / 5% of the account in premium (fwd_v20_tracker_v1.TRIG). Signals = the tracker's own signals().
Entry and exit at the 15:55 New York quote. Contract: nearest listed expiry on or after the tracker's target expiry, nearest listed strike to round(mult x close).
If the exit rule has not fired by the expiry day, the call is sold at that day's 15:55 quote (implementation detail; the tracker values it at
intrinsic). Two fills: mid (limit at the mid) and ask / bid (worst case). Skip if the spread is > 10% of the mid (card rule).
usage (train2): python -I dipcalls_oos_v1.py <out dir>"""
import os, sys, json
import numpy as np, pandas as pd, pyarrow.parquet as pq

HOME = os.path.expanduser("~"); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
CH = f"{HOME}/mm/in/owner_spy_chain_20251103_20261030/options"
sys.path.insert(0, f"{HOME}/fwdV")
from fwd_v20_tracker_v1 import signals, expiry_for, TRIG  # noqa: E402
S = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv"); S["date"] = S.date.astype(str).str[:10]; dv = pd.read_csv(f"{HOME}/fwdD/data/SPY_div_current.csv")
VX = pd.read_csv(f"{HOME}/mm/oos/VIX_History_ext.csv"); VX["date"] = pd.to_datetime(VX.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vm = VX.set_index("date").CLOSE
G = signals(S, dv, np.array([vm.get(x, np.nan) for x in S.date.values])); d, c, ex5 = G["d"], G["c"], G["ex5"]
FILES = {f[:10] for f in os.listdir(CH) if f.endswith(".parquet")}
T0, T1 = "2025-11-03", "2026-10-29"
_cache = {}


def chain(day):
    if day not in _cache:
        t = pq.read_table(os.path.join(CH, f"{day}.parquet"), columns=["symbol", "ts_recv", "bid_px_00", "ask_px_00"]).to_pandas()
        ts = t.ts_recv.dt.tz_convert("America/New_York"); t = t[(ts.dt.hour == 15) & (ts.dt.minute <= 55) & (ts.dt.minute >= 45)].copy()
        t["m"] = ts[t.index].dt.minute; t = t.sort_values("m").groupby("symbol").tail(1)
        t = t[t.symbol.str[12] == "C"].copy(); t["exp"] = pd.to_datetime("20" + t.symbol.str[6:12], format="%Y%m%d"); t["K"] = t.symbol.str[13:].astype(int) / 1000
        _cache.clear(); _cache[day] = t
    return _cache[day]


def quote(day, sym):
    t = chain(day); r = t[t.symbol == sym]
    if r.empty or not (r.bid_px_00.iloc[0] > 0) or not (r.ask_px_00.iloc[0] > 0):
        return None
    return float(r.bid_px_00.iloc[0]), float(r.ask_px_00.iloc[0]), int(r.m.iloc[0])


idx = [t for t in range(len(d)) if T0 <= d[t] <= T1 and d[t] in FILES]
res = {}
for mode in ("mid", "ask_bid"):
    for whole in (False, True):
        acct = 5000.0; pos = None; last_exit = -1; tr = []; skipped = []
        for t in idx:
            if pos is not None:
                held = t - pos["i"]; R = TRIG[pos["tg"]]
                out = held >= 5 if R["exit"] == "X4" else (bool(ex5[t]) or held >= 10)
                expiring = pd.Timestamp(d[t]) >= pos["exp"]
                if out or expiring or t == idx[-1]:
                    q = quote(d[t], pos["sym"]); p1 = (q[0] + q[1]) / 2 if (q and mode == "mid") else (q[0] if q else 0.0)
                    pnl = pos["n"] * 100 * (p1 - pos["p0"]); acct += pnl
                    tr.append(dict(entry=d[pos["i"]], exit=d[t], trigger=pos["tg"], symbol=pos["sym"].replace(" ", ""), contracts=round(pos["n"], 3), prem_in=round(pos["p0"], 2),
                                   prem_out=round(p1, 2), ret_pct=round((p1 / pos["p0"] - 1) * 100, 1), pnl=round(pnl, 2), account=round(acct, 2), days=held,
                                   why="rule" if out else ("expiry" if expiring else "end of data")))
                    pos = None; last_exit = t; continue
            if pos is None and t > last_exit:
                for tg in ("A", "B", "C"):
                    if not G[tg][t]:
                        continue
                    R = TRIG[tg]; K = float(round(R["mult"] * c[t])); ex = expiry_for(d[t], R["mind"], friday=(tg == "A"))
                    ch = chain(d[t]); cand = ch[ch.exp >= ex]
                    if cand.empty:
                        skipped.append((d[t], tg, "no expiry")); break
                    e1 = cand.exp.min(); cand = cand[cand.exp == e1]; row = cand.iloc[(cand.K - K).abs().argsort()[:1]]
                    b, a = float(row.bid_px_00.iloc[0]), float(row.ask_px_00.iloc[0]); mid = (a + b) / 2
                    if not (b > 0 and a > 0) or (a - b) > 0.10 * mid:
                        skipped.append((d[t], tg, f"spread {a - b:.2f} on mid {mid:.2f}")); break
                    p0 = mid if mode == "mid" else a; stake = acct * R["frac"]; n = stake / (p0 * 100)
                    if whole:
                        n = float(int(n))
                        if n < 1:
                            skipped.append((d[t], tg, f"stake ${stake:.0f} < 1 contract ${p0 * 100:.0f}")); break
                    pos = dict(i=t, tg=tg, sym=row.symbol.iloc[0], exp=e1, p0=p0, n=n); break
        T = pd.DataFrame(tr); key = f"{mode}{'_whole' if whole else '_fractional'}"
        res[key] = dict(end=round(acct, 2), ret_pct=round((acct / 5000 - 1) * 100, 2), trades=len(T), wins=int((T.pnl > 0).sum()) if len(T) else 0,
                        by_trigger=T.groupby("trigger").agg(n=("pnl", "size"), mean_ret=("ret_pct", "mean"), usd=("pnl", "sum")).round(1).to_dict("index") if len(T) else {},
                        skipped=skipped)
        T.to_csv(os.path.join(OUT, f"dipcalls_{key}.csv"), index=False)
        print(key, {k: v for k, v in res[key].items() if k != "skipped"}, "| skipped", len(skipped))
json.dump(res, open(os.path.join(OUT, "dipcalls_oos_v1.json"), "w"), indent=1, default=str)
print(pd.read_csv(os.path.join(OUT, "dipcalls_mid_fractional.csv")).to_string(index=False))
