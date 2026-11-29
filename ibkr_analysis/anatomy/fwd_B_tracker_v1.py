"""Forward paper tracker for Playbook B (B_base, frozen v2.1 rule; PREREG_2026-11-24_lockbox-candidates-B-E_v1.md). No AI, no key.
Runs on train2 after the US close (cron). It acts only once per session and only after 16:05 ET on a completed trading day.

Each run:
1. Load the history: the official daily file (copy), VIX and dividends. Append newer sessions from Yahoo's free chart API (daily
   OHLCV + dividend events; ^VIX). Overlapping days are checked against the file and the differences logged.
2. Rerun the v2.1 B code (playbook_B_v1.py, via lockbox_BE_scorer_v1.load_defs) on the whole history. The paper book starts
   2026-07-10, the first day after the Massive holdout:
   - trades entered before GO_LIVE are "catch-up" (unseen post-holdout data);
   - trades entered from GO_LIVE on are "forward".
3. Write paper_B_trades.csv, paper_B_daily.csv (one line per session: close, cumRSI2, above SMA200, signal, position, action) and
   paper_B_summary.json.
python /home/replay/fwdB/fwd_B_tracker_v1.py [--force]"""
import datetime as dt
import json
import os
import sys
import urllib.request
import zoneinfo

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lockbox_BE_scorer_v1 as L  # noqa: E402

DATA = os.path.join(HERE, "data"); OUT = os.path.join(HERE, "out")
BOOK_START, GO_LIVE = "2026-07-10", "2026-11-25"
UA = {"User-Agent": "Mozilla/5.0 (research script)"}
NY = zoneinfo.ZoneInfo("America/New_York")


def get(url, tries=3):
    err = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
    raise RuntimeError(f"fetch failed {url}: {err}")


