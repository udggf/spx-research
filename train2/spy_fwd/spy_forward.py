"""Forward (paper) test of the FROZEN SPY meta-models v1 / v2 (PREREG_2026-11-21_meta-model.md). Runs on train2, free data.

Each run processes every completed US session not yet logged (Yahoo keeps ~7 days of 1-minute bars): replays the day
through the frozen models at 10:00, 10:05, ... 15:00 New York using only bars completed by each decision minute, applies the
trading rule (95th-percentile threshold, one position at a time, max 2 a day, none after a loss) and logs every trade with
the REAL SPY move over the hold and an ESTIMATED option P&L from the lookup table built on 40,800 real bid / ask outcomes.
No orders, no broker, no money.
  python spy_forward.py run       (cron, daily after the US close)
  python spy_forward.py summary   (writes summary.txt)"""
import csv
import json
import os
import subprocess
import sys
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import xgboost as xgb

HERE = os.path.dirname(os.path.abspath(__file__))
FZ = os.path.join(HERE, "frozen")
LOG = os.path.join(HERE, "forward_trades.csv"); DONE = os.path.join(HERE, "days_done.txt")
NM = 390
NY = "America/New_York"


def fetch(url):
    out = subprocess.run(["curl", "-sL", "--max-time", "60", "-A", "research-client/1.0", url], capture_output=True, text=True).stdout
    return out


def yahoo(interval, rng):
    d = json.loads(fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?interval={interval}&range={rng}&includePrePost=false"))
    r = d["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    df = pd.DataFrame({"t": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY), "o": q["open"], "h": q["high"],
                       "l": q["low"], "c": q["close"]}).dropna()
    return df


def context():
    v = pd.read_csv(pd.io.common.StringIO(fetch("https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv")))
    v["d"] = pd.to_datetime(v.DATE).dt.strftime("%Y-%m-%d")
    x = pd.read_csv(pd.io.common.StringIO(fetch("https://squeezemetrics.com/monitor/static/DIX.csv"))).set_index("date")
    return v.set_index("d").CLOSE, x.gex / 1e9, x.dix


def minute_grid():
    """days x 390 minute OHLC: 1-minute bars where Yahoo has them (~7 days), else 5-minute bars spread over their minutes."""
    m1, m5 = yahoo("1m", "7d"), yahoo("5m", "60d")
    for df in (m1, m5):
        df["day"] = df.t.dt.strftime("%Y-%m-%d"); df["off"] = df.t.dt.hour * 60 + df.t.dt.minute - 570
    days = sorted(set(m5.day) | set(m1.day))
    G = {c: np.full((len(days), NM), np.nan) for c in "ohlc"}; idx = {d: i for i, d in enumerate(days)}
    last_off = {}
    for _, r in m5[(m5.off >= 0) & (m5.off < NM)].iterrows():
        i, a = idx[r.day], int(r.off)
        for c in "hl":
            G[c][i, a:a + 5] = r[c]
        G["o"][i, a] = r.o; G["c"][i, a + 4] = r.c
    one = set(m1.day)
    for d in one:
        G_i = idx[d]
        for c in "ohlc":
            G[c][G_i, :] = np.nan
    for _, r in m1[(m1.off >= 0) & (m1.off < NM)].iterrows():
        i, a = idx[r.day], int(r.off)
        for c in "ohlc":
            G[c][i, a] = r[c]
    for d in days:
        valid = np.where(np.isfinite(G["c"][idx[d]]))[0]
        last_off[d] = int(valid.max()) if len(valid) else -1
    for c in "ohlc":
        G[c] = pd.DataFrame(G[c].T).ffill().bfill().values.T
    G["o"] = np.where(np.isfinite(G["o"]), G["o"], G["c"])
    return np.array(days), G, last_off, one


def rsi(c, p):
    d = pd.Series(c).diff(); up = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * up / (up + dn)).values


