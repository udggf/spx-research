"""Cycle 43, stage 1 (design: CYCLE_LOG_0dte_v1.md, "Cycle 43 design"; committed to git BEFORE the first run). Pure market data, train2, free.
The eve of earnings for the seven largest stocks (AAPL AMZN GOOGL META MSFT NVDA TSLA): about 28 events a year, each on its own day.
Earnings dates: the company's own 8-K filing with item 2.02 (results of operations) at the SEC, with its acceptance time (free public feed
data.sec.gov/submissions; a generic client name is sent, no personal details). E = the last session whose close comes BEFORE the release
(accepted at or after 16:00 New York on a session -> that session; accepted before 09:30 -> the session before; accepted during a session -> dropped).
Windows on the stock's own dividend-adjusted closes (Yahoo daily files of cycle 34):
  RUNUP    close of E-1 -> close of E      the day into the release, sold before it (no announcement risk)                PRIMARY
  THROUGH  close of E   -> close of E+1    held through the announcement (information)
  RUNUP5   close of E-5 -> close of E      the week into the release (information)
Each move is measured two ways: minus the stock's own average daily move, and minus its beta x SPY's move over the same window (beta from the
prior 120 days). Control: every other day of the same stock. t statistics are clustered by day.
Steps (train2, ~/mm/conf_v1/c43):  fetch (SEC feed -> dates/)   run"""
import json, os, sys, time, urllib.request
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(H, "mm", "conf_v1", "c34", "data"); ED = os.path.join(HERE, "dates"); sys.path.insert(0, f"{H}/fwdV")
CIK = dict(AAPL=320193, AMZN=1018724, GOOGL=1652044, META=1326801, MSFT=789019, NVDA=1045810, TSLA=1318605); START, END = "2015-10-01", "2026-11-20"
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-script/1.0 (generic automated client)", "Accept-Encoding": "identity"}), timeout=60) as r: return r.read()


