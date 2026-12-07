#!/usr/bin/env python3
"""PREREG_2026-12-07_carbon-r2-index-change-flow_v1.md, data step: attaches a company value at the close of T-2 to every S&P 500 change in the window.
No SPY price is read here. Free Yahoo feeds (daily chart, reported share counts), cached per ticker under cid/spchg/yh/. Both feeds are on today's split
basis (checked on NVDA: the Jan 2022 count is the post-split 25.06B), so value = close x count with no split conversion.
Writes cid/spchg/events_v1.csv (one row per change) and cid/spchg/dates_v1.csv (one row per T-1 date).
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I spchg_caps_v1.py"""
import os, sys, json, time, urllib.request, urllib.error
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hss_train2_v1 as S
D = os.path.join(HERE, "cid", "spchg"); Y = os.path.join(D, "yh"); os.makedirs(Y, exist_ok=True)
LO, HI = 20160104, 20251119; P1, P2 = 1433116800, 1763596800                                         # Yahoo window: 1 Jun 2015 .. 20 Nov 2025 00:00 UTC (nothing later is fetched)
UA = {"User-Agent": "Mozilla/5.0"}


def fetch(url, path):
    """Review 1: only a real answer or an HTTP 404 (Yahoo does not carry the symbol) is cached; any other failure is returned as fetch_error and not cached."""
    if os.path.exists(path): return json.load(open(path))
    j = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40) as r: j = json.loads(r.read()); break
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf8", "replace")[:400] if e.code == 400 else ""
            if e.code == 404 or "Data doesn't exist" in body or "No data found" in body: j = dict(not_found=True); break    # Yahoo does not carry the symbol in the window
            j = None; time.sleep(2.0)
        except Exception:  # noqa: BLE001
            j = None; time.sleep(2.0)
    if j is None: return dict(fetch_error=True)
    json.dump(j, open(path, "w")); time.sleep(0.35); return j


def series(tk):
    """Daily closes (yyyymmdd -> close), reported share counts (yyyymmdd -> count), Yahoo's company name and a fetch-error mark for one ticker."""
    t = tk.replace(".", "-")
    c = fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={P1}&period2={P2}&interval=1d&events=split", os.path.join(Y, f"{t}_chart.json"))
    f = fetch(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{t}?type=annualOrdinarySharesNumber,quarterlyOrdinarySharesNumber&period1={P1}&period2={P2}",
              os.path.join(Y, f"{t}_shares.json"))
    px, sh, name = {}, {}, ""; err = bool(c.get("fetch_error") or f.get("fetch_error"))
    try:
        r = c["chart"]["result"][0]; ts = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y%m%d").astype(int)
        px = {int(a): float(b) for a, b in zip(ts, r["indicators"]["quote"][0]["close"]) if b is not None}; name = str(r["meta"].get("longName") or r["meta"].get("shortName") or "")
    except Exception:  # noqa: BLE001
        pass
    try:
        for r in f["timeseries"]["result"]:
            k = r["meta"]["type"][0]
            for x in r.get(k, []) or []:
                if x and x.get("reportedValue", {}).get("raw"): sh[int(x["asOfDate"].replace("-", ""))] = float(x["reportedValue"]["raw"])
    except Exception:  # noqa: BLE001
        pass
    return px, sh, name, err


def back(day, n):
    return int((pd.Timestamp(str(day)) - pd.Timedelta(days=n)).strftime("%Y%m%d"))


def value(tk, t2, cache={}):
    """($ billion, flag, Yahoo name) at the close of t2. Flags: ok, shares_later (no count published by t2: the earliest is used), no_price, no_shares, fetch_error."""
    if tk not in cache: cache[tk] = series(tk)
    px, sh, name, err = cache[tk]
    if err: return np.nan, "fetch_error", name
    days = [d for d in px if back(t2, 7) <= d <= t2]                                                   # review 2: the close of t2, or the last close in the 7 days before it
    if not days: return np.nan, "no_price", name
    if not sh: return np.nan, "no_shares", name
    pub = [d for d in sh if d <= back(t2, 90)]                                                         # review 3: a period-end count is public about 90 days later
    n, flag = (sh[max(pub)], "ok") if pub else (sh[min(sh)], "shares_later")
    return px[max(days)] * n / 1e9, flag, name