def ind(O, H, L, C, candles):
    s = pd.Series(C); ma = s.rolling(20, min_periods=20).mean(); sd = s.rolling(20, min_periods=20).std(ddof=0)
    up, lo = ma + 2 * sd, ma - 2 * sd
    f = {"pb": ((C - lo) / (up - lo)).values, "bw": ((up - lo) / ma).values, "r6": rsi(C, 6), "r12": rsi(C, 12), "r24": rsi(C, 24), "dma": (C / ma - 1).values}

    def rsv(n):
        hh = pd.Series(H).rolling(n, min_periods=n).max().values; ll = pd.Series(L).rolling(n, min_periods=n).min().values
        rg = hh - ll; return np.where(rg > 0, (C - ll) / np.where(rg > 0, rg, 1) * 100, 50.0)
    f["n0s"] = pd.Series(pd.Series(rsv(8)).ewm(alpha=1/3, adjust=False).mean()).ewm(alpha=1/3, adjust=False).mean().values
    f["n0m"] = pd.Series(rsv(21)).ewm(alpha=1/5, adjust=False).mean().values
    f["n0l"] = pd.Series(rsv(55)).ewm(alpha=1/5, adjust=False).mean().values
    if candles:
        rg = np.maximum(H - L, 1e-9); body = C - O; ab = np.abs(body)
        br, ur, lr = ab / rg, (H - np.maximum(O, C)) / rg, (np.minimum(O, C) - L) / rg
        tr3 = C / np.r_[np.full(3, np.nan), C[:-3]] - 1
        pb_, po, pc = np.r_[np.nan, body[:-1]], np.r_[np.nan, O[:-1]], np.r_[np.nan, C[:-1]]
        p2b, p2o, p2c, p2br = np.r_[np.full(2, np.nan), body[:-2]], np.r_[np.full(2, np.nan), O[:-2]], np.r_[np.full(2, np.nan), C[:-2]], np.r_[np.full(2, np.nan), br[:-2]]
        pbr = np.r_[np.nan, br[:-1]]
        f.update({"cb_body": br, "cb_up": ur, "cb_lo": lr, "cb_clv": (C - L) / rg,
                  "cp_doji": (ab <= 0.1 * rg).astype(float), "cp_hammer": ((lr >= 0.6) & (ur <= 0.15) & (br <= 0.35) & (tr3 < 0)).astype(float),
                  "cp_star": ((ur >= 0.6) & (lr <= 0.15) & (br <= 0.35) & (tr3 > 0)).astype(float),
                  "cp_bull_eng": ((pb_ < 0) & (body > 0) & (O <= pc) & (C >= po)).astype(float),
                  "cp_bear_eng": ((pb_ > 0) & (body < 0) & (O >= pc) & (C <= po)).astype(float),
                  "cp_morning": ((p2b < 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body > 0) & (C > (p2o + p2c) / 2)).astype(float),
                  "cp_evening": ((p2b > 0) & (p2br >= 0.5) & (pbr <= 0.3) & (body < 0) & (C < (p2o + p2c) / 2)).astype(float)})
    return f


