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
# NYSE 13:00 closes (from the exchange calendar; extend each year). Only on these days may a short day be stored.
EARLY_CLOSE = {"2026-11-27", "2026-12-24", "2027-11-26"}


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


def clean_volume(df, k):
    """Bring Yahoo volume to what moomoo reports (measured on the days both have, `ag_a17_feed_check_train2_v1.py`):
    Yahoo counts the opening auction in the 09:31 bar and large block prints inside the day; moomoo does not.
      - every bar x vol_scale; the 09:31 bar x open_factor;
      - any other bar (not 16:00) above block_mult x the median of the previous 20 cleaned bars is a block print: set to that median.
    The raw value is kept in `volume_raw`."""
    df = df.sort_values("time_key").reset_index(drop=True)
    df["volume_raw"] = df["volume"]
    v = df["volume"].to_numpy(float) * float(k["vol_scale"]); m = df["m"].to_numpy()
    for i in range(len(v)):
        if m[i] == 571:
            v[i] *= float(k["open_factor"])
        elif m[i] != 960 and i >= 5:
            med = float(pd.Series(v[max(0, i - 20):i]).median())
            if v[i] > float(k["block_mult"]) * max(med, 1.0):
                v[i] = med
    df["volume"] = v
    return df


def vix():
    cb = pd.read_csv(io.BytesIO(get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv")))
    old = pd.read_csv(VIX_OLD)
    old["k"] = pd.to_datetime(old["DATE"], format="%m/%d/%Y"); cb["k"] = pd.to_datetime(cb["DATE"], format="%m/%d/%Y")
    both = old.merge(cb, on="k", suffixes=("_o", "_c")).tail(250)
    add = cb[cb["k"] > old["k"].max()]
    pd.concat([old[["DATE", "CLOSE"]], add[["DATE", "CLOSE"]]], ignore_index=True).to_csv(VIX_OUT, index=False)
    vix_last = max(old["k"].max(), cb["k"].max()).strftime("%Y-%m-%d")
    print("[A17 fetch] VIX: training file to %s, +%d CBOE days to %s; largest close difference on the last 250 common days %.3f" % (
        old["k"].max().strftime("%Y-%m-%d"), len(add), cb["k"].max().strftime("%Y-%m-%d"), float((both["CLOSE_o"] - both["CLOSE_c"]).abs().max())), flush=True)
    return vix_last


def main():
    os.makedirs(FWD, exist_ok=True)
    new = yahoo_1m()
    if "--raw" in sys.argv:
        new.to_parquet(os.path.join(FWD, "yahoo_raw_first_fetch.parquet"), index=False)
        print("[A17 fetch] raw fetch written:", new.groupby("date").size().to_dict(), flush=True)
        return 0
    if "--clean-first-fetch" in sys.argv:  # the same first fetch, cleaned, for the feed parity test (no new download)
        clean_volume(pd.read_parquet(os.path.join(FWD, "yahoo_raw_first_fetch.parquet")), json.load(open(SCALE_JSON))).to_parquet(os.path.join(FWD, "yahoo_clean_first_fetch.parquet"), index=False)
        return 0
    new = clean_volume(new, json.load(open(SCALE_JSON)))
    old = pd.read_parquet(STORE) if os.path.exists(STORE) else new.iloc[:0]
    n = new.groupby("date").size(); have = set(old["date"])
    # A day is stored only when it is complete (audit of 2 Dec 2026): 380+ bars and a last bar at 15:58 or later;
    # 180+ bars only on a listed early close. A short delivery is never stored: it is retried while Yahoo still serves the day.
    last_m = new.groupby("date")["m"].max()
    full = lambda d: (n[d] >= 180) if d in EARLY_CLOSE else (n[d] >= 380 and last_m[d] >= 958)
    ok_days = [d for d in n.index if full(d) and d not in have]
    short = {d: (int(n[d]), int(last_m[d])) for d in n.index if not full(d) and d not in have}
    if short: print("[A17 fetch] NOT stored (incomplete day: bars, last minute; will retry):", short, flush=True)
    vix_last = vix()
    # the day before each new day must be in the VIX file, or the build would use a two-day-old VIX
    sessions = sorted(have | set(n.index)); late = []
    for d in list(ok_days):
        prev = [x for x in sessions if x < d]
        if prev and vix_last < prev[-1]:
            ok_days.remove(d); late.append(d)
    if late: print("[A17 fetch] NOT stored (the VIX file ends %s, before the prior session; will retry):" % vix_last, late, flush=True)
    if not ok_days:
        print("[A17 fetch] nothing new; last stored day", old["date"].max() if len(old) else None, flush=True)
        return 3
    out = pd.concat([old, new[new["date"].isin(ok_days)]], ignore_index=True).sort_values("time_key").reset_index(drop=True)
    out.to_parquet(STORE + ".tmp", index=False); os.replace(STORE + ".tmp", STORE)
    print("[A17 fetch] stored", {d: int(n[d]) for d in ok_days}, "| days in store", out["date"].nunique(), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
