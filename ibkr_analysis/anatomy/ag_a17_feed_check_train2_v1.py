#!/usr/bin/env python3
"""Cycle A17 one-off feed check (`ag_a17_feed_check_train2_v1.py`): Yahoo against moomoo on the days both have.
Writes the volume factor (`yahoo_vol_scale.json`) and prints the price differences, the bar-time alignment and whether
the moomoo history is dividend-adjusted (checked on an old date, 18 Jun 2025, far from the sealed months)."""
import json, os, urllib.request
import numpy as np
import pandas as pd

MM = os.path.expanduser("~/mm"); FWD = os.path.join(MM, "ag_work", "a17_fwd")
y = pd.read_parquet(os.path.join(FWD, "yahoo_raw_first_fetch.parquet"))
m = pd.read_parquet(os.path.join(MM, "in", "moomoo", "1m", "SPY", "2026-11.parquet"), columns=["time_key", "open", "high", "low", "close", "volume"])
m["time_key"] = m["time_key"].astype(str)
for shift in (0, 1, -1):
    yy = y.copy()
    yy["time_key"] = (pd.to_datetime(yy["time_key"]) + pd.Timedelta(minutes=shift)).dt.strftime("%Y-%m-%d %H:%M:%S")
    j = yy.merge(m, on="time_key", suffixes=("_y", "_m"))
    print("shift %+d min: common bars %d, mean |close diff| %.2f cents" % (shift, len(j), float((j["close_y"] - j["close_m"]).abs().mean()) * 100), flush=True)
j = y.merge(m, on="time_key", suffixes=("_y", "_m"))
for d, g in j.groupby("date"):
    ok = g["volume_y"] > 0
    r = g.loc[ok, "volume_m"] / g.loc[ok, "volume_y"]
    print("%s: bars %d | close: mean |diff| %.2fc, largest %.1fc | high %.2fc, low %.2fc | volume moomoo/Yahoo: median %.5f, quartiles %.5f .. %.5f" % (
        d, len(g), float((g["close_y"] - g["close_m"]).abs().mean()) * 100, float((g["close_y"] - g["close_m"]).abs().max()) * 100,
        float((g["high_y"] - g["high_m"]).abs().mean()) * 100, float((g["low_y"] - g["low_m"]).abs().mean()) * 100,
        float(r.median()), float(r.quantile(0.25)), float(r.quantile(0.75))), flush=True)
ok = j["volume_y"] > 0
ratio = j.loc[ok, "volume_m"] / j.loc[ok, "volume_y"]
scale = float(ratio.median())
day_tot = j.groupby("date")[["volume_m", "volume_y"]].sum()
print("day totals moomoo/Yahoo:", (day_tot["volume_m"] / day_tot["volume_y"]).round(5).to_dict())
print("correlation of log volume per bar:", round(float(np.corrcoef(np.log(j.loc[ok, "volume_m"].clip(lower=1e-9)), np.log(j.loc[ok, "volume_y"]))[0, 1]), 4))
op = j[j["m"] == 571]; open_factor = float((op["volume_m"] / op["volume_y"]).median())
# block prints: Yahoo bars far above their own trailing median where moomoo shows a normal bar (moomoo 2024-Apr 2026: 99.9% of bars are under 20.3x)
BLOCK_MULT = 40.0
json.dump({"vol_scale": scale, "open_factor": open_factor, "block_mult": BLOCK_MULT, "common_bars": int(ok.sum()), "days": sorted(j["date"].unique().tolist()),
           "open_bar_ratios": (op["volume_m"] / op["volume_y"]).round(3).tolist()}, open(os.path.join(FWD, "yahoo_vol_scale.json"), "w"))
print("volume factors written: scale %.5f, 09:31 bar factor %.3f (days: %s), block-print rule above %.0fx the trailing median" % (scale, open_factor, (op["volume_m"] / op["volume_y"]).round(3).tolist(), BLOCK_MULT), flush=True)
# dividend adjustment of the moomoo history: raw daily close from Yahoo on 17-18 Jun 2025 against the moomoo 16:00 bar
u = "https://query1.finance.yahoo.com/v8/finance/chart/SPY?interval=1d&period1=1750118400&period2=1750377600"
r = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())["chart"]["result"][0]
raw_close = [round(float(c), 2) for c in r["indicators"]["quote"][0]["close"]]
days = [str(pd.to_datetime(t, unit="s", utc=True).tz_convert("America/New_York").date()) for t in r["timestamp"]]
mm = pd.read_parquet(os.path.join(MM, "in", "moomoo", "1m", "SPY", "2025-06.parquet"), columns=["time_key", "close"])
mm["time_key"] = mm["time_key"].astype(str)
for d, c in zip(days, raw_close):
    x = mm.loc[mm["time_key"] == d + " 16:00:00", "close"]
    print("dividend check %s: Yahoo raw daily close %s, moomoo 16:00 close %s" % (d, c, float(x.iloc[0]) if len(x) else None), flush=True)