def yahoo_daily(sym, start="2026-05-01"):
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp()); p2 = int(pd.Timestamp.utcnow().timestamp()) + 86400
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d&events=div"))
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"),
                      "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]}).dropna()
    divs = [(pd.Timestamp(int(v["date"]), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d"), float(v["amount"]))
            for v in (r.get("events", {}) or {}).get("dividends", {}).values()]
    return d.drop_duplicates("date", keep="last"), divs


def main():
    os.makedirs(OUT, exist_ok=True)
    now = dt.datetime.now(NY); today = now.strftime("%Y-%m-%d"); log = open(os.path.join(OUT, "fwd.log"), "a")
    done = os.path.join(OUT, f"done_{today}")
    if "--force" not in sys.argv and (os.path.exists(done) or now.hour * 60 + now.minute < 16 * 60 + 5):
        return
    S = pd.read_csv(os.path.join(DATA, "spy_daily.csv")); S["date"] = S.date.astype(str).str[:10]
    V = pd.read_csv(os.path.join(DATA, "VIX_History.csv"))
    dv = pd.concat([pd.read_csv(os.path.join(DATA, f)) for f in ("spy_dividends_2015_2023_v1.csv", "spy_dividends_2024_20260709_v1.csv")])
    y, ydiv = yahoo_daily("SPY"); yv, _ = yahoo_daily("%5EVIX")
    ov = y.merge(S[["date", "close"]], on="date", suffixes=("_y", "_f"))
    chk = float((ov.close_y - ov.close_f).abs().max()) if len(ov) else None
    new = y[y.date > S.date.max()]
    if "--force" not in sys.argv and today not in set(y.date):
        print(f"{now:%F %T} {today} not a completed session in Yahoo data yet", file=log); return
    S = pd.concat([S, new[S.columns.intersection(new.columns)]], ignore_index=True)
    vd = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vnew = yv[yv.date > vd.max()]
    V = pd.concat([V, pd.DataFrame({"DATE": pd.to_datetime(vnew.date).dt.strftime("%m/%d/%Y"), "OPEN": vnew.open, "HIGH": vnew.high,
                                    "LOW": vnew.low, "CLOSE": vnew.close})], ignore_index=True)
    extra = pd.DataFrame([(d, a) for d, a in ydiv if d > "2026-07-09"], columns=["ex_date", "amount"])
    dv = pd.concat([dv[["ex_date", "amount"]], extra], ignore_index=True).drop_duplicates("ex_date").sort_values("ex_date")
    S.to_csv(os.path.join(DATA, "spy_daily_current.csv"), index=False); V.to_csv(os.path.join(DATA, "VIX_current.csv"), index=False)
    dv.to_csv(os.path.join(DATA, "dividends_current.csv"), index=False)
    cut = S.date.max()
    B = L.load_defs("playbook_B_v1.py", [os.path.join(DATA, "spy_daily_current.csv"), os.path.join(DATA, "VIX_current.csv"),
                                         os.path.join(DATA, "dividends_current.csv"), OUT], "W = World()")
    W = B.World(cut); W.st = int(np.argmax(W.dates >= BOOK_START)); m = B.mask(W)
    T, _, _ = B.simulate(W, m, "none", "sma5"); Ta, _, _ = B.simulate(W, m, "none", "sma5", account=True)
    tr = pd.DataFrame(T)
    if len(tr):
        tr["phase"] = np.where(tr.entry_date >= GO_LIVE, "forward", "catch-up")
        tr["open_at_end"] = tr.exit_reason.eq("end of data")
    tr.to_csv(os.path.join(OUT, "paper_B_trades.csv"), index=False)
    rows = []; pos = None
    for t in range(W.st, W.n):                                                     # one line per session, for the owner's eye check
        d = W.dates[t]; act = "FLAT"
        ent = tr[tr.entry_date == d] if len(tr) else tr; ex = tr[(tr.exit_date == d) & (~tr.open_at_end)] if len(tr) else tr
        if len(ex):
            act = "SELL_AT_CLOSE (close > SMA5)"; pos = None
        if len(ent):
            act = ("SELL + " if len(ex) else "") + "BUY_AT_CLOSE"; pos = d
        elif pos is not None and not len(ex):
            act = f"HOLD (since {pos})"
        rows.append(dict(date=d, close=round(float(W.c[t]), 2), cum_rsi2=round(float(W.cum[t]), 1), above_sma200=bool(W.ac[t] > W.sma200[t]),
                         signal=bool(m[t]), action=act))
    pd.DataFrame(rows).to_csv(os.path.join(OUT, "paper_B_daily.csv"), index=False)
    # ---- G3 overnight in an uptrend (PREREG_2026-11-24_playbook-G-three-situations_v1.md, the L5-O session's rule, paper beside B):
    # every session whose ADJUSTED close is above SMA(200): buy at the close, sell at the next session's open (daily open = 09:30
    # auction), raw = (open + dividend - close - $0.009) / close.
    g3 = [dict(entry_date=W.dates[t], exit_date=W.dates[t + 1], entry_px=round(float(W.c[t]), 2), exit_px=round(float(W.o[t + 1]), 2),
               raw_ret=float((W.o[t + 1] + W.Dv[t + 1] - W.c[t] - B.COMM) / W.c[t]),
               phase="forward" if W.dates[t] >= GO_LIVE else "catch-up")
          for t in range(W.st, W.n - 1) if W.ac[t] > W.sma200[t]]
    G3 = pd.DataFrame(g3); G3.to_csv(os.path.join(OUT, "paper_G3_trades.csv"), index=False)
    g3_today = "BUY_AT_CLOSE (sell next 09:30 open)" if W.ac[W.n - 1] > W.sma200[W.n - 1] else "FLAT (below SMA200)"
    g3_summ = dict(nights=int(len(G3)), win=round(float((G3.raw_ret > 0).mean()), 3) if len(G3) else None,
                   mean_net_per_night=round(float(G3.raw_ret.mean()), 6) if len(G3) else None,
                   total_pct=round(float(((1 + G3.raw_ret).prod() - 1) * 100), 3) if len(G3) else None,
                   by_phase={p: int((G3.phase == p).sum()) for p in ("catch-up", "forward")} if len(G3) else {}, today_action=g3_today)
    # ---- G3 observation lines on QQQ / IWM (L5-O session's replication; NOT registered): unadjusted Yahoo daily close vs its SMA(200),
    # buy the close, sell the next open, $0.009 a share, no dividends (counts against the rule).
    obs = {}
    for sym in ("QQQ", "IWM"):
        try:
            d, _ = yahoo_daily(sym, "2025-03-01"); d = d.reset_index(drop=True)
            sma = d.close.rolling(200).mean()
            nights = [dict(sym=sym, entry_date=d.date[i], exit_date=d.date[i + 1], raw_ret=float((d.open[i + 1] - d.close[i] - 0.009) / d.close[i]),
                           phase="forward" if d.date[i] >= GO_LIVE else "catch-up")
                      for i in range(len(d) - 1) if d.date[i] >= BOOK_START and np.isfinite(sma[i]) and d.close[i] > sma[i]]
            o = pd.DataFrame(nights); o.to_csv(os.path.join(OUT, f"paper_G3obs_{sym}.csv"), index=False)
            obs[sym] = dict(nights=len(o), mean_net_per_night=round(float(o.raw_ret.mean()), 6) if len(o) else None,
                            total_pct=round(float(((1 + o.raw_ret).prod() - 1) * 100), 3) if len(o) else None,
                            today="ON" if np.isfinite(sma.iloc[-1]) and d.close.iloc[-1] > sma.iloc[-1] else "FLAT")
        except Exception as exc:  # noqa: BLE001 - an observation line never stops the registered lines
            obs[sym] = dict(error=f"{type(exc).__name__}: {exc}")
    g3_summ["observation_lines"] = obs
    closed = tr[~tr.open_at_end] if len(tr) else tr
    summ = dict(as_of=cut, book_start=BOOK_START, go_live=GO_LIVE, yahoo_overlap_max_close_diff=chk,
                trades_closed=int(len(closed)), wins=int((closed.raw_ret > 0).sum()) if len(closed) else 0,
                mean_net_per_trade=round(float(closed.raw_ret.mean()), 6) if len(closed) else None,
                unit_total_pct=round(float(((1 + closed.raw_ret).prod() - 1) * 100), 3) if len(closed) else None,
                by_phase={p: int((closed.phase == p).sum()) for p in ("catch-up", "forward")} if len(closed) else {},
                open_position=(tr[tr.open_at_end].iloc[-1][["entry_date", "entry_px"]].to_dict() if len(tr) and tr.open_at_end.any() else None),
                account_100k=(Ta[-1]["equity_after"] if Ta else 100000.0), today_action=rows[-1]["action"] if rows else None,
                G3_overnight=g3_summ)
    json.dump(summ, open(os.path.join(OUT, "paper_B_summary.json"), "w"), indent=1, default=str)
    print(f"{now:%F %T} {cut}: {summ['today_action']} | closed {summ['trades_closed']} mean {summ['mean_net_per_trade']} | yahoo diff {chk}", file=log)
    open(done, "w").close()


if __name__ == "__main__":
    main()
