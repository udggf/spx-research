"""fwdta: Forward PAPER record for Intraday TA on SPY (PREREG_2026-11-19_forward-ta-spy.md).

Tracks two frozen intraday setups directly on SPY 1-minute bars (no options; USD 2,000 paper benchmark):
  - T5:      15m Close > EMA(50) & Slow Stoch(14,3,3) %K < 30 (Long) / Close < EMA(50) & %K > 70 (Short) -> 60m hold
  - T7_RSI6: 60m Wilder RSI(6) < 30 (Long) / > 70 (Short) -> 60m hold   [per owner: RSI period = 6]

Runs once per US trading day between 16:30 and 17:30 ET on train2 after regular hours close.
Stores daily RTH 1m bars under bars/, appends to days.csv and trades.csv. Paper only: no orders anywhere.
"""
from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parent
BARS = HOME / "bars"
BARS.mkdir(exist_ok=True)
NY = ZoneInfo("America/New_York")
UA = {"User-Agent": "Mozilla/5.0"}

SCORE_FROM = "2026-11-19"
MIN_FULL_BARS = 380
COST_SPY_BP = 0.5   # ~1c in/out ETF spread on SPY
COST_MES_BP = 2.0   # 0.25 pt/side slip + $1.24 RT at ES

DAYS_COLS = ["d", "scored", "rth_bars", "full_day", "warm_days", "t5_trades", "t7_trades", "note", "run_utc"]
TRADE_COLS = [
    "d", "scored", "rule", "side", "entry_m", "exit_m", "entry_px", "exit_px",
    "ind_val", "ref_val", "gross_bp", "net_spy_bp", "net_mes_bp", "usd_2000_spy", "mes_net_usd",
]


def log(msg: str) -> None:
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {msg}", flush=True)


def get(url: str, tries: int = 3) -> bytes:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            if k == tries - 1:
                raise
            log(f"retry {url[:80]} ({str(e)[:60]})")
            time.sleep(5 * (k + 1))
    raise RuntimeError("unreachable")


