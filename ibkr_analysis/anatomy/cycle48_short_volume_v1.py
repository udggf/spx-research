"""Cycle 48 (design: CYCLE_LOG_0dte_v1.md, "Cycle 48 design"; committed to git BEFORE the first run). Free public data, train2.
An end-of-day input class not used before: off-exchange short-sale volume, from the regulator's daily files (FINRA Reg SHO: the two main reporting
facilities FNSQ + FNYX, plus the small third one FNQC where it has rows; a day counts when both main ones have the symbol). The file for day D is published on the evening of D,
after the option market has closed, so the earliest trade is on D+1.
Inputs for day D:
  SPY_SH    SPY short volume / SPY off-exchange volume
  MEGA_SH   mean of the same ratio over AAPL AMZN GOOGL META MSFT NVDA TSLA, only on days when all seven have data (so from May 2012);
            FB = META until 8 June 2022 (a different fund used the symbol META before that and is dropped); GOOG = GOOGL before April 2014
  SPY_OFF   SPY off-exchange volume / SPY total volume of the day (Yahoo daily volume)
Events (12): each input in the top / bottom fifth of its own last 60 days (today included), or its daily change beyond +/- 1.5 x the sd of
the previous 60 daily changes.
Outcomes, both tradable with SPY / SPX options, each minus its average over the span:
  O1  D+1 open to D+1 close   (a same-day option bought after the open)
  O2  D+1 close to D+2 close, dividends included   (a next-day option bought at D+1's close)
Test: the largest |t| of the 24 event x outcome means against the largest |t| of 500 runs with the outcomes shuffled within
year x VIX range (under 16, 16-22, over 22) x trend (adjusted close above / below its 200-day average). LEAD only if it is above the 95th
percentile of the shuffles, has the same sign in both halves (to June 2018, from July 2018) and is at least 0.10% in size.
Steps (train2, ~/mm/conf_v1):  fetch  (download, keeps only the 11 symbols)   run   (C48_SMOKE=<seed>: outcomes shuffled across days first)"""
import io, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(HERE, "c48"); DD = os.path.join(H, "mm", "conf_v1", "c34", "data")
START, END = "2010-01-04", "2026-11-25"; SMOKE = os.environ.get("C48_SMOKE"); FAC = ("FNSQ", "FNYX", "FNQC"); MAIN = ("FNSQ", "FNYX"); MEGA = ["AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"]
KEEP = {"SPY", "QQQ", "IWM", "FB", "GOOG", *MEGA}; URL = "https://cdn.finra.org/equity/regsho/daily/{f}shvol{d}.txt"
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731


def spy():
    P = pd.read_csv(os.path.join(DD, "SPY_daily.csv")); P["date"] = P.date.astype(str).str[:10]; return P[P.date <= END].drop_duplicates("date").reset_index(drop=True)


def get1(job):
    f, d = job; u = URL.format(f=f, d=d.replace("-", ""))
    for k in range(3):
        try:
            txt = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=40).read().decode("latin-1")
            rows = []; hdr = None
            for ln in txt.splitlines():
                p = ln.split("|")
                if len(p) < 4: continue
                if p[0] == "Date": hdr = p; continue
                if p[1] in KEEP and hdr: rows.append((d, f, p[1], float(p[hdr.index("ShortVolume")]), float(p[hdr.index("TotalVolume")])))
            return f, d, "ok" if hdr else "empty", rows
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return f, d, f"http{e.code}", []
            time.sleep(2 + 3 * k)
        except Exception:
            time.sleep(2 + 3 * k)
    return f, d, "failed", []


