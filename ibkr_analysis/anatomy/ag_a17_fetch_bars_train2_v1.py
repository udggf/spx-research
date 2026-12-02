#!/usr/bin/env python3
"""Cycle A17 (forward recorder for the frozen tree model), step 1 (`ag_a17_fetch_bars_train2_v1.py`): the free daily inputs.
  - SPY one-minute bars from the public Yahoo chart endpoint (last 7 sessions), stored in the moomoo convention:
    `time_key` = bar END time in New York, regular session only (09:31 .. 16:00).
  - A session is stored only after it has closed and only with >= 200 bars; a stored session is never overwritten.
  - Volume is multiplied by the factor in `yahoo_vol_scale.json` (measured once on days both sources have) to match the moomoo units.
  - VIX daily closes: the training file to its last date, then the CBOE public file for later dates.
  `--raw` writes the unscaled fetch for the one-off feed comparison. Exit code 3 = nothing new stored. No keys, no paid data.
"""
import io, json, os, sys, time, urllib.request
import pandas as pd

MM = os.path.expanduser("~/mm")
FWD = os.path.join(MM, "ag_work", "a17_fwd")
STORE = os.path.join(FWD, "yahoo_SPY_1m.parquet")
SCALE_JSON = os.path.join(FWD, "yahoo_vol_scale.json")
VIX_OLD = os.path.join(MM, "oos", "VIX_History_ext.csv")
VIX_OUT = os.path.join(FWD, "VIX_History_fwd.csv")
COLS = ["time_key", "date", "m", "open", "high", "low", "close", "volume"]


def get(url):
    err = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30) as r:
                return r.read()
        except Exception as e:
            err = e; time.sleep(5)
    raise err


def yahoo_1m(sym="SPY"):
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1m&range=7d&includePrePost=false"))
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    df = pd.DataFrame({"ts": r["timestamp"], "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]})
    df = df.dropna(subset=["open", "high", "low", "close"])
    end = pd.to_datetime(df["ts"], unit="s", utc=True).dt.tz_convert("America/New_York") + pd.Timedelta(minutes=1)
    df["time_key"] = end.dt.strftime("%Y-%m-%d %H:%M:%S"); df["date"] = end.dt.strftime("%Y-%m-%d"); df["m"] = (end.dt.hour * 60 + end.dt.minute).astype(int)
    df = df[(df["m"] >= 571) & (df["m"] <= 960)].drop_duplicates("time_key")
    df["volume"] = df["volume"].fillna(0.0).astype(float)
    now = pd.Timestamp.now(tz="America/New_York")
    closed = (df["date"] < now.strftime("%Y-%m-%d")) | (now.hour * 60 + now.minute >= 970)
    return df.loc[closed, COLS].reset_index(drop=True)


def vix():
    cb = pd.read_csv(io.BytesIO(get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv")))
    old = pd.read_csv(VIX_OLD)
    old["k"] = pd.to_datetime(old["DATE"], format="%m/%d/%Y"); cb["k"] = pd.to_datetime(cb["DATE"], format="%m/%d/%Y")
    both = old.merge(cb, on="k", suffixes=("_o", "_c")).tail(250)
    add = cb[cb["k"] > old["k"].max()]
    pd.concat([old[["DATE", "CLOSE"]], add[["DATE", "CLOSE"]]], ignore_index=True).to_csv(VIX_OUT, index=False)
    print("[A17 fetch] VIX: training file to %s, +%d CBOE days to %s; largest close difference on the last 250 common days %.3f" % (
        old["k"].max().strftime("%Y-%m-%d"), len(add), cb["k"].max().strftime("%Y-%m-%d"), float((both["CLOSE_o"] - both["CLOSE_c"]).abs().max())), flush=True)


def main():
    os.makedirs(FWD, exist_ok=True)
    new = yahoo_1m()
    if "--raw" in sys.argv:
        new.to_parquet(os.path.join(FWD, "yahoo_raw_first_fetch.parquet"), index=False)
        print("[A17 fetch] raw fetch written:", new.groupby("date").size().to_dict(), flush=True)
        return 0
    new["volume"] *= float(json.load(open(SCALE_JSON))["vol_scale"])
    old = pd.read_parquet(STORE) if os.path.exists(STORE) else new.iloc[:0]
    n = new.groupby("date").size(); have = set(old["date"])
    ok_days = [d for d in n.index if n[d] >= 200 and d not in have]
    short = {d: int(n[d]) for d in n.index if n[d] < 200 and d not in have}
    if short: print("[A17 fetch] NOT stored (under 200 bars, will retry):", short, flush=True)
    vix()
    if not ok_days:
        print("[A17 fetch] nothing new; last stored day", old["date"].max() if len(old) else None, flush=True)
        return 3
    out = pd.concat([old, new[new["date"].isin(ok_days)]], ignore_index=True).sort_values("time_key").reset_index(drop=True)
    out.to_parquet(STORE + ".tmp", index=False); os.replace(STORE + ".tmp", STORE)
    print("[A17 fetch] stored", {d: int(n[d]) for d in ok_days}, "| days in store", out["date"].nunique(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
