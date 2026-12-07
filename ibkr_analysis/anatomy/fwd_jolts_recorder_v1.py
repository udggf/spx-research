"""Forward paper record of the JOLTS release shock (PREREG_2026-12-07_jolts-shock-forward-paper_v1.md; a lead, not part of Trading Model V1). Free: Yahoo
1-minute SPY bars only, no paid request. One row a session: the 10:05 reading (six-minute move, five-minute volume against its previous 20 sessions), and
for a signal the SPY move from the 10:06 price to the 15:55 price in the direction of the reading. JOLTS days are the record; all other days are the control.
Yahoo bars carry bar-START labels: the 10:04 bar closes at 10:05.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_jolts_recorder_v1.py [--backfill] [--dry-run]"""
import argparse, json, os, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdV"))
import fwd_realquotes_v1 as base  # noqa: E402
import fwd_v20_tracker_v1 as trk  # noqa: E402

OUT = os.path.join(base.OUT, "jolts"); NY = "America/New_York"; FIRST_DAY = "2026-12-08"
JOLTS = {"2027-01-05", "2027-02-02", "2027-03-09", "2027-03-30", "2027-05-04", "2027-06-02", "2027-06-29", "2027-08-03", "2027-08-31", "2027-10-05", "2027-11-02", "2027-12-01"}
VOL_BARS = ["10:00", "10:01", "10:02", "10:03", "10:04"]                       # the five minutes 10:00-10:05
B_0959, B_1005, B_1006, B_1555 = "09:58", "10:04", "10:05", "15:54"            # bar-start labels whose CLOSE is the price at 09:59, 10:05, 10:06, 15:55
log = lambda *a: print(time.strftime("%Y-%m-%d %H:%M:%S"), "[jolts]", *a, flush=True)  # noqa: E731


def bars(url):
    r = json.loads(trk.get(url))["chart"]["result"][0]
    if "timestamp" not in r: return pd.DataFrame(columns=["day", "hm", "c", "v"])
    q = r["indicators"]["quote"][0]; t = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY)
    M = pd.DataFrame(dict(day=t.strftime("%Y-%m-%d"), hm=t.strftime("%H:%M"), c=q["close"], v=q["volume"])).dropna()
    return M[(M.hm >= "09:30") & (M.hm <= "15:59")].drop_duplicates(["day", "hm"], keep="last")


def fetch(backfill):
    if not backfill:
        return bars("https://query1.finance.yahoo.com/v8/finance/chart/SPY?range=7d&interval=1m&includePrePost=false")
    now = int(time.time()); parts = []
    for k in range(5):                                                          # Yahoo serves 1-minute bars for about the last 30 days, at most 8 days a request
        p2 = now - k * 7 * 86400; p1 = max(p2 - 7 * 86400, now - 29 * 86400 + 3600)   # review 2: reach back 29 days, not 28
        if p1 >= p2: continue
        try: parts.append(bars(f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1={p1}&period2={p2}&interval=1m&includePrePost=false"))
        except Exception as e: log("backfill chunk", k, "failed:", repr(e)[:120])
    return pd.concat(parts, ignore_index=True).drop_duplicates(["day", "hm"], keep="last") if parts else pd.DataFrame(columns=["day", "hm", "c", "v"])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--backfill", action="store_true"); a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True); vpath, rpath = os.path.join(OUT, "vol5.json"), os.path.join(OUT, "jolts_record.csv")
    VOL = base.load_json(vpath, {}); REC = pd.read_csv(rpath, dtype=str) if os.path.exists(rpath) else pd.DataFrame()
    done = set(REC.day[REC.r6_bp.notna()]) if len(REC) and "r6_bp" in REC else set()   # review 1: a row with only a note is retried on later runs
    try:
        M = fetch(a.backfill); ses = [x for x in trk.yahoo_close("SPY", start="2026-09-01").date if x not in base.HALF_DAYS]   # full sessions only, as in the test
    except Exception as e:
        log("fetch failed:", repr(e)[:160], ": run skipped"); sys.exit(1)
    today = pd.Timestamp.now(NY).strftime("%Y-%m-%d"); closed = pd.Timestamp.now(NY).strftime("%H:%M") >= "16:05"
    rows = []
    for day, g in sorted(M.groupby("day"), key=lambda x: x[0]):
        px = dict(zip(g.hm, g.c)); vv = dict(zip(g.hm, g.v))
        if all(b in vv for b in VOL_BARS):
            VOL[day] = float(sum(vv[b] for b in VOL_BARS))                       # volume history for every session seen, before any rule
        if day < FIRST_DAY or day in done or day in base.HALF_DAYS or (day == today and not closed) or day not in ses: continue
        row = dict(day=day, jolts=day in JOLTS); i = ses.index(day); prev = ses[max(0, i - 20):i]
        need = [B_0959, B_1005, B_1006, B_1555]
        if any(b not in px for b in need) or day not in VOL:
            row["note"] = "a needed 1-minute bar is missing: no reading"
        elif len(prev) < 20 or any(p not in VOL for p in prev):
            row["note"] = "volume history of the previous 20 sessions incomplete: no reading"
        else:
            r6 = px[B_1005] / px[B_0959] - 1; p80 = float(np.quantile([VOL[p] for p in prev], 0.8)); gate = bool(abs(r6) >= 0.0025 and VOL[day] > p80); side = int(np.sign(r6))
            row.update(r6_bp=round(r6 * 1e4, 2), vol5=VOL[day], vol5_p80=round(p80, 0), signal=gate, side=side, px_1006=round(px[B_1006], 4), px_1555=round(px[B_1555], 4))
            if gate and side != 0: row["ret_bp"] = round(side * (px[B_1555] / px[B_1006] - 1) * 1e4, 2)
        rows.append(row)
    if a.dry_run:
        log("dry run: volume days", len(VOL), "new rows", rows[-3:]); return
    base.save_json(vpath, dict(sorted(VOL.items())))
    if rows:
        if len(REC): REC = REC[~REC.day.isin([r_["day"] for r_ in rows])]          # review 1: a retried day replaces its note row
        REC = pd.concat([REC, pd.DataFrame(rows)], ignore_index=True).sort_values("day"); tmp = rpath + ".tmp"; REC.to_csv(tmp, index=False); os.replace(tmp, rpath)
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), volume_days=len(VOL), rows=int(len(REC)))
    if len(REC):
        r = pd.to_numeric(REC.get("ret_bp", pd.Series(index=REC.index, dtype=float)), errors="coerce"); j = REC.jolts.astype(str) == "True"   # review 3
        S.update(jolts_days=int(j.sum()), jolts_signals=int(r[j].notna().sum()), jolts_mean_bp=(round(float(r[j].mean()), 1) if r[j].notna().any() else None),
                 control_signals=int(r[~j].notna().sum()), control_mean_bp=(round(float(r[~j].mean()), 1) if r[~j].notna().any() else None))
    base.save_json(os.path.join(OUT, "jolts_summary.json"), S); log("volume days", len(VOL), "rows added", len(rows), "total", len(REC))


if __name__ == "__main__":
    main()