def features(version, days, G, daily, ctx, target_day):
    D = len(days); DEC = np.arange(30, 331, 5); t = int(np.where(days == target_day)[0][0])
    X = {}
    tfs = (1, 5, 15, 60, 240) if version == 1 else (1, 5, 15, 60, 240, 390)
    for tf in tfs:
        if tf == 390:                                               # daily candles from Yahoo daily bars (long history)
            dly = daily[daily.day < target_day]
            f = ind(dly.o.values, dly.h.values, dly.l.values, dly.c.values, candles=True)
            for name, arr in f.items():
                X[f"{name}_390"] = np.full(len(DEC), arr[-1])
            continue
        ends = list(range(tf - 1, NM, tf)) if tf < 240 else [239, 389]
        starts = [0] + [e + 1 for e in ends[:-1]]
        H = np.stack([G["h"][:, s:e + 1].max(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
        L = np.stack([G["l"][:, s:e + 1].min(axis=1) for s, e in zip(starts, ends)], axis=1).ravel()
        O = G["o"][:, starts].ravel(); C = G["c"][:, ends].ravel()
        f = ind(O, H, L, C, candles=(version == 2 and tf >= 5))
        idx = t * len(ends) + (np.searchsorted(ends, DEC, side="right") - 1)
        for name, arr in f.items():
            X[f"{name}_{tf}"] = arr[idx]
    close, open0 = G["c"][t], G["o"][t, 0]
    prev_close = daily[daily.day < target_day].c.values[-1]
    prev2 = daily[daily.day < target_day].c.values[-2]
    vix, gex, dix = ctx
    prev_day = daily[daily.day < target_day].day.values[-1]
    X["mins"] = DEC; X["ret_open"] = close[DEC] / open0 - 1; X["gap"] = np.full(len(DEC), open0 / prev_close - 1)
    X["prev_ret"] = np.full(len(DEC), prev_close / prev2 - 1)
    X["vix"] = np.full(len(DEC), vix.get(prev_day, np.nan)); X["gex"] = np.full(len(DEC), gex.get(prev_day, np.nan))
    X["dix"] = np.full(len(DEC), dix.get(prev_day, np.nan))
    return pd.DataFrame(X), DEC


def est_pnl(move_bp, hold, tod, look):
    t = look[(look.hold == hold) & (look.tod == tod)].sort_values("move_bp")
    return float(np.interp(move_bp, t.move_bp.values, t.pnl.values))


def run():
    look = pd.read_csv(os.path.join(FZ, "option_pnl_lookup.csv"))
    days, G, last_off, one = minute_grid()
    d1 = yahoo("1d", "2y"); d1["day"] = d1.t.dt.strftime("%Y-%m-%d"); daily = d1.drop_duplicates("day", keep="last")
    vix, gex, dix = context()
    done = set(open(DONE).read().split()) if os.path.exists(DONE) else set()
    today_ny = datetime.now(timezone.utc).astimezone(pd.Timestamp.now(tz=NY).tz).strftime("%Y-%m-%d")
    hour_ny = pd.Timestamp.now(tz=NY).hour
    todo = [d for d in days if d in one and d not in done and (d < today_ny or hour_ny >= 17) and last_off.get(d, -1) >= 380]
    new = []
    for d in todo:
        t = int(np.where(days == d)[0][0])
        for version in (1, 2):
            meta = json.load(open(os.path.join(FZ, f"v{version}_meta.json")))
            X, DEC = features(version, days, G, daily, (vix.shift(0).to_dict(), gex.to_dict(), dix.to_dict()), d)
            X = X[meta["columns"]]
            P = np.column_stack([xgb.Booster(model_file=os.path.join(FZ, f"v{version}_{r}{h}.json")).predict(xgb.DMatrix(X)) for r, h in meta["keys"]])
            best, bval = P.argmax(axis=1), P.max(axis=1)
            cnt, lost, free = 0, False, -1
            for j, m in enumerate(DEC):
                if bval[j] <= meta["tau"] or cnt >= 2 or lost or m <= free:
                    continue
                right, hold = meta["keys"][best[j]]
                e, x = m + 2, min(m + 2 + hold, 389)
                s_in, s_out = G["c"][t, e], G["c"][t, x]
                move = (s_out / s_in - 1) * 1e4 * (1 if right == "C" else -1)
                pnl = est_pnl(move, hold, "am" if m < 210 else "pm", look)
                new.append([d, version, f"{(570 + m) // 60:02d}:{(570 + m) % 60:02d}", right, hold, round(float(bval[j]), 3), round(s_in, 2),
                            round(s_out, 2), round(move, 2), round(pnl, 2)])
                cnt += 1; free = m + hold + 1; lost = pnl < 0
        done.add(d)
    if new:
        first = not os.path.exists(LOG)
        with open(LOG, "a", newline="") as fh:
            w = csv.writer(fh)
            if first:
                w.writerow(["day", "version", "decision_ny", "right", "hold_min", "pred", "spy_in", "spy_out", "move_bp", "est_pnl"])
            w.writerows(new)
    open(DONE, "w").write("\n".join(sorted(done)))
    print(f"{datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z processed {todo} -> {len(new)} trades")


def summary():
    lines = [f"SPY model forward paper test - summary built {datetime.now(timezone.utc):%Y-%m-%d %H:%M}Z (models frozen 2025-10-31)"]
    days = open(DONE).read().split() if os.path.exists(DONE) else []
    lines.append(f"US sessions processed: {len(days)}" + (f" ({min(days)} .. {max(days)})" if days else ""))
    if os.path.exists(LOG):
        T = pd.read_csv(LOG)
        for v, g in T.groupby("version"):
            mv = g.move_bp; t = mv.mean() / (mv.std() + 1e-12) * np.sqrt(len(mv)) if len(mv) > 1 else float("nan")
            lines.append(f"  v{v}: {len(g)} trades | est. option P&L ${g.est_pnl.sum():,.0f} (${g.est_pnl.mean():.2f}/trade/contract) | "
                         f"SPY moved the model's way {100 * (mv > 0).mean():.0f}% | mean {mv.mean():+.1f} bp (t {t:+.2f})")
        lines.append("  last 10 trades:")
        lines += ["    " + ", ".join(str(x) for x in r) for r in T.tail(10).values.tolist()]
    else:
        lines.append("  no trades yet")
    lines.append("Backtest reference (out of sample 2023-25): ~6 trades a month, +$2-3 a contract a trade; real bid/ask Nov 25-Jul 26: +$6-9.")
    open(os.path.join(HERE, "summary.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    {"run": run, "summary": summary}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
