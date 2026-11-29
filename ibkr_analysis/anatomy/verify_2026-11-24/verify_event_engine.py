"""Section H: 'event engine' account paths for BOOK, V1, V2, V3 (independent re-computation).
Run: py -3.14 -I verify_event_engine.py  ->  verify_event_engine.json, trades_H_*.csv"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import verify_core as v  # noqa: E402

BASE = Path(__file__).parent
VIX_FILE = Path(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv")
STOP_COST = 0.01

y, x, df, divs, att = v.load_data()
ctx = v.Ctx(df)
ind = v.Ind(ctx.P)
P, close = ctx.P, ctx.close
fac = P / close
adjO = df["open"].values * fac
adjH = df["high"].values * fac
adjL = df["low"].values * fac
prevC = np.r_[np.nan, P[:-1]]
TR = np.nanmax(np.vstack([adjH - adjL, np.abs(adjH - prevC), np.abs(adjL - prevC)]), axis=0)
TR[0] = np.nan  # no previous close on the first row
ATR14 = pd.Series(TR).rolling(14).mean().values
r = ctx.r
VOL = {dd: pd.Series(r).rolling(20).std(ddof=dd).values * math.sqrt(252) for dd in (0, 1)}
sig_book = v.signals(ind, "book")
exit_sma = v.exit_spec(ind, "book")[1]

# VIX: value known on each SPY date = last VIX close on or before that date
vix = pd.read_csv(VIX_FILE)
vix["date"] = pd.to_datetime(vix["DATE"], format="%m/%d/%Y")
vix = vix.sort_values("date")
spy_dates = pd.DataFrame({"date": ctx.dates})
m = pd.merge_asof(spy_dates, vix[["date", "CLOSE"]].rename(columns={"date": "vdate"}),
                  left_on="date", right_on="vdate", direction="backward")
VIXC = m["CLOSE"].values
vix_info = {
    "file_first": str(vix["date"].min().date()), "file_last": str(vix["date"].max().date()),
    "rows": len(vix), "duplicate_dates": int(vix["date"].duplicated().sum()),
    "nan_close": int(vix["CLOSE"].isna().sum()),
    "spy_days_without_same_day_vix_1994_2026_07_09": [str(d.date()) for d, vd in zip(m["date"], m["vdate"])
                                                     if d >= pd.Timestamp("1993-12-30") and vd != d],
    "vix_days_not_spy_days_1994_2026_07_09": [str(d.date()) for d in vix["date"]
                                              if pd.Timestamp("1994-01-01") <= d <= v.END and d not in set(ctx.dates)],
}


def size_fn(kind, ddof=1):
    if kind == "one":
        return lambda t: 1.0
    if kind == "vol":
        return lambda t: min(1.0, 0.20 / VOL[ddof][t])
    if kind == "vix":
        return lambda t: 1.0 if VIXC[t - 1] < 25 else 0.5
    raise ValueError(kind)


LINES = {
    "BOOK": dict(stop=False, size="one", skip=None),
    "V1": dict(stop=True, size="vol", skip=-0.04),
    "V2": dict(stop=True, size="vix", skip=-0.04),
    "V3": dict(stop=True, size="vol", skip=-0.02),
}
RUNS = {**v.PERIODS, "2016-2026": v.CONT}


ATR_PREV = np.r_[np.nan, ATR14[:-1]]


def simulate_line(i0, i1, cfg, ddof=1, atr=None):
    atr = ATR14 if atr is None else atr
    sz = size_fn(cfg["size"], ddof)
    trades = []
    in_pos = False
    skipped = 0
    for i in range(i0, i1 + 1):
        if in_pos:
            ret = None
            if cfg["stop"] and adjL[i] <= stop:
                fill_adj = min(adjO[i], stop)
                fill = fill_adj / fac[i]
                ret = (fill + ctx.divsum(e + 1, i) - close[e] - 0.009 - STOP_COST) / close[e]
                how = "stop_open" if adjO[i] <= stop else "stop_level"
            elif exit_sma[i]:
                fill = close[i]
                ret = (close[i] + ctx.divsum(e + 1, i) - close[e] - 0.009) / close[e]
                how = "sma5"
            if ret is not None:
                trades.append({"entry_idx": e, "exit_idx": i, "entry_date": str(ctx.dates[e].date()),
                               "exit_date": str(ctx.dates[i].date()), "w": w, "stop_adj": stop if cfg["stop"] else np.nan,
                               "entry_close": close[e], "fill": fill, "ret": ret, "w_ret": w * ret, "exit": how,
                               "exit_open_eq_prev_close": bool(df["open"].values[i] == close[i - 1])})
                in_pos = False
            continue  # no new buy on an exit day; signals while holding ignored
        if sig_book[i]:
            if cfg["skip"] is not None and P[i] / P[i - 1] - 1 <= cfg["skip"]:
                skipped += 1
                continue
            e = i
            w = sz(i)
            stop = adjL[i] - atr[i] if cfg["stop"] else np.nan
            in_pos = True
    open_entry = str(ctx.dates[e].date()) if in_pos else None
    return trades, skipped, open_entry


def account(i0, i1, trades, exit_close_mark=False):
    vals = [1.0]
    base = 1.0
    for t in trades:
        e, xx, w = t["entry_idx"], t["exit_idx"], t["w"]
        for d in range(e + 1, xx):
            vals.append(base * (1 + w * (P[d] / P[e] - 1)))
        if exit_close_mark and t["exit"] == "sma5":
            vals.append(base * (1 + w * (P[xx] / P[e] - 1)))
        base = base * (1 + w * t["ret"])
        vals.append(base)
    a = np.array(vals)
    dd = float(np.max(1 - a / np.maximum.accumulate(a)))
    years = (ctx.dates[i1] - ctx.dates[i0]).days / 365.25
    final = float(a[-1])
    cagr = final ** (1 / years) - 1
    return {"final": final, "years": years, "cagr_pct": 100 * cagr, "max_drop_pct": 100 * dd,
            "cagr_over_drop": (100 * cagr) / (100 * dd) if dd > 0 else np.nan}


def run_all(ddof=1, exit_close_mark=False, lines=LINES, save=False, atr=None):
    res = {}
    for ln, cfg in lines.items():
        res[ln] = {}
        for rk, (a, b) in RUNS.items():
            i0, i1 = ctx.idx_range(a, b)
            tr, skipped, open_entry = simulate_line(i0, i1, cfg, ddof, atr)
            acc = account(i0, i1, tr, exit_close_mark)
            wr = np.array([t["w_ret"] for t in tr])
            j = int(np.argmin(wr))
            res[ln][rk] = {
                "trades": len(tr), **acc,
                "stop_exits": sum(t["exit"].startswith("stop") for t in tr),
                "stop_exits_at_open_gap": sum(t["exit"] == "stop_open" for t in tr),
                "stop_exits_on_stale_open_rows": sum(t["exit"].startswith("stop") and t["exit_open_eq_prev_close"] for t in tr),
                "worst_w_ret_pct": 100 * wr[j], "worst_w": tr[j]["w"], "worst_ret_pct": 100 * tr[j]["ret"],
                "worst_entry": tr[j]["entry_date"], "worst_exit": tr[j]["exit_date"], "worst_exit_type": tr[j]["exit"],
                "mean_w": float(np.mean([t["w"] for t in tr])), "min_w": float(np.min([t["w"] for t in tr])),
                "skipped_signals": skipped, "open_at_end_dropped": open_entry,
            }
            if save:
                pd.DataFrame(tr).to_csv(BASE / f"trades_H_{ln}_{rk}.csv", index=False)
    return res


out = {"main": run_all(save=True)}
out["sens_ddof0"] = run_all(ddof=0, lines={k: LINES[k] for k in ("V1", "V3")})
out["sens_exit_close_mark"] = run_all(exit_close_mark=True)
out["sens_atr_ends_day_before_signal"] = run_all(atr=ATR_PREV, lines={k: LINES[k] for k in ("V1", "V2", "V3")})
out["vix"] = vix_info
out["atr_check"] = {"ATR14_first_valid": str(ctx.dates[int(np.where(~np.isnan(ATR14))[0][0])].date()),
                    "VOL20_first_valid": str(ctx.dates[int(np.where(~np.isnan(VOL[1]))[0][0])].date())}
# V2 entries by VIX bucket
out["v2_w_counts"] = {}
for rk in RUNS:
    i0, i1 = ctx.idx_range(*RUNS[rk])
    tr, _, _ = simulate_line(i0, i1, LINES["V2"])
    out["v2_w_counts"][rk] = {"w=1": sum(t["w"] == 1.0 for t in tr), "w=0.5": sum(t["w"] == 0.5 for t in tr)}


def conv(o):
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    raise TypeError(type(o))


(BASE / "verify_event_engine.json").write_text(json.dumps(out, indent=1, default=conv))
for ln in LINES:
    for rk in RUNS:
        s = out["main"][ln][rk]
        print(ln, rk, s["trades"], round(s["cagr_pct"], 4), round(s["max_drop_pct"], 4), round(s["cagr_over_drop"], 4),
              "stops", s["stop_exits"], "(open", s["stop_exits_at_open_gap"], "stale", s["stop_exits_on_stale_open_rows"], ")",
              "worst", round(s["worst_w_ret_pct"], 4), s["worst_entry"], s["worst_exit"], s["worst_exit_type"],
              "w", round(s["worst_w"], 4), "skip", s["skipped_signals"], "open", s["open_at_end_dropped"],
              "meanw", round(s["mean_w"], 4))
print(json.dumps(out["vix"], indent=0)[:1500])
print(out["atr_check"], out["v2_w_counts"])
