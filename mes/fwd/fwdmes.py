"""fwdmes: MES NoiseArea forward PAPER record (D:\\0dte\\mes\\PREREG_2026-11-19_forward-mes.md).

Acts once per trading day between 16:30 and 17:30 ET. Reads ES 1-minute bars (Yahoo chart API, two nearest quarterly
contracts) and the CBOE VIX history, replays the day with the frozen `noise_area_mes.run_backtest` (config 1: long only,
VIX >= 14, 1 trade a day, 0.5% stop) and appends to days.csv / trades.csv. Paper only: no orders anywhere.
"""
import csv
import datetime as dt
import io
import json
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parent
sys.path.insert(0, str(HOME))
import noise_area_mes as na  # noqa: E402  (frozen copy, sha256 in the pre-registration)

NY = ZoneInfo("America/New_York")
UA = {"User-Agent": "Mozilla/5.0"}
BARS = HOME / "bars"; BARS.mkdir(exist_ok=True)
SCORE_FROM = "2026-11-20"
CFG = na.StrategyConfig(max_trades_day=1, regime="vix14")
DAYS_COLS = ["d", "scored", "contract", "vix_prev", "gate", "rth_bars", "full_day", "warm_days", "trade", "note", "run_utc"]
TRADE_COLS = ["d", "scored", "contract", "side", "entry_m", "exit_m", "entry_px", "exit_px", "exit_why", "ret_bps",
              "pnl_1t", "pnl_2t"]


def log(msg):
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {msg}", flush=True)


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            log(f"retry {url[:80]} ({str(e)[:60]})"); time.sleep(5 * (k + 1))


def third_friday(y, m):
    d = dt.date(y, m, 15)
    return d + dt.timedelta(days=(4 - d.weekday()) % 7)


def contracts(today):
    out, y, m = [], today.year, today.month
    while len(out) < 2:
        if m in (3, 6, 9, 12) and third_friday(y, m) >= today:
            out.append(f"ES{'HMUZ'[(m // 3) - 1]}{y % 100:02d}.CME")
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return out


def yahoo_1m(sym, days_back=24):
    now = int(time.time()); parts = []
    for k in range(4):
        p2 = now - k * 6 * 86400; p1 = p2 - 6 * 86400
        if (now - p1) > (days_back + 6) * 86400:
            break
        try:
            j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1m"))
            r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
            if not r.get("timestamp"):
                continue
            parts.append(pd.DataFrame(dict(ts=pd.to_datetime(r["timestamp"], unit="s", utc=True), open=q["open"],
                                           high=q["high"], low=q["low"], close=q["close"], volume=q["volume"])))
        except Exception as e:  # noqa: BLE001  (Yahoo keeps ~30 days of 1m bars; older chunks 422)
            log(f"{sym} chunk {k}: {str(e)[:60]}")
    if not parts:
        return pd.DataFrame(columns=["ts", "open", "high", "low", "close", "volume"])
    x = pd.concat(parts).drop_duplicates("ts").sort_values("ts")
    x = x.dropna(subset=["open", "high", "low", "close"])            # Yahoo placeholder rows carry no price
    x["volume"] = x.volume.fillna(0.0).astype(float)
    return x.reset_index(drop=True)


def rth(x):
    et = x.ts.dt.tz_convert(NY); hm = et.dt.hour * 60 + et.dt.minute
    y = x[(hm >= na.RTH_START_MIN) & (hm <= na.RTH_END_MIN)].copy(); y["d"] = et[y.index].dt.strftime("%Y-%m-%d")
    return y


def vix_map():
    v = pd.read_csv(io.BytesIO(get("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv")))
    v["d"] = pd.to_datetime(v["DATE"]).dt.strftime("%Y-%m-%d")
    return v.set_index("d")["CLOSE"].astype(float).to_dict()


def append(path, cols, row):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in cols})


def done_today(today):
    p = HOME / "days.csv"
    return p.exists() and any(r["d"] == today for r in csv.DictReader(open(p)))