def fetch():
    os.makedirs(W, exist_ok=True); days = [x for x in spy().date if START <= x <= END]; st_fn = os.path.join(W, "status.json"); st = json.load(open(st_fn)) if os.path.exists(st_fn) else {}
    pq = os.path.join(W, "shvol.parquet"); have = pd.read_parquet(pq) if os.path.exists(pq) else pd.DataFrame(columns=["date", "fac", "sym", "short", "total"])
    jobs = [(f, d) for d in days for f in FAC if st.get(f"{f}{d}") not in (("ok",) if f in MAIN else ("ok", "empty", "http403", "http404"))]; print("to fetch", len(jobs), "of", len(days) * len(FAC), flush=True); new = []
    with ThreadPoolExecutor(4) as ex:
        for i, (f, d, s, rows) in enumerate(ex.map(get1, jobs)):
            st[f"{f}{d}"] = s; new.extend(rows)
            if i % 500 == 499:
                have = pd.concat([have, pd.DataFrame(new, columns=have.columns)], ignore_index=True); new = []; have.to_parquet(pq, index=False); json.dump(st, open(st_fn, "w")); print(i + 1, "done", flush=True)
    have = pd.concat([have, pd.DataFrame(new, columns=have.columns)], ignore_index=True).drop_duplicates(["date", "fac", "sym"]); have.to_parquet(pq, index=False); json.dump(st, open(st_fn, "w"))
    bad = sorted(k for k, v in st.items() if v != "ok" and k[:4] in MAIN); print("main-facility files not ok:", len(bad), bad[:40], flush=True)
    c = pd.Series(list(st.values())).value_counts().to_dict(); print("status", c, "| rows", len(have), "| SPY days with both facilities", int((have[(have.sym == "SPY") & have.fac.isin(MAIN)].groupby("date").fac.nunique() == 2).sum()), "of", len(days), flush=True)


def inputs(P):
    V = pd.read_parquet(os.path.join(W, "shvol.parquet")).drop_duplicates(["date", "fac", "sym"])
    V = V[~((V.sym == "META") & (V.date < "2022-06-09")) & ~((V.sym == "FB") & (V.date >= "2022-06-09"))].copy()      # before 9 June 2022 "META" was another fund; after it "FB" is not Facebook
    V["sym"] = V.sym.replace({"FB": "META"}); V.loc[(V.sym == "GOOG") & (V.date < "2014-04-03"), "sym"] = "GOOGL"; V = V[V.sym != "GOOG"]
    n = V[V.fac.isin(MAIN)].groupby(["date", "sym"]).fac.nunique().reindex(V.groupby(["date", "sym"]).size().index).fillna(0); T = V.groupby(["date", "sym"])[["short", "total"]].sum(); T = T[(n == 2) & (T.total > 0)]; T["ratio"] = T.short / T.total; R = T.ratio.unstack("sym"); TV = T.total.unstack("sym")
    X = pd.DataFrame(index=P.date.values); X["SPY_SH"] = R["SPY"].reindex(X.index); X["MEGA_SH"] = R.reindex(columns=MEGA).reindex(X.index).mean(axis=1, skipna=False)      # all seven or nothing
    X["SPY_OFF"] = TV["SPY"].reindex(X.index).to_numpy() / P.volume.to_numpy(float); X.loc[(X.SPY_OFF <= 0) | (X.SPY_OFF > 1.0), "SPY_OFF"] = np.nan; return X


