"""Cycle 27 stage 1: SPY Nasdaq trades (with aggressor side), regular session, every trading day 3 Nov 2025 - 30 Apr 2026.
Second friend's Databento account (key file ~/.databento_key_friend2, passed in the environment, never printed).
Owner approved US$9.17 on 1 Dec 2026. Hard cap APPROVED_USD for the whole pull; the shared ledger ~/mm/gex/friend2_spend.json is
updated before each paid request (reserve) and after (actual).
  python c27_pull_trades_v1.py cost     free: exact total for all days
  python c27_pull_trades_v1.py pull     paid, stops before crossing the cap"""
import os, sys, json, datetime as dt
import numpy as np, databento as db
from zoneinfo import ZoneInfo
APPROVED_USD = 9.17; NY = ZoneInfo("America/New_York"); UTC = ZoneInfo("UTC")
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "trades"); os.makedirs(OUT, exist_ok=True)
LEDGER = os.path.expanduser("~/mm/gex/friend2_spend.json")
Z = np.load(os.path.expanduser("~/mm/conf_v1/cycle22_modal/cycle8_data.npz"), allow_pickle=False)
DAYS = [str(d) for d in Z["dates"] if "2025-11-03" <= str(d) <= "2026-04-30"]


def window(d):
    y, m, dd = map(int, d.split("-"))
    a = dt.datetime(y, m, dd, 9, 30, tzinfo=NY).astimezone(UTC); b = dt.datetime(y, m, dd, 16, 0, tzinfo=NY).astimezone(UTC)
    return a.strftime("%Y-%m-%dT%H:%M"), b.strftime("%Y-%m-%dT%H:%M")


c = db.Historical(os.environ["DATABENTO_API_KEY"])
if sys.argv[1] == "cost":
    tot = 0.0
    for d in DAYS:
        a, b = window(d); tot += c.metadata.get_cost(dataset="XNAS.ITCH", schema="trades", symbols=["SPY"], start=a, end=b)
    print(f"{len(DAYS)} days {DAYS[0]} .. {DAYS[-1]}: exact cost ${tot:.4f} (approved ${APPROVED_USD}); nothing bought")
else:
    L = json.load(open(LEDGER)); spent_here = sum(r["usd"] for r in L["requests"] if r["day"].startswith("c27 "))
    for d in DAYS:
        f = os.path.join(OUT, f"{d}.dbn.zst")
        if os.path.exists(f): continue
        a, b = window(d); cst = c.metadata.get_cost(dataset="XNAS.ITCH", schema="trades", symbols=["SPY"], start=a, end=b)
        if spent_here + cst > APPROVED_USD + 1e-9:
            print(f"STOP at {d}: ${cst:.4f} would cross the approved ${APPROVED_USD} (${spent_here:.4f} spent)", flush=True); break
        L["total_usd"] += cst; L["requests"].append(dict(day=f"c27 {d} SPY XNAS trades", usd=cst, n=1, note="owner approved US$9.17 on 1 Dec 2026", at=dt.datetime.now().isoformat(timespec="seconds")))
        json.dump(L, open(LEDGER, "w"), indent=1); spent_here += cst
        c.timeseries.get_range(dataset="XNAS.ITCH", schema="trades", symbols=["SPY"], start=a, end=b, path=f)
        print(f"{d} ${cst:.4f} -> {os.path.getsize(f) / 1e6:.1f} MB | spent ${spent_here:.4f}", flush=True)
    print(f"DONE: ${spent_here:.4f} spent on cycle 27 (ledger total ${L['total_usd']:.2f})", flush=True)