def main():
    # --dry --date YYYY-MM-DD: replay a past day for testing; writes nothing (no ledgers, no bars)
    dry = "--dry" in sys.argv
    now = dt.datetime.now(NY); today = now.strftime("%Y-%m-%d")
    if dry:
        today = sys.argv[sys.argv.index("--date") + 1]
    elif now.weekday() >= 5 or not (16 * 60 + 30 <= now.hour * 60 + now.minute < 17 * 60 + 30):
        return
    if not dry and done_today(today):
        return
    global append
    if dry:
        append = lambda path, cols, row: print("DRY", path.name, {k: row.get(k, "") for k in cols if k not in ("entry_px", "exit_px", "ret_bps", "pnl_1t", "pnl_2t")})  # noqa: E731
    syms = contracts(dt.date.fromisoformat(today))
    data = {s: rth(yahoo_1m(s)) for s in syms}
    tb = {s: data[s][data[s].d == today] for s in syms}
    if all(len(tb[s]) == 0 for s in syms):
        log(f"{today}: no regular-hours bars (holiday or data missing)")
        append(HOME / "days.csv", DAYS_COLS, dict(d=today, scored=today >= SCORE_FROM, note="no session bars",
                                                  run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")))
        return
    # contract: larger previous-day regular-hours volume (falls back to today's volume)
    def vol_prev(s):
        g = data[s][data[s].d < today]
        return g[g.d == g.d.max()].volume.sum() if len(g) else tb[s].volume.sum()
    sym = max(syms, key=vol_prev)
    cur = data[sym]
    cur = cur[cur.d <= today]
    for d_, g in cur.groupby("d"):                                    # keep raw bars (re-read days overwritten)
        if not dry:
            g.drop(columns="d").assign(contract=sym).to_csv(BARS / f"{d_}.csv", index=False)
    # history: stored days older than what Yahoo still serves (scale-free sigma) + the chosen contract's recent days
    old = [pd.read_csv(p, parse_dates=["ts"]) for p in sorted(BARS.glob("*.csv")) if p.stem < cur.d.min()]
    frame = pd.concat(old + [cur.drop(columns="d")], ignore_index=True) if old else cur.drop(columns="d")
    frame["ts"] = pd.to_datetime(frame.ts, utc=True)
    frame = frame.drop(columns=[c for c in ["contract"] if c in frame.columns]).sort_values("ts").reset_index(drop=True)
    frame["et"] = frame.ts.dt.tz_convert(NY); frame["d"] = frame.et.dt.strftime("%Y-%m-%d")
    frame["hm"] = frame.et.dt.hour * 60 + frame.et.dt.minute
    vm = vix_map()
    trades = na.run_backtest(frame, vm, CFG)
    daily = na.build_daily_table(na.neutralize_sunday_rolls(frame), vm)
    full = [d for d in daily.index if not bool(daily.loc[d, "is_halfday"])]
    warm = sum(1 for d in full if d < today)
    row = daily.loc[today] if today in daily.index else None
    vprev = float(row["vix_prev"]) if row is not None and np.isfinite(row["vix_prev"]) else float("nan")
    t = trades[trades.d == today] if len(trades) else trades
    note = ""
    if row is None:
        note = "no daily row"
    elif bool(row["is_halfday"]):
        note = f"skipped: {int(row['n_bars'])} bars < 300 (half day or data gap)"
    elif warm <= CFG.lookback_days:
        note = f"warm-up: {warm} full days before today"
    elif not (np.isfinite(vprev) and vprev >= 14.0):
        note = "gate off (VIX prev < 14)"
    elif len(t) == 0:
        note = "no breakout"
    scored = today >= SCORE_FROM
    append(HOME / "days.csv", DAYS_COLS, dict(d=today, scored=scored, contract=sym, vix_prev=round(vprev, 2),
                                              gate=bool(np.isfinite(vprev) and vprev >= 14.0),
                                              rth_bars=int(row["n_bars"]) if row is not None else 0,
                                              full_day=bool(row is not None and not row["is_halfday"]), warm_days=warm,
                                              trade=len(t), note=note,
                                              run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")))
    for r in t.to_dict("records"):
        append(HOME / "trades.csv", TRADE_COLS, dict(r, scored=scored, contract=sym))
    log(f"{today}: {sym} bars {0 if row is None else int(row['n_bars'])} vix_prev {vprev:.2f} trades {len(t)} {note}"
        + ("" if scored else " (warm-up, not scored)"))


if __name__ == "__main__":
    main()
