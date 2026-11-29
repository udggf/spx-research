"""Export market candles only (no owner data) for the A100 chart reader CR1: unified clean SPY 1m (hf before 2018-11-20, moomoo after,
spy_clean_wicks_v1.clean), regular hours, full days. Output cr1_spy_bars.npz: days (YYYY-MM-DD) and bars (n_days, 390, 5) = o h l c v,
minute 570..959 (bar start). A missing minute is filled with the previous close and volume 0.
py -3.14 -X utf8 export_cr1_bars.py"""
import os, sys
import numpy as np
AN = r"D:\0dte\ibkr_analysis\anatomy"; sys.path.insert(0, AN)
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
top = src.split("# ---- examples")[0].replace("AN = os.path.dirname(os.path.abspath(__file__))", "AN = r'" + AN + "'")
for a, b in (("c=h.close.values))", "c=h.close.values, v=h.volume.values))"), ("c=MM.close.values))", "c=MM.close.values, v=MM.volume.values))"),
             ('[["m", "o", "h", "l", "c"]]', '[["m", "o", "h", "l", "c", "v"]]')):
    assert top.count(a) == 1, a; top = top.replace(a, b)
G = {"__name__": "x"}; exec(top, G)
days, BY = G["days"], G["BY"]
out = np.zeros((len(days), 390, 5), np.float32)
for k, d in enumerate(days):
    g = BY[d]; m = g.m.values - 570; a = np.full((390, 5), np.nan, np.float32); a[m] = g[["o", "h", "l", "c", "v"]].values
    for j in range(390):
        if np.isnan(a[j, 3]):
            pc = a[j - 1, 3] if j else a[~np.isnan(a[:, 3])][0, 0]; a[j] = [pc, pc, pc, pc, 0]
    out[k] = a
here = os.path.dirname(os.path.abspath(__file__))
np.savez_compressed(os.path.join(here, "cr1_spy_bars.npz"), days=np.array(days), bars=out)
print(len(days), days[0], days[-1], "->", os.path.getsize(os.path.join(here, "cr1_spy_bars.npz")) // 1e6, "MB")
