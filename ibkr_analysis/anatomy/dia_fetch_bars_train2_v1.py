#!/usr/bin/env python3
"""DIA one-minute bars from the public Yahoo chart endpoint, for the DIA forward paper record (PREREG_2026-12-08_dia-busy-hour-buy-forward-paper_v1.md).
The download and the volume cleaning are the SPY fetch's own functions (ag_a17_fetch_bars_train2_v1, imported, not edited). The completeness rule, the VIX gate and the
store step are written again here after the SPY ones, with three additions from the review of 8 Dec 2026: a half day needs a last bar at 13:00-13:02; a day refused for
the VIX file has its own exit code; and a day is never stored across a hole (a session the SPY store has but this delivery does not).
The VIX file is NOT fetched here: the SPY job keeps it, and a DIA day is stored only once that file reaches the prior session.
  --raw : write the raw first fetch (for the feed check). Default: store every complete new day in dia_fwd/yahoo_DIA_1m.parquet.
Exit codes: 0 a new day stored; 3 nothing new; 4 a day is waiting for the VIX file; 5 a hole in the sessions (needs a person)."""
import json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a17_fetch_bars_train2_v1 as F
DIR = os.path.join(HERE, "dia_fwd"); STORE = os.path.join(DIR, "yahoo_DIA_1m.parquet"); SCALE = os.path.join(DIR, "yahoo_DIA_vol_scale.json"); RAW = os.path.join(DIR, "yahoo_DIA_raw_first_fetch.parquet")


def main():
    os.makedirs(DIR, exist_ok=True); new = F.yahoo_1m("DIA")
    if "--raw" in sys.argv:
        assert not os.path.exists(RAW), "raw first fetch exists"; new.to_parquet(RAW, index=False); print("[DIA fetch] raw fetch written:", new.groupby("date").size().to_dict(), flush=True); return 0
    new = F.clean_volume(new, json.load(open(SCALE))); old = pd.read_parquet(STORE) if os.path.exists(STORE) else new.iloc[:0]
    n = new.groupby("date").size(); have = set(old["date"]); last_m = new.groupby("date")["m"].max()
    full = lambda d: (n[d] >= 180 and 780 <= last_m[d] <= 782) if d in F.EARLY_CLOSE else (n[d] >= 380 and last_m[d] >= 958)   # noqa: E731
    ok_days = sorted(d for d in n.index if full(d) and d not in have); short = {d: (int(n[d]), int(last_m[d])) for d in n.index if not full(d) and d not in have}
    if short: print("[DIA fetch] NOT stored (incomplete day: bars, last minute; will retry):", short, flush=True)
    try: vix_last = pd.to_datetime(pd.read_csv(F.VIX_OUT)["DATE"], format="%m/%d/%Y").max().strftime("%Y-%m-%d")
    except Exception as e: print("[DIA fetch] the VIX file could not be read (%s); will retry" % e, flush=True); return 4
    sessions = sorted(have | set(n.index)); late = []
    for d in list(ok_days):
        prev = [x for x in sessions if x < d]
        if prev and vix_last < prev[-1]: ok_days.remove(d); late.append(d)
    if late: print("[DIA fetch] NOT stored (the VIX file ends %s, before the prior session; will retry):" % vix_last, late, flush=True)
    if have and ok_days:                                                            # no hole: every SPY session after DIA's last stored day and before a new day must be stored or in this batch
        spy = set(pd.read_parquet(os.path.join(F.FWD, "yahoo_SPY_1m.parquet"), columns=["date"])["date"]); last = max(have); got = have | set(ok_days)
        hole = sorted(x for x in spy if last < x < max(ok_days) and x not in got)
        if hole: print("[DIA fetch] STOP: sessions %s are in the SPY store but not in the DIA store or this delivery; nothing stored" % hole, flush=True); return 5
    if not ok_days: print("[DIA fetch] nothing new; last stored day", old["date"].max() if len(old) else None, flush=True); return 4 if late else 3
    out = pd.concat([old, new[new["date"].isin(ok_days)]], ignore_index=True).sort_values("time_key").reset_index(drop=True)
    out.to_parquet(STORE + ".tmp", index=False); os.replace(STORE + ".tmp", STORE); print("[DIA fetch] stored", {d: int(n[d]) for d in ok_days}, "| days in store", out["date"].nunique(), flush=True); return 0


if __name__ == "__main__":
    sys.exit(main())