def fetch():
    os.makedirs(ED, exist_ok=True)
    for t, cik in CIK.items():
        j = json.loads(get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")); parts = [j["filings"]["recent"]]
        for f in j["filings"].get("files", []):
            if f["filingTo"] >= START: time.sleep(0.3); parts.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
        rows = [(a, d) for p in parts for fm, it, d, a in zip(p["form"], p["items"], p["filingDate"], p["acceptanceDateTime"]) if fm == "8-K" and "2.02" in str(it)]
        x = pd.DataFrame(rows, columns=["accepted_utc", "filing_date"]).drop_duplicates().sort_values("accepted_utc"); x = x[x.filing_date >= START]; x.to_csv(os.path.join(ED, f"{t}.csv"), index=False)
        print(t, len(x), x.filing_date.iloc[0], x.filing_date.iloc[-1], "a year:", x.filing_date.str[:4].value_counts().sort_index().to_dict(), flush=True); time.sleep(0.5)


def ct(v, days):
    """mean and day-clustered t"""
    g = pd.DataFrame(dict(v=v, d=days)).dropna().groupby("d").v.agg(["sum", "size"]); n = g["size"].sum()
    if n < 3: return [int(n), None, None]
    m = g["sum"].sum() / n; return [int(n), round(float(m), 3), round(float(g["sum"].sum() / np.sqrt(max(((g["sum"] - m * g["size"]) ** 2).sum(), 1e-12))), 2)]


def run():
    import fwd_v20_tracker_v1 as trk
    vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vmap = dict(zip(vx.date.astype(str).str[:10], vx.close))

    def series(t):
        px = pd.read_csv(os.path.join(DD, f"{t}_daily.csv")); px["date"] = px.date.astype(str).str[:10]; px = px[px.date <= END].reset_index(drop=True)
        dv = pd.read_csv(os.path.join(DD, f"{t}_div.csv")); G = trk.signals(px, dv, np.array([vmap.get(x, np.nan) for x in px.date.values], float)); return px.date.to_numpy(), G["ac"]
    sd, sa = series("SPY"); spy = S(sa, index=sd); rows = []; info = {}
    for t in CIK:
        d, ac = series(t); a = S(ac, index=d); m = spy.reindex(d).to_numpy(); r1 = (ac / sh(ac, 1) - 1) * 100; m1 = (m / sh(m, 1) - 1) * 100
        beta = (S(r1).rolling(120, min_periods=80).cov(S(m1)) / S(m1).rolling(120, min_periods=80).var()).shift(1).to_numpy()            # prior days only
        r5 = (ac / sh(ac, 5) - 1) * 100; m5 = (m / sh(m, 5) - 1) * 100
        T = pd.DataFrame(dict(date=d, tick=t, RUNUP=r1, THROUGH=sh(r1, -1), RUNUP5=r5, mRUNUP=r1 - beta * m1, mTHROUGH=sh(r1 - beta * m1, -1), mRUNUP5=r5 - beta * m5)); T = T[(T.date >= START)].reset_index(drop=True)
        ev = pd.read_csv(os.path.join(ED, f"{t}.csv")); ts = pd.to_datetime(ev.accepted_utc, utc=True).dt.tz_convert("America/New_York"); E = set(); dropped = 0; dates = list(T.date)
        for x in ts:
            day = x.strftime("%Y-%m-%d"); hm = x.hour * 60 + x.minute; prev = [q for q in dates if q < day]; same = day in dates
            if same and hm >= 960: E.add(day)
            elif hm < 570 or not same:
                if prev: E.add(prev[-1])
            else: dropped += 1
        T["ev"] = T.date.isin(E); info[t] = dict(filings=int(len(ev)), events=int(T.ev.sum()), released_during_a_session_dropped=dropped, first=min(E), last=max(E)); rows.append(T)
    A = pd.concat(rows, ignore_index=True)
    for w in ("RUNUP", "THROUGH", "RUNUP5"): A["x" + w] = A[w] - A.groupby("tick")[w].transform("mean")                                 # minus the stock's own average
    res = dict(events_per_name=info); X = A[A.ev]; C = A[~A.ev]
    for w in ("RUNUP", "THROUGH", "RUNUP5"):
        r = dict(raw_mean_pct=round(float(X[w].mean()), 3), above_own_average=ct(X["x" + w], X.date), against_spy=ct(X["m" + w], X.date), control_against_spy_mean_pct=round(float(C["m" + w].mean()), 3),
                 win_pct=round(float((X[w] > 0).mean() * 100), 0), sd_pct=round(float(X[w].std()), 2))
        v = (X["m" + w] - C["m" + w].mean()); g = pd.DataFrame(dict(v=v, d=X.date)).dropna().groupby("d").v.sum(); r["against_spy_minus_control_without_2_best_days_pct"] = round(float(g.sort_values().iloc[:-2].sum() / (len(v.dropna()) - 2)), 3)
        r["by_period_against_spy"] = {lab: ct(X[(X.date.str[:4] >= lo) & (X.date.str[:4] <= hi)]["m" + w], X[(X.date.str[:4] >= lo) & (X.date.str[:4] <= hi)].date) for lab, lo, hi in (("2015-2018", "2015", "2018"), ("2019-2021", "2019", "2021"), ("2022-2026", "2022", "2026"))}
        r["by_name_against_spy"] = {t: [int(q.notna().sum()), round(float(q.mean()), 3)] for t, q in X.groupby("tick")["m" + w]}
        res[w] = r; print("\n== " + w, flush=True); [print("  ", k_, v_, flush=True) for k_, v_ in r.items()]
    p = res["RUNUP"]; a = p["against_spy"]; rec = p["by_period_against_spy"]["2022-2026"]; ex = a[1] - p["control_against_spy_mean_pct"] if a[1] is not None else -1
    res["verdict"] = "LEAD" if ex > 0 and a[2] is not None and a[2] >= 2.5 and rec[1] is not None and rec[1] > 0 else "NO LEAD"
    print("verdict (RUNUP, against SPY, day-clustered t >= 2.5 and above 0 in 2022-2026):", res["verdict"]); json.dump(res, open(os.path.join(HERE, "cycle43_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "run": run}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
