"""PREREG_2026-12-08_crypto-1m5m-card-own-trades_v1.md: the frozen 1m/5m reversal card as its own trade source (C3 / C3b / C4) at the recorded asks,
16 Nov - 4 Dec 2026, four coins. Votes from crypto_1m5m_scorecard_v1.build; points fixed from that run."""
import datetime as dt
import json
import numpy as np
import pandas as pd
exec(open("crypto_1m5m_scorecard_v2.py").read().split("BUILD = span")[0])   # noqa: S102  build, span, VOTES
PTS = np.array([0.0, 0.1, -0.1, 0.0, 0.0, -0.1, 0.1]); T_ = 0.10   # v2 points (label fixed)
fee7 = lambda p: 0.07 * p * (1 - p)  # noqa: E731

A = pd.concat([pd.DataFrame(json.load(open("books_oldrule_rich_v1.json"))),
               pd.read_parquet("realask_solxrp_rows_v2.parquet")], ignore_index=True)[["coin", "t0", "ask_up", "ask_dn", "up_actual"]]
V = span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 15), dt.date(2026, 12, 5))[["coin", "t0"] + VOTES]
W = A.merge(V, on=["coin", "t0"], how="left").dropna(subset=["up_actual"])
W["S"] = W[VOTES].fillna(0).values @ PTS
W["act"] = np.abs(W.S) >= T_ - 1e-9; W["side_up"] = W.S > 0
W["ask"] = np.where(W.side_up, W.ask_up, W.ask_dn); W["won"] = np.where(W.side_up, W.up_actual == 1, W.up_actual == 0).astype(float)
W["pubfee"] = np.where(W.coin == "BTC", 0.05, 0.01) * W.ask * (1 - W.ask)
W["ret"] = W.won / (W.ask + fee7(W.ask)) - 1; W["ret_pub"] = W.won / (W.ask + W.pubfee) - 1
TR = pd.DataFrame(json.load(open("exit_paths_v1.json")))[["coin", "t0"]].assign(model=1)
W = W.merge(TR, on=["coin", "t0"], how="left"); W["model"] = W.model.fillna(0).astype(bool)
print(f"windows {len(W)}; card acts on {W.act.mean():.1%}; of those, ask present and <= 0.60: {(W.act & W.ask.notna() & (W.ask <= 0.60)).sum()}")
print(f"card's own hit rate on these windows (actual result, all acts): {W.won[W.act].mean():.1%} ({W.act.sum()})")
days = np.arange(W.t0.min() // 86400, W.t0.max() // 86400 + 1); WEEKS = [0, 1795305600, 1795910400, 2e9]


def read(nm, m, col="ret"):
    x = W[m]; r = x[col]; per_win = x.groupby("t0")[col].sum()
    t = per_win.mean() / per_win.std() * np.sqrt(len(per_win)) if len(per_win) > 1 else np.nan
    d = r.groupby(x.t0 // 86400).sum().reindex(days, fill_value=0.0); sh = d.mean() / d.std() * np.sqrt(365)
    wk = r.groupby(pd.cut(x.t0, WEEKS, labels=False)).sum().round(1).tolist()
    print(f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {r.mean():+.1%} a trade, total {r.sum():+.1f}, "
          f"t (by window) {t:.2f}, Sharpe {sh:.1f}, weeks {wk}")
    return r, len(x), r.mean(), t, wk


base = W.act & W.ask.notna() & (W.ask <= 0.60)
read("C3", base); r3b, n, mu, t, wk = read("C3b", base & ~W.model); read("C3b at the published fee", base & ~W.model, "ret_pub"); read("C4", base & (W.ask <= 0.50))
for c in ("BTC", "ETH", "SOL", "XRP"): read(f"  C3b {c}", base & ~W.model & (W.coin == c))
# HOLD + C3b together (HOLD from the 574 trades); keep the windows table, the loader below rebinds W
Wc = W
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, HOLD
d0 = pd.Series(HOLD, index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)  # noqa: F821
d1 = d0 + Wc[base & ~Wc.model].ret.groupby(Wc[base & ~Wc.model].t0 // 86400).sum().reindex(days, fill_value=0.0)
sh0, sh1 = d0.mean() / d0.std() * np.sqrt(365), d1.mean() / d1.std() * np.sqrt(365)
print(f"HOLD alone Sharpe {sh0:.1f} total {d0.sum():+.1f}; HOLD + C3b Sharpe {sh1:.1f} total {d1.sum():+.1f}")
ok = n >= 100 and mu >= 0.04 and t >= 2.0 and sum(w > 0 for w in wk) >= 2 and sh1 >= sh0
print("C3b PASSES" if ok else "C3b does not pass")
