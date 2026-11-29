"""ML data set from Hugging Face SPY bars. TRAIN + VALIDATION years only (2022, 2023); 2024 is LOCKED and refused here.
Decision time T (minute of day) = bar END; bars are labelled by START, so the bar ending at T is labelled T-1.
Fills: trade close +1 cent in, -1 cent out, $0.65 each way (calibrated on real quotes, hf_calibrate.log)."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
YEARS = [int(a) for a in sys.argv[1:]] or [2018, 2019, 2020, 2021, 2022, 2023]
assert all(2018 <= y <= 2023 for y in YEARS), "2024 is locked: it is built only by the owner-approved final run"
FEE = 0.65

s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2017-11-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
stock = {d: g.set_index("m")[["open", "high", "low", "close", "volume"]] for d, g in s.groupby("d")}
all_days = sorted(stock)
rows = []; absmove = []; volhist = []; optvolhist = []
for y in YEARS:
    z = pd.read_parquet(HERE.parent / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "volume"])
    assert z.d.max() <= "2023-12-31"
    z["m"] = z.hm.str[:2].astype(int) * 60 + z.hm.str[3:].astype(int)
    for d, g in z.groupby("d"):
        b = stock.get(d)
        if b is None or len(b) < 380:
            continue
        px = dict(zip(zip(g.m, g.strike, g.right), g.close)); vol = dict(zip(zip(g.m, g.strike, g.right), g.volume))
        i = all_days.index(d); prev = stock[all_days[i - 1]]; prev_close = float(prev.close.iloc[-1]); prev_open = float(prev.open.iloc[0])
        prev5 = float(stock[all_days[i - 5]].close.iloc[-1]) if i >= 5 else np.nan
        cl = b.close.to_dict(); op = float(b.open.get(570, np.nan)); sv = b.volume.to_dict()
        cum_hi = b.high.cummax().to_dict(); cum_lo = b.low.cummin().to_dict()
        today_abs = {}; today_sv = {}; today_ov = {}
        ema = None; ema_at = {}
        for m in sorted(cl):
            ema = cl[m] if ema is None else ema + (cl[m] - ema) * (2 / 21)
            ema_at[m] = ema
        dow = pd.Timestamp(d).dayofweek

        def P(T, k, rt, back=1):
            for j in range(1, back + 1):
                v = px.get((T - j, float(k), rt))
                if v is not None:
                    return v
            return None

        for T in range(600, 901, 5):                      # 10:00 .. 15:00
            if any((T - j) not in cl for j in range(1, 32)):
                continue
            sp = cl[T - 1]; K = float(round(sp))
            c0, p0 = P(T, K, "C"), P(T, K, "P")
            if (T + 44) in cl:
                today_abs[T] = abs(cl[T + 44] / sp - 1) * 100
            sv30 = sum(sv.get(T - j, 0.0) for j in range(1, 31)); today_sv[T] = sv30
            ov = {rt: sum(vol.get((T - j, K + dk, rt), 0.0) for j in range(1, 16) for dk in (-2, -1, 0, 1, 2)) for rt in ("C", "P")}
            today_ov[T] = ov["C"] + ov["P"]
            if c0 is None or p0 is None:
                continue
            lr = np.diff(np.log([cl[T - j] for j in range(31, 0, -1)])); rv30 = float(lr.std()) * math.sqrt(252 * 390)
            allc = [cl[m] for m in sorted(cl) if m < T]; rvday = float(np.diff(np.log(allc)).std()) * math.sqrt(252 * 390)
            hi, lo = cum_hi[T - 1], cum_lo[T - 1]
            strad = (c0 + p0) / sp * 100; rem = max(1.0, 960 - T) / (252 * 390)
            hist = [x[T] for x in absmove[-10:] if T in x]; em = float(np.mean(hist)) if len(hist) >= 5 else np.nan
            svh = [x[T] for x in volhist[-10:] if T in x]; ovh = [x[T] for x in optvolhist[-10:] if T in x]
            ret = lambda k: (sp / cl[T - 1 - k] - 1) * 100 if (T - 1 - k) in cl else np.nan  # noqa: E731
            c15, p15 = P(T - 15, K, "C", 3), P(T - 15, K, "P", 3)
            base = dict(night=d, T=T, spot=sp, strike=K,
                        f_T=T, f_dow=dow, f_strad_pct=strad, f_rv30=rv30, f_rvday=rvday,
                        f_strad_vs_rv=strad / (0.8 * max(0.03, rv30) * math.sqrt(rem) * 100),
                        f_strad_vs_hist=strad / em if em == em and em > 0 else np.nan, f_range_pct=(hi - lo) / sp * 100,
                        f_stockvol_rel=sv30 / np.mean(svh) if len(svh) >= 5 and np.mean(svh) > 0 else np.nan,
                        f_optvol_rel=today_ov[T] / np.mean(ovh) if len(ovh) >= 5 and np.mean(ovh) > 0 else np.nan,
                        f_strad_chg15=((c0 + p0) / (c15 + p15) - 1) * 100 if c15 and p15 else np.nan,
                        f_abs_ret_open=abs(sp / op - 1) * 100 if op == op else np.nan,
                        f_prev_range=(float(prev.high.max()) - float(prev.low.min())) / prev_close * 100)
            for rt, sg, a in (("C", 1.0, c0), ("P", -1.0, p0)):
                if a + 0.01 < 0.25:
                    continue
                r = dict(base, right=rt, c_in=a, cost=(a + 0.01) * 100 + FEE,
                         f_is_call=1.0 if rt == "C" else 0.0, f_moneyness=(sp - K) * sg / sp * 100,
                         f_ret5=ret(5) * sg, f_ret15=ret(15) * sg, f_ret30=ret(30) * sg, f_ret60=ret(60) * sg,
                         f_ret_open=(sp / op - 1) * 100 * sg if op == op else np.nan,
                         f_pos_range=(((sp - lo) / (hi - lo) - 0.5) if hi > lo else 0.0) * sg, f_ema_dist=(sp / ema_at[T - 1] - 1) * 100 * sg,
                         f_gap=(op / prev_close - 1) * 100 * sg if op == op else np.nan, f_prev_ret=(prev_close / prev_open - 1) * 100 * sg,
                         f_ret5d=(prev_close / prev5 - 1) * 100 * sg if prev5 == prev5 else np.nan,
                         f_cp_vol_imb=((ov["C"] - ov["P"]) / (ov["C"] + ov["P"]) if ov["C"] + ov["P"] > 0 else 0.0) * sg,
                         f_cp_price_skew=(c0 - p0) / (c0 + p0) * sg,
                         f_opt_chg15=(a / (c15 if rt == "C" else p15) - 1) * 100 if (c15 if rt == "C" else p15) else np.nan)
                for w in (1, 2, 3):                     # protection legs for credit spreads: w strikes further out of the money
                    kw = K + w if rt == "C" else K - w
                    r[f"in_w{w}"] = P(T, kw, rt, 3)
                    for h in (45, 60):
                        xv = P(T + h, kw, rt, 5); r[f"x{h}_w{w}"] = xv if xv is not None else np.nan
                # end-of-day prices at 15:50 (bar ending 15:50), ATM leg and protection legs; "stale" = no trade in the last 10 minutes
                stale = 0
                for nm, kk in [("xe", K)] + [(f"xe_w{w}", K + w if rt == "C" else K - w) for w in (1, 2, 3)]:
                    v = P(950, kk, rt, 10)
                    if v is None:
                        stale = 1
                        for t in range(939, T - 1, -1):
                            v = px.get((t, float(kk), rt))
                            if v is not None:
                                break
                    r[nm] = v if v is not None else np.nan
                r["stale_e"] = stale; r["spot_close"] = cl[max(cl)]
                for h in (45, 60):
                    xv = P(T + h, K, rt, 2); r[f"x{h}"] = xv if xv is not None else np.nan
                for h in (30, 45, 60):
                    x = P(T + h, K, rt, 2)
                    r[f"ror{h}"] = ((max(0, x - 0.01) * 100 - FEE) - r["cost"]) / r["cost"] * 100 if x is not None else np.nan
                    r[f"mv{h}"] = (cl[T + h - 1] / sp - 1) * 100 * sg if (T + h - 1) in cl else np.nan
                rows.append(r)
        absmove.append(today_abs); volhist.append(today_sv); optvolhist.append(today_ov)
    print(y, "rows so far", len(rows), flush=True)
df = pd.DataFrame(rows)
df.to_parquet(HERE / "ml_2018_2023.parquet", index=False)
print("rows", len(df), "days", df.night.nunique(), "features", len([c for c in df.columns if c.startswith("f_")]), "| ror45 mean", round(df.ror45.mean(), 2), "| missing ror45", int(df.ror45.isna().sum()))