def run():
    import fwd_v20_tracker_v1 as trk
    P = spy(); dv = pd.read_csv(os.path.join(DD, "SPY_div.csv")); vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vm = dict(zip(vx.date.astype(str).str[:10], vx.close)); vix = np.array([vm.get(x, np.nan) for x in P.date.values], float)
    ac = trk.signals(P, dv, vix)["ac"]; o, c = P.open.to_numpy(float), P.close.to_numpy(float); d = P.date.values
    O1 = sh(c / o - 1, -1) * 100; O2 = (sh(ac, -2) / sh(ac, -1) - 1) * 100; X = inputs(P); ev = {}
    for nm in X.columns:
        x = X[nm]; r = x.rolling(60, min_periods=40).rank(pct=True); ch = x - x.shift(1); sd = ch.rolling(60, min_periods=40).std().shift(1)
        ev[nm + "_high"], ev[nm + "_low"], ev[nm + "_up"], ev[nm + "_down"] = BL(r >= 0.8), BL(r <= 0.2), BL(ch >= 1.5 * sd), BL(ch <= -1.5 * sd)
    ok = (d >= START) & np.isfinite(O1) & np.isfinite(O2) & np.isfinite(vix) & X.SPY_SH.rolling(60, min_periods=40).count().shift(1).ge(40).to_numpy()
    if SMOKE:
        w = np.flatnonzero(ok); pm = np.random.default_rng(int(SMOKE)).permutation(w); O1, O2 = O1.copy(), O2.copy(); O1[w], O2[w] = O1[pm], O2[pm]
    Y = {"O1 next open to close": O1 - O1[ok].mean(), "O2 next close to the close after": O2 - O2[ok].mean()}; half = d < "2018-07-01"
    grp = np.array([int(x[:4]) for x in d]) * 10 + np.digitize(np.nan_to_num(vix, nan=0), [16, 22]) * 2 + (ac > S(ac).rolling(200).mean().to_numpy()).astype(int)

    def tstat(v):
        return float(v.mean() / (v.std(ddof=1) / np.sqrt(len(v)))) if len(v) >= 30 else 0.0
    rn = lambda v: None if not np.isfinite(v) else round(float(v), 3)            # noqa: E731
    res = dict(setup=dict(span=[str(d[ok][0]), str(d[ok][-1])], days=int(ok.sum()), smoke=SMOKE, days_dropped_for_no_vix=int(((d >= START) & np.isfinite(O1) & np.isfinite(O2) & ~np.isfinite(vix)).sum()), coverage={k_: int((X[k_].notna().to_numpy() & ok).sum()) for k_ in X.columns},
                          by_year_spy_days={str(y): int(((np.array([x[:4] for x in d]) == str(y)) & ok & X.SPY_SH.notna().to_numpy()).sum()) for y in range(2010, 2027)}), tests={})
    raw = {}
    for en, m0 in ev.items():
        m = m0 & ok
        for yn, y in Y.items():
            k_ = f"{en} | {yn}"; raw[k_] = (float(y[m].mean()) if m.sum() else 0.0, tstat(y[m]), float(y[m & half].mean()) if (m & half).sum() else np.nan, float(y[m & ~half].mean()) if (m & ~half).sum() else np.nan)
            res["tests"][k_] = dict(n=int(m.sum()), mean_pct=round(raw[k_][0], 3), t=round(raw[k_][1], 2), first_half=[int((m & half).sum()), rn(raw[k_][2])], second_half=[int((m & ~half).sum()), rn(raw[k_][3])])
    rng = np.random.default_rng(20261202); idx = np.flatnonzero(ok); mx = np.empty(500); M = [m0 & ok for m0 in ev.values()]
    for j in range(500):                                                        # both outcomes shuffled together within year x VIX range x trend
        pm = np.arange(len(d))
        for g_ in np.unique(grp[idx]):
            w = idx[grp[idx] == g_]; pm[w] = w[rng.permutation(len(w))]
        mx[j] = max(abs(tstat(y[pm][m])) for y in Y.values() for m in M)
    best = max(raw, key=lambda k_: abs(raw[k_][1])); b = raw[best]; p95 = float(np.percentile(mx, 95)); same = bool(np.isfinite(b[2]) and np.isfinite(b[3]) and np.sign(b[2]) == np.sign(b[3]) and b[2] != 0)
    res["largest"] = dict(test=best, **res["tests"][best], shuffle_largest_abs_t_95th=round(p95, 2), shuffle_median=round(float(np.median(mx)), 2), share_of_shuffles_with_a_larger_t_pct=round(float((mx >= abs(b[1])).mean() * 100), 1),
                          same_sign_in_both_halves=same, size_at_least_0_10=bool(abs(b[0]) >= 0.10))
    res["verdict"] = "LEAD" if abs(b[1]) > p95 and same and abs(b[0]) >= 0.10 else "NO LEAD"
    for k_, v in sorted(res["tests"].items(), key=lambda kv: -abs(kv[1]["t"]))[:8]: print(k_, v)
    print(res["setup"]); print(res["largest"], res["verdict"])
    if not SMOKE: json.dump(res, open(os.path.join(HERE, "cycle48_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    sys.path.insert(0, f"{H}/fwdV"); sys.path.insert(0, f"{H}/fwdD"); {"fetch": fetch, "run": run}[sys.argv[1]]()