if __name__ == "__main__":
    c = pd.read_csv(os.path.join(D, "changes_raw.csv")); c["E"] = pd.to_datetime(c.date).dt.strftime("%Y%m%d").astype(int); ses = np.array(S.SES); rows = []
    for r in c[(c.E > LO) & (c.E <= 20251120)].itertuples():
        i = int(np.searchsorted(ses, r.E))                                                             # first session at or after the effective date
        if i < 2: continue
        t1, t2 = int(ses[i - 1]), int(ses[i - 2])
        if not (LO <= t1 <= HI): continue
        row = dict(E=r.E, T1=t1, T2=t2, add_tk=r.add_tk, rem_tk=r.rem_tk, add_name=r.add_name, rem_name=r.rem_name, reason=str(r.reason)[:90])
        for side, tk in (("add", r.add_tk), ("rem", r.rem_tk)):
            if isinstance(tk, str) and tk.strip(): row[side + "_bn"], row[side + "_flag"], row[side + "_yahoo"] = value(tk.strip(), t2)
            else: row[side + "_bn"], row[side + "_flag"], row[side + "_yahoo"] = 0.0, "none", ""        # a one-sided row adds or removes nothing on that side
        rows.append(row)
    Ev = pd.DataFrame(rows); Ev.to_csv(os.path.join(D, "events_v1.csv"), index=False)
    bad = Ev[(Ev.add_flag == "fetch_error") | (Ev.rem_flag == "fetch_error")]
    if len(bad): print("fetch errors, run again (answers so far are cached):", sorted(set(bad.add_tk[bad.add_flag == "fetch_error"]) | set(bad.rem_tk[bad.rem_flag == "fetch_error"]))); sys.exit(1)
    Ev["known"] = Ev.add_flag.isin(["ok", "shares_later", "none"]) & Ev.rem_flag.isin(["ok", "shares_later", "none"])

    def side_sum(x, s):                                                                                 # review 4: two share classes of one company (same Yahoo name) count once
        v = x[[s + "_bn", s + "_yahoo"]].dropna(subset=[s + "_bn"]); named = v[v[s + "_yahoo"] != ""].drop_duplicates(s + "_yahoo"); return float(named[s + "_bn"].sum() + v[v[s + "_yahoo"] == ""][s + "_bn"].sum())
    out = []
    for t1, x in Ev.groupby("T1"):
        out.append(dict(T1=int(t1), E=int(x.E.iloc[0]), n_rows=int(len(x)), add_bn=side_sum(x, "add"), rem_bn=side_sum(x, "rem"), complete=bool(x.known.all()),
                        adds="+".join(str(v) for v in x.add_tk if isinstance(v, str)), rems="+".join(str(v) for v in x.rem_tk if isinstance(v, str)),
                        flags="+".join(sorted(set(x.add_flag) | set(x.rem_flag)))))
    Dt = pd.DataFrame(out); Dt["gap_bn"] = Dt.add_bn - Dt.rem_bn; Dt.to_csv(os.path.join(D, "dates_v1.csv"), index=False)
    print("change rows in window", len(Ev), "| T-1 dates", len(Dt), "| complete", int(Dt.complete.sum()))
    print("flags add", Ev.add_flag.value_counts().to_dict(), "| rem", Ev.rem_flag.value_counts().to_dict())
    big = Dt[Dt.gap_bn >= 30]; print("dates with gap >= +30B:", len(big), "complete:", int(big.complete.sum())); print(big.round(1).to_string(index=False))
    print("name check, large adds:"); print(Ev[Ev.add_bn >= 30][["E", "add_tk", "add_name", "add_yahoo", "add_bn", "add_flag"]].round(1).to_string(index=False))
