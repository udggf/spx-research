#!/usr/bin/env python3
"""Free one-minute bars of the seven biggest stocks and QQQ for the forward reading R5 (PREREG_2026-12-08_big-tech-confirmed-sell-forward-paper_v1.md).
Download = the SPY fetch's own function (ag_a17_fetch_bars_train2_v1.yahoo_1m, imported, not edited). Only complete sessions are stored; a stored day is never rewritten."""
import os, sys, time
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a17_fetch_bars_train2_v1 as F
DIR = os.path.join(HERE, "bt_fwd"); SYMS = ("AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA", "QQQ")


def store(sym): return os.path.join(DIR, "yahoo_%s_1m.parquet" % sym)


def main():
    os.makedirs(DIR, exist_ok=True); bad = 0
    for sym in SYMS:
        try: new = F.yahoo_1m(sym)
        except Exception as e: print("[bt fetch] %s FAILED: %s" % (sym, str(e)[:120]), flush=True); bad += 1; continue
        old = pd.read_parquet(store(sym)) if os.path.exists(store(sym)) else new.iloc[:0]; n = new.groupby("date").size(); last_m = new.groupby("date")["m"].max(); have = set(old["date"])
        full = lambda d: (n[d] >= 180 and 780 <= last_m[d] <= 782) if d in F.EARLY_CLOSE else (n[d] >= 380 and last_m[d] >= 958)   # noqa: E731
        ok = sorted(d for d in n.index if full(d) and d not in have); short = {d: (int(n[d]), int(last_m[d])) for d in n.index if not full(d) and d not in have}
        if short: print("[bt fetch] %s not stored (incomplete: bars, last minute):" % sym, short, flush=True)
        if ok:
            out = pd.concat([old, new[new["date"].isin(ok)]], ignore_index=True).sort_values("time_key").reset_index(drop=True); out.to_parquet(store(sym) + ".tmp", index=False); os.replace(store(sym) + ".tmp", store(sym))
        print("[bt fetch] %s stored %s | days in store %d" % (sym, ok, len(have) + len(ok)), flush=True); time.sleep(2)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
