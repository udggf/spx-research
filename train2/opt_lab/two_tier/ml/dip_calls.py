"""Owner's question (18 Nov 2026): after 3 (or n) falling days, is buying a call attractive? One-week SPY calls, real bid/ask,
2014-2023 (2024-2025 locked). Buy at the ask at the close of the n-th down day; hold to expiry or one day. $1.04 commission a leg."""
import numpy as np
import pandas as pd
from pathlib import Path

HERE = Path(__file__).parent
D = pd.read_parquet(HERE / "daily2_2014_2023.parquet"); assert D.date.max() < "2024-01-01"
S = D.drop_duplicates("date").set_index("date").S.sort_index(); r = S.pct_change()
down = (r < 0).astype(int); streak = down.groupby((down == 0).cumsum()).cumsum()          # consecutive falling closes, counted at today's close
D["streak"] = D.date.map(streak); D["ret3"] = D.date.map(S.pct_change(3) * 100); D["ret5"] = D.date.map(S.pct_change(5) * 100)
D["up_next"] = D.date.map((S.shift(-1) / S - 1) * 100)


def line(x, label):
    g = x.groupby("date")[["buy_c0_exp", "buy_c-2_exp", "buy_c0_h1", "cost_c0", "up_next"]].mean()
    v = g.buy_c0_exp.dropna(); t = v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 5 else np.nan
    return dict(when=label, days=len(g), call_to_expiry=round(v.mean(), 1), t=round(t, 2), win=round(float((v > 0).mean()), 2), ret_on_cost=round(float((g.buy_c0_exp / g.cost_c0).mean() * 100), 1),
                itm2_to_expiry=round(float(g["buy_c-2_exp"].mean()), 1), call_1day=round(float(g.buy_c0_h1.mean()), 1), spy_next_day_pct=round(float(g.up_next.mean()), 3))


rows = [line(D, "every day")]
for n in (1, 2, 3, 4, 5):
    rows.append(line(D[D.streak == n], f"exactly {n} falling day{'s' if n > 1 else ''}"))
rows.append(line(D[D.streak >= 3], "3 or more falling days"))
rows.append(line(D[D.streak == 0], "after an up day"))
for lo, hi, lab in ((-99, -4, "3-day return below -4%"), (-4, -2, "3-day return -4% to -2%"), (-2, 0, "3-day return -2% to 0"), (0, 2, "3-day return 0 to +2%"), (2, 99, "3-day return above +2%")):
    rows.append(line(D[(D.ret3 > lo) & (D.ret3 <= hi)], lab))
pd.set_option("display.width", 220)
print("AT-THE-MONEY CALL, 1-5 trading days to expiry, dollars per contract after costs (one row per day, averaged over the maturities available):")
print(pd.DataFrame(rows).to_string(index=False))
print("\n'3 or more falling days', by period:")
x = D[D.streak >= 3]
print(pd.DataFrame([line(x[(x.date >= a) & (x.date < b)], f"{a[:4]}-{int(b[:4]) - 1}" if b[5:] == "01-01" else f"{a} on") for a, b in (("2014-01-01", "2017-01-01"), ("2017-01-01", "2020-01-01"), ("2020-01-01", "2022-01-01"), ("2022-01-01", "2024-01-01"), ("2022-05-16", "2024-01-01"))]).to_string(index=False))
print("\n'3 or more falling days', by maturity:")
print(x.groupby("bdte").agg(n=("buy_c0_exp", "size"), to_expiry=("buy_c0_exp", "mean"), cost=("cost_c0", "mean"), win=("buy_c0_exp", lambda v: (v > 0).mean())).round(2).to_string())
v = x.groupby("date").buy_c0_exp.mean().sort_values()
print(f"\n3+ falling days: worst 3 days {v.head(3).round(0).to_dict()}; best 3 {v.tail(3).round(0).to_dict()}; mean without the best 5: {v.iloc[:-5].mean():.1f}")
