"""Forward PAPER record of R1 / R2 (PREREG_2026-11-26_ta-time-rules_v1.md). No orders anywhere. Runs after the US close on train2:
  cd ~/fwdTT && ~/mm/venv/bin/python -I fwd_ta_time_v1.py
Data: Yahoo public chart endpoint (SPY 15m bars for the indicators, SPY 1m bars for entry / exit prices, ^VIX daily).
Writes days.csv (one row a recorded day, indicator values even when no trade) and trades.csv. Idempotent: a recorded day is never rewritten."""
import datetime as dt, json, os, sys, time, urllib.request
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
HOME = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HOME)
from ta_time_rules_lib import R1_TIME, R2_TIMES, R3_TIME, EXIT_CLOSE, rsi14, ema_stack, r1_signal, r2_signal, r3_signal  # noqa: E402
import pickle  # noqa: E402
from combo_lib_v1 import FEATS as CFEATS, daily_context, lite_features  # noqa: E402
LITE_ON = False                                                     # owner 27 Nov 2026: lean / LITE model discarded; scoring off (backup .bak_20261127_lite)
COMBO = os.path.join(HOME, "combo_forward.csv")                    # frozen LITE model (PREREG_2026-11-26_combo-lean-rules_v1.md Part 2)
FROZEN = pickle.load(open(os.path.join(HOME, "combo", "combo_lite_frozen_v1.pkl"), "rb"))
assert FROZEN["feats"] == CFEATS, "frozen model inputs differ from combo_lib_v1"


def combo_predict(mdl, x):
    Z = np.clip(np.nan_to_num((x - mdl["med"]) / mdl["iqr"], nan=0.0), -10, 10)
    return float(0.5 * (mdl["lr"].predict_proba(Z)[:, 1] + mdl["gb"].predict_proba(Z)[:, 1])[0])

NY = ZoneInfo("America/New_York"); UA = {"User-Agent": "Mozilla/5.0"}
START = "2026-11-27"                                  # first forward day (plan filed 26 Nov 2026 AEST, after the 25 Nov US session)
DAYS, TRADES = os.path.join(HOME, "days.csv"), os.path.join(HOME, "trades.csv")


def log(m):
    print(f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}", flush=True)


def get(url):
    for k in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            if k == 2:
                raise
            log(f"retry ({str(e)[:60]})"); time.sleep(5 * (k + 1))


def chart(sym, interval, p1, p2):
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval={interval}")["chart"]["result"][0]
    if not r.get("timestamp"):
        return pd.DataFrame(columns=["ts", "close"])
    q = r["indicators"]["quote"][0]
    x = pd.DataFrame(dict(ts=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY), close=q["close"], high=q.get("high"), low=q.get("low"))).dropna(subset=["close"])
    x["d"] = x.ts.dt.strftime("%Y-%m-%d"); x["m"] = x.ts.dt.hour * 60 + x.ts.dt.minute
    return x


