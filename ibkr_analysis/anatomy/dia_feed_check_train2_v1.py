#!/usr/bin/env python3
"""Feed check for the DIA forward record: Yahoo DIA (raw first fetch) against moomoo DIA on the days both have (27 Nov - 7 Dec 2026, a moomoo pull used ONLY here).
Writes dia_fwd/yahoo_DIA_vol_scale.json once, by the SPY method (ag_a17_feed_check_train2_v1): median volume ratio, 09:31 bar factor, block rule 40x."""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = os.path.join(HERE, "dia_fwd"); OUT = os.path.join(DIR, "yahoo_DIA_vol_scale.json"); BLOCK_MULT = 40.0
if __name__ == "__main__":
    assert not os.path.exists(OUT), "factors written already"
    y = pd.read_parquet(os.path.join(DIR, "yahoo_DIA_raw_first_fetch.parquet")); mo = pd.read_parquet(os.path.join(DIR, "moomoo_DIA_overlap_20261127_20261207.parquet"), columns=["time_key", "open", "high", "low", "close", "volume"])
    mo["time_key"] = mo["time_key"].astype(str); j = y.merge(mo, on="time_key", suffixes=("_y", "_m")); ts = pd.to_datetime(j["time_key"]); j["m"] = ts.dt.hour * 60 + ts.dt.minute; j = j[(j.m >= 571) & (j.m <= 960)]
    yn = y.groupby("date").size().to_dict(); print("yahoo bars a day:", yn); print("common bars:", len(j), "days:", sorted(j["date"].unique().tolist()))
    for c in ("close", "high", "low", "open"): d = (j[c + "_y"] - j[c + "_m"]).abs() * 100; print("%s: mean |diff| %.2fc, largest %.1fc, share within 1c %.1f%%" % (c, d.mean(), d.max(), (d <= 1.0).mean() * 100))
    for sh in (-1, 1):                                                              # alignment: a one-minute shift must fit worse
        s = y.copy(); s["time_key"] = (pd.to_datetime(s["time_key"]) + pd.Timedelta(minutes=sh)).dt.strftime("%Y-%m-%d %H:%M:%S"); k = s.merge(mo, on="time_key", suffixes=("_y", "_m")); print("shift %+d min: mean |close diff| %.2fc" % (sh, ((k.close_y - k.close_m).abs() * 100).mean()))
    ok = (j.m != 571) & (j.m != 960) & (j.volume_y > 0) & (j.volume_m > 0); ratio = j.loc[ok, "volume_m"] / j.loc[ok, "volume_y"]; scale = float(ratio.median()); op = j[j.m == 571]; opr = (op.volume_m / op.volume_y)
    print("volume moomoo/Yahoo: median %.5f, quartiles %.5f .. %.5f | 09:31 ratios %s" % (scale, ratio.quantile(0.25), ratio.quantile(0.75), opr.round(3).tolist()))
    json.dump({"vol_scale": scale, "open_factor": float(opr.median()), "block_mult": BLOCK_MULT, "common_bars": int(ok.sum()), "days": sorted(j["date"].unique().tolist()), "open_bar_ratios": opr.round(3).tolist()}, open(OUT, "w")); os.chmod(OUT, 0o444); print(open(OUT).read())
