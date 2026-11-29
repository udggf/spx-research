# Playbook B on QQQ / IWM / DIA (24 Nov 2026; written BEFORE B is run on any of them)
**Why:** suggested by the L5-O session (as done for G3); the owner said "Keep improving". A robustness check of B, not a new playbook.

**Rule:** B_base v2.1 unchanged (`playbook_B_v1.py`: cumulative RSI(2) of the last two days < 35 and the adjusted close above its
200-day average -> buy at the close; sell at the first close above the 5-day average; $0.009 a share + 1 cent slippage a leg; no stop).
Each fund uses its OWN prices and dividends (Yahoo's free daily chart API, raw OHLC + dividend events, 2015-01 .. latest); VIX as for SPY.

**Periods:** 2016-23 (SPY's design years), 2024-01 .. 2026-07-09 (SPY's two holdouts), 2026-07-10 .. latest (SPY's paper book).
**Parity:** SPY run through the same Yahoo path must give the same 2016-23 trades as the official blotter (differences listed).
**Reading (fixed now):** B is "general dip-buying" if the mean net return per trade is > 0 in BOTH 2016-23 and 2024-26 for at least 2 of
the 3 funds; "SPY-specific" if at most 1. Either way B's SPY status does not change (it passed its own holdouts).
**Trial ledger:** +3 (one per fund).

## RESULT (24 Nov 2026, run once; outputs B_other_etfs_out_v1\)
Parity: SPY through Yahoo gives the same 67 trades 2016-23 as the official blotter (0 differences); 24 in 2024-26 (= lockbox 16 + Massive 8).
Mean net return per trade (trades, win rate):
| Fund | 2016-23 | 2024-26 holdouts | 2026-07-10+ paper |
|---|---|---|---|
| SPY | +0.375% (67, 72%) | +0.769% (24, 75%) | +0.677% (5) |
| QQQ | +0.255% (61, 69%), years 4/8 | +1.026% (26, 81%) | +0.360% (6) |
| IWM | -0.012% (55, 69%), years 3/7 | +0.110% (25, 56%) | +0.328% (5) |
| DIA | +0.534% (71, 80%), years 6/8 | +0.195% (24, 63%) | +0.114% (7) |
**Reading: 2/3 funds positive in both periods -> general dip-buying (large caps).** It does not carry to small caps (IWM about zero).
B's SPY status unchanged. QQQ / DIA are not new playbooks; they could be observation lines in the tracker if wanted.
