#!/usr/bin/env python3
"""Lists weekdays from 8 Dec 2026 that are NOT in the stored forward minute bars (review 8 Dec round 2, item 3 finding 5: a halt day or thin delivery is dropped silently,
and Yahoo serves only 7 days). Market holidays appear in the list too and are for a person to tick off. Reads only; prints dates and bar counts, no prices.
train2: cd ~/mm/ag_work && ~/mm/venv/bin/python -I -B -W ignore fwd_sessions_check_train2_v1.py"""
import json, os
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
if __name__ == "__main__":
    b = pd.read_parquet(os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"), columns=["date", "m"]); cnt = b.groupby("date").m.agg(["size", "max"]); last = cnt.index.max()
    want = [d.strftime("%Y-%m-%d") for d in pd.bdate_range("2026-12-08", last)]; miss = [d for d in want if d not in cnt.index]; thin = {d: [int(cnt.loc[d, "size"]), int(cnt.loc[d, "max"])] for d in want if d in cnt.index and (cnt.loc[d, "size"] < 380 or cnt.loc[d, "max"] < 958)}
    hc = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"); have = set(pd.read_csv(hc).d.astype(str).str.replace(r"(\d{4})(\d{2})(\d{2})", r"\1-\2-\3", regex=True)) if os.path.exists(hc) else set()
    print(json.dumps(dict(stored_to=last, weekdays_since_8_dec=len(want), not_in_bar_store=miss, thin_or_short_days=thin, in_bars_but_not_in_card_record=[d for d in want if d in cnt.index and d not in have]), indent=1))