def yahoo_1m(sym: str = "SPY", days_back: int = 28) -> pd.DataFrame:
    now = int(time.time())
    parts = []
    for k in range(5):
        p2 = now - k * 6 * 86400
        p1 = p2 - 6 * 86400
        if (now - p1) > (days_back + 6) * 86400:
            break
        try:
            j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1m"))
            r = j["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            if not r.get("timestamp"):
                continue
            parts.append(
                pd.DataFrame(
                    dict(
                        ts=pd.to_datetime(r["timestamp"], unit="s", utc=True),
                        open=q["open"],
                        high=q["high"],
                        low=q["low"],
                        close=q["close"],
                        volume=q["volume"],
                    )
                )
            )
        except Exception as e:  # noqa: BLE001
            log(f"{sym} chunk {k}: {str(e)[:60]}")
    if not parts:
        return pd.DataFrame(columns=["ts", "open", "high", "low", "close", "volume"])
    x = pd.concat(parts, ignore_index=True).drop_duplicates("ts").sort_values("ts")
    x = x.dropna(subset=["open", "high", "low", "close"])
    x["volume"] = x["volume"].fillna(0.0).astype(float)
    return x.reset_index(drop=True)


def open_px_at(m_dict: dict[int, float], m: int) -> float | None:
    if m in m_dict:
        return m_dict[m]
    for off in (1, 2, -1):
        if (m + off) in m_dict:
            return m_dict[m + off]
    return None


def compute_signals_for_day(frame: pd.DataFrame, target_day: str) -> tuple[list[dict], dict[str, int]]:
    """Compute strictly causal T5 (15m EMA50+Stoch) and T7_RSI6 (60m RSI6) trades on target_day."""
    df = frame.copy()
    df["et"] = df["ts"].dt.tz_convert(NY)
    df["d"] = df["et"].dt.strftime("%Y-%m-%d")
    df["m"] = df["et"].dt.hour * 60 + df["et"].dt.minute
    df = df[(df["m"] >= 570) & (df["m"] < 960) & (df["d"] <= target_day)].sort_values(["d", "m"]).reset_index(drop=True)

    counts = df.groupby("d").size()
    full_days = sorted(counts[counts >= MIN_FULL_BARS].index)
    warm_days = sum(1 for d in full_days if d < target_day)
    n_today = int(counts.get(target_day, 0))
    info = dict(rth_bars=n_today, full_day=int(target_day in full_days), warm_days=warm_days)

    if target_day not in full_days or warm_days < 8:
        return [], info

    s = df[df["d"].isin(full_days)].copy()
    s["mfo"] = s["m"] - 570
    m_today_dict = {
        int(r.m): float(r.open)
        for r in s[s["d"] == target_day].itertuples()
    }

    trades: list[dict] = []
    # ---- T5: 15m EMA(50) + Slow Stoch(14,3,3) <30 / >70 -> fixed 60m hold ----
    s["bk15"] = s["mfo"] // 15
    b15 = s.groupby(["d", "bk15"], as_index=False).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b15["end_m"] = (b15["bk15"] + 1) * 15 + 570
    b15["ema50"] = b15["c"].ewm(span=50, adjust=False).mean()
    l14 = b15["l"].rolling(14).min()
    h14 = b15["h"].rolling(14).max()
    rk = 100.0 * (b15["c"] - l14) / (h14 - l14).replace(0, np.nan)
    b15["k"] = rk.rolling(3).mean()

    t5_day = b15[b15["d"] == target_day].sort_values("end_m")
    trades += _simulate_fixed60(t5_day, m_today_dict, target_day, "T5_EMA50_STOCH")

    # ---- T7_RSI6: 60m Wilder RSI(6) <30 / >70 -> fixed 60m hold ----
    s["bk60"] = s["mfo"] // 60
    b60 = s.groupby(["d", "bk60"], as_index=False).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"))
    b60["end_m"] = (b60["bk60"] + 1) * 60 + 570
    ch = b60["c"].diff()
    up = ch.clip(lower=0.0)
    dn = -ch.clip(upper=0.0)
    rs = up.ewm(alpha=1.0 / 6.0, adjust=False).mean() / dn.ewm(alpha=1.0 / 6.0, adjust=False).mean().replace(0, np.nan)
    b60["rsi6"] = 100.0 - 100.0 / (1.0 + rs)

    t7_day = b60[b60["d"] == target_day].sort_values("end_m")
    trades += _simulate_fixed60(t7_day, m_today_dict, target_day, "T7_60M_RSI6")

    return trades, info


def _simulate_fixed60(day_bars: pd.DataFrame, m_dict: dict[int, float], target_day: str, rule: str) -> list[dict]:
    out: list[dict] = []
    pos = 0
    entry_m = -1
    entry_px = np.nan
    ind_val = np.nan
    ref_val = np.nan

    for r in day_bars.to_dict("records"):
        end_m = int(r["end_m"])
        if pos != 0 and (end_m >= 955 or (end_m - entry_m) >= 60):
            ex_m = min(end_m, 955)
            ex_px = open_px_at(m_dict, ex_m)
            if ex_px is not None:
                out.append(_trade_row(target_day, rule, pos, entry_m, ex_m, entry_px, ex_px, ind_val, ref_val))
            pos = 0

        if end_m >= 955:
            break

        if pos == 0 and 600 <= end_m <= 900:
            sd = 0
            if rule == "T5_EMA50_STOCH":
                if np.isfinite(r["k"]) and np.isfinite(r["ema50"]):
                    if r["c"] > r["ema50"] and r["k"] < 30.0:
                        sd, ind_val, ref_val = 1, float(r["k"]), float(r["ema50"])
                    elif r["c"] < r["ema50"] and r["k"] > 70.0:
                        sd, ind_val, ref_val = -1, float(r["k"]), float(r["ema50"])
            elif rule == "T7_60M_RSI6":
                if np.isfinite(r["rsi6"]):
                    if r["rsi6"] < 30.0:
                        sd, ind_val, ref_val = 1, float(r["rsi6"]), float(r["c"])
                    elif r["rsi6"] > 70.0:
                        sd, ind_val, ref_val = -1, float(r["rsi6"]), float(r["c"])
            if sd != 0:
                ep = open_px_at(m_dict, end_m)
                if ep is not None:
                    pos = sd
                    entry_m = end_m
                    entry_px = ep

    if pos != 0:
        ex_px = open_px_at(m_dict, 955)
        if ex_px is not None:
            out.append(_trade_row(target_day, rule, pos, entry_m, 955, entry_px, ex_px, ind_val, ref_val))
    return out


def _trade_row(d: str, rule: str, side: int, entry_m: int, exit_m: int, entry_px: float, exit_px: float, ind_val: float, ref_val: float) -> dict:
    gross_bp = side * (exit_px / entry_px - 1.0) * 1e4
    net_spy_bp = gross_bp - COST_SPY_BP
    net_mes_bp = gross_bp - COST_MES_BP
    return dict(
        d=d,
        scored=d >= SCORE_FROM,
        rule=rule,
        side=side,
        entry_m=entry_m,
        exit_m=exit_m,
        entry_px=round(entry_px, 4),
        exit_px=round(exit_px, 4),
        ind_val=round(ind_val, 3),
        ref_val=round(ref_val, 4),
        gross_bp=round(gross_bp, 2),
        net_spy_bp=round(net_spy_bp, 2),
        net_mes_bp=round(net_mes_bp, 2),
        usd_2000_spy=round(2000.0 * net_spy_bp / 1e4, 2),
        mes_net_usd=round((gross_bp / 1e4 * entry_px * 10.0 * 5.0) - 3.74, 2),
    )


def append(path: Path, cols: list[str], row: dict) -> None:
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in cols})