def main():
    now = int(time.time())
    b15 = chart("SPY", "15m", now - 58 * 86400, now); b15 = b15[(b15.m >= 570) & (b15.m <= 945)]
    full = b15.groupby("d").m.agg(["count", "max"]); good = full[(full["count"] == 26) & (full["max"] == 945)].index
    b15 = b15[b15.d.isin(good)].sort_values("ts").reset_index(drop=True)            # completed full regular-hours days only
    m1 = pd.concat([chart("SPY", "1m", now - (k + 1) * 6 * 86400, now - k * 6 * 86400) for k in range(2)]).drop_duplicates("ts")
    vx = chart("%5EVIX", "1d", now - 3 * 365 * 86400, now); vclose = dict(zip(vx.d, vx.close))
    b5 = chart("SPY", "5m", now - 58 * 86400, now); b5 = b5[(b5.m >= 570) & (b5.m <= 955)]
    f5 = b5.groupby("d").m.agg(["count", "max"]); good5 = set(f5[(f5["count"] == 78) & (f5["max"] == 955)].index)
    b5 = b5[b5.d.isin(good5)].sort_values("ts").reset_index(drop=True); STK5 = ema_stack(b5.close.values); d5, m5 = b5.d.values, b5.m.values
    dd = chart("SPY", "1d", now - 5 * 365 * 86400, now); dd = dd.sort_values("ts"); dd["e200"] = dd.close.ewm(span=200, adjust=False).mean()
    dclose, de200 = dict(zip(dd.d, dd.close)), dict(zip(dd.d, dd.e200)); ddays = sorted(dclose)
    esf = pd.concat([chart("ES%3DF", "1m", now - (k + 1) * 6 * 86400, now - k * 6 * 86400) for k in range(2)]).drop_duplicates("ts").sort_values("ts")
    done = set(pd.read_csv(DAYS).d) if os.path.exists(DAYS) else set()
    flat = b15.close.values; RSI, STK = rsi14(flat), ema_stack(flat); dcol = b15.d.values; mcol = b15.m.values
    vdays = sorted(vclose)
    ddl = list(dd.d.values); vix_al = pd.Series([vclose.get(x, np.nan) for x in ddl]).ffill().values
    ctxf = daily_context(dd.close.values, dd.high.values, dd.low.values, vix_al); R15c = RSI
    new_days, new_trades, combo_rows = [], [], []
    for d in sorted(set(m1.d)):
        if d < START or d in done or d not in set(good):
            continue
        p = m1[m1.d == d].set_index("m").close
        if p.index.max() < 959 or len(p) < 380:
            log(f"{d}: incomplete 1m day, skipped this run"); continue
        prior = [x for x in vdays if x < d]; pv = vclose[prior[-1]] if prior else np.nan
        wd = dt.date.fromisoformat(d).weekday(); row = dict(d=d, prev_vix=pv, weekday=wd, run_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"))
        def at(minute):                                 # last completed 15m bar before the decision minute (start <= minute - 15)
            k = np.where((dcol < d) | ((dcol == d) & (mcol <= minute - 15)))[0]; return k[-1]
        def px(minute):
            for off in (0, 1, -1, 2):
                if minute + off in p.index:
                    return float(p[minute + off])
            return np.nan
        f = at(R1_TIME); row["rsi15_1200"] = float(RSI[f]); s = r1_signal(pv, RSI[f])
        for nocond in (False, True):
            s = r1_signal(22.0 if nocond else pv, RSI[f])
            if s:
                e, x = px(R1_TIME), px(EXIT_CLOSE)
                new_trades.append(dict(d=d, rule="R1" + (" no VIX condition" if nocond else ""), entry_m=R1_TIME, exit_m=EXIT_CLOSE, side=s, entry=e, exit=x, bp=s * (x / e - 1) * 1e4))
        for mnt in R2_TIMES:
            f = at(mnt); row[f"stack15_{mnt}"] = float(STK[f])
            for nocond in (False, True):
                s = r2_signal(True if nocond else wd == 4, STK[f])
                if s:
                    e, x = px(mnt), px(mnt + 60)
                    new_trades.append(dict(d=d, rule="R2" + (" every weekday" if nocond else ""), entry_m=mnt, exit_m=mnt + 60, side=s, entry=e, exit=x, bp=s * (x / e - 1) * 1e4))
        k5 = np.where((d5 < d) | ((d5 == d) & (m5 <= R3_TIME - 5)))[0]
        pdd = [x for x in ddays if x < d]; pc, pe = (dclose[pdd[-1]], de200[pdd[-1]]) if pdd else (np.nan, np.nan)
        st5 = float(STK5[k5[-1]]) if (len(k5) and d in good5) else np.nan; row.update(stack5_1200=st5, prev_close=pc, prev_ema200=pe)
        for cond, nm in ((True, "R3"), (False, "R3 all days")):
            s3 = r3_signal(pc, pe, pv, st5, cond)
            if s3:
                e, x = px(R3_TIME), px(EXIT_CLOSE)
                new_trades.append(dict(d=d, rule=nm, entry_m=R3_TIME, exit_m=EXIT_CLOSE, side=s3, entry=e, exit=x, bp=s3 * (x / e - 1) * 1e4))
        e = esf[esf.d == d]; e829, e929 = e[e.m <= 509], e[e.m <= 569]
        pre = (float(e929.close.iloc[-1]) / float(e829.close.iloc[-1]) - 1) * 1e4 if (len(e829) and len(e929) and e829.m.iloc[-1] >= 480 and e929.m.iloc[-1] >= 540) else np.nan
        row["es_pre_bp"] = pre
        if np.isfinite(pre) and pre != 0:
            s4 = 1 if pre > 0 else -1; e_, x_ = px(571), px(EXIT_CLOSE)
            new_trades.append(dict(d=d, rule="R4", entry_m=571, exit_m=EXIT_CLOSE, side=s4, entry=e_, exit=x_, bp=s4 * (x_ / e_ - 1) * 1e4))
            if abs(pre) >= 10:
                new_trades.append(dict(d=d, rule="R4 |PRE| >= 10 bp", entry_m=571, exit_m=EXIT_CLOSE, side=s4, entry=e_, exit=x_, bp=s4 * (x_ / e_ - 1) * 1e4))
        try:                                                                # frozen LITE model, every 5 minutes 10:00-15:00
            i_d = ddl.index(d); ctx = ctxf(i_d); m1d = m1[m1.d == d].set_index("m").sort_index()
            Cd = m1d.close.reindex(range(570, 960)).ffill().values; Hd = m1d.high.reindex(range(570, 960)).ffill().values; Ld = m1d.low.reindex(range(570, 960)).ffill().values
            pdd2 = [x for x in ddl if x < d]; ep = esf[(esf.d == pdd2[-1]) & (esf.m <= 959)] if pdd2 else esf.iloc[:0]; e929b = esf[(esf.d == d) & (esf.m <= 569)]
            on = (float(e929b.close.iloc[-1]) / float(ep.close.iloc[-1]) - 1) * 1e4 if (len(ep) and len(e929b) and ep.m.iloc[-1] >= 950 and e929b.m.iloc[-1] >= 540) else np.nan
            for mnt in (range(600, 901, 5) if LITE_ON else ()):
                jj = mnt - 570
                k15 = np.where((dcol < d) | ((dcol == d) & (mcol <= 556 + jj)))[0][-1]; k5b = np.where((d5 < d) | ((d5 == d) & (m5 <= 566 + jj)))[0]
                st5b = float(STK5[k5b[-1]]) if (len(k5b) and d in good5) else np.nan
                ft = lite_features(jj, Cd, Hd, Ld, ctx, float(STK[k15]), st5b, float(R15c[k15]), wd == 4, on, pre)
                if ft is None:
                    continue
                xv = np.array([[ft[c_] for c_ in CFEATS]], float); rr = dict(d=d, minute=mnt)
                for hz, hmin in (("15m", 15), ("60m", 60), ("close", None)):
                    rr["p_up_" + hz] = round(combo_predict(FROZEN["models"][hz], xv), 5)
                    ex_ = 385 if hmin is None else jj + hmin
                    rr["y_" + hz] = round((Cd[ex_] / Cd[jj] - 1) * 1e4, 3) if ex_ <= 385 else np.nan
                rr.update({c_: (round(float(ft[c_]), 4) if np.isfinite(ft[c_]) else np.nan) for c_ in CFEATS}); combo_rows.append(rr)
        except Exception as ex_c:  # noqa: BLE001
            log(f"{d}: combo scoring failed ({repr(ex_c)[:160]})")
        new_days.append(row)
    if new_days:
        pd.DataFrame(new_days).to_csv(DAYS, mode="a", header=not os.path.exists(DAYS), index=False)
    if new_trades:
        pd.DataFrame(new_trades).to_csv(TRADES, mode="a", header=not os.path.exists(TRADES), index=False)
    if combo_rows:
        pd.DataFrame(combo_rows).to_csv(COMBO, mode="a", header=not os.path.exists(COMBO), index=False)
    log(f"recorded {len(new_days)} day(s), {len(new_trades)} trade row(s), {len(combo_rows)} combo row(s)")
    if os.path.exists(TRADES):
        T = pd.read_csv(TRADES)
        for r_, g in T.groupby("rule"):
            log(f"  {r_}: {len(g)} trades, hit {100 * (g.bp > 0).mean():.0f}%, mean {g.bp.mean():+.2f} bp")


if __name__ == "__main__":
    main()
