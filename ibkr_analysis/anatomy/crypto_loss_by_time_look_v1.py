"""Owner 8 Dec 2026: "By timeframe when did we lost most in backtest" - DESCRIPTIVE look (no rule) at the 574 trades by time of day (AEST,
UTC+10), weekday and week. Loading from crypto_side_phase_v1.py."""
import numpy as np
import pandas as pd
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, HOLD

t = pd.to_datetime(T.t0, unit="s", utc=True).dt.tz_convert("Australia/Brisbane")  # noqa: F821
R = pd.DataFrame({"ret": HOLD, "win": T.win.values, "hour": t.dt.hour, "wday": t.dt.day_name().str[:3], "date": t.dt.date})  # noqa: F821
R["block"] = (R.hour // 3 * 3).map(lambda h: f"{h:02d}-{h + 3:02d}")


def show(col, order=None):
    g = R.groupby(col).agg(trades=("ret", "size"), won=("win", "mean"), total=("ret", "sum"), lost=("ret", lambda r: r[r < 0].sum()))
    if order is not None: g = g.reindex(order)
    for k, x in g.iterrows():
        print(f"  {k}: trades {int(x.trades)}, won {x.won:.0%}, total {x.total:+.1f}, losing trades cost {x.lost:.1f}")


print("---- by 3-hour block, AEST ----"); show("block")
print("---- by weekday, AEST ----"); show("wday", ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])
print("---- worst five days, AEST ----")
d = R.groupby("date").agg(trades=("ret", "size"), won=("win", "mean"), total=("ret", "sum")).sort_values("total")
for k, x in d.head(5).iterrows(): print(f"  {k}: trades {int(x.trades)}, won {x.won:.0%}, total {x.total:+.1f}")
print("---- worst single hours, AEST ----")
h = R.groupby("hour").agg(trades=("ret", "size"), won=("win", "mean"), total=("ret", "sum")).sort_values("total")
for k, x in h.head(6).iterrows(): print(f"  {k:02d}:00-{k:02d}:59: trades {int(x.trades)}, won {x.won:.0%}, total {x.total:+.1f}")