def done_today(today: str) -> bool:
    p = HOME / "days.csv"
    return p.exists() and any(r["d"] == today for r in csv.DictReader(open(p)))


def main() -> None:
    dry = "--dry" in sys.argv
    now = dt.datetime.now(NY)
    today = now.strftime("%Y-%m-%d")
    if dry:
        today = sys.argv[sys.argv.index("--date") + 1]
    elif now.weekday() >= 5 or not (16 * 60 + 30 <= now.hour * 60 + now.minute < 17 * 60 + 30):
        return
    if not dry and done_today(today):
        return

    cur = yahoo_1m("SPY")
    cur_et = cur["ts"].dt.tz_convert(NY)
    cur = cur.assign(d=cur_et.dt.strftime("%Y-%m-%d"), m=cur_et.dt.hour * 60 + cur_et.dt.minute)
    cur = cur[(cur["m"] >= 570) & (cur["m"] < 960) & (cur["d"] <= today)].copy()

    if len(cur[cur["d"] == today]) == 0:
        log(f"{today}: no regular-hours SPY bars (holiday or feed empty)")
        if not dry:
            append(
                HOME / "days.csv",
                DAYS_COLS,
                dict(d=today, scored=today >= SCORE_FROM, rth_bars=0, full_day=0, warm_days=0, t5_trades=0, t7_trades=0, note="no session bars",
                     run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")),
            )
        return

    if not dry:
        for d_, g in cur.groupby("d"):
            g.drop(columns=["d", "m"]).to_csv(BARS / f"{d_}.csv", index=False)

    old = [pd.read_csv(p, parse_dates=["ts"]) for p in sorted(BARS.glob("*.csv")) if p.stem < cur["d"].min()]
    frame = pd.concat(old + [cur.drop(columns=["d", "m"])], ignore_index=True) if old else cur.drop(columns=["d", "m"])
    frame["ts"] = pd.to_datetime(frame["ts"], utc=True)
    frame = frame.drop_duplicates("ts").sort_values("ts").reset_index(drop=True)

    trades, info = compute_signals_for_day(frame, today)
    note = ""
    if not info["full_day"]:
        note = f"short/partial session ({info['rth_bars']} bars < {MIN_FULL_BARS})"
    elif info["warm_days"] < 8:
        note = f"warming up ({info['warm_days']} full days)"

    t5_n = sum(1 for tr in trades if tr["rule"] == "T5_EMA50_STOCH")
    t7_n = sum(1 for tr in trades if tr["rule"] == "T7_60M_RSI6")
    drow = dict(
        d=today,
        scored=today >= SCORE_FROM,
        rth_bars=info["rth_bars"],
        full_day=info["full_day"],
        warm_days=info["warm_days"],
        t5_trades=t5_n,
        t7_trades=t7_n,
        note=note,
        run_utc=dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
    )

    if dry:
        print("DRY days:", drow)
        for tr in trades:
            print("DRY trade:", tr)
        return

    append(HOME / "days.csv", DAYS_COLS, drow)
    if today >= SCORE_FROM:
        for tr in trades:
            append(HOME / "trades.csv", TRADE_COLS, tr)
    log(f"{today}: rth={info['rth_bars']} warm={info['warm_days']} T5={t5_n} T7={t7_n} {note}".strip())


if __name__ == "__main__":
    main()
