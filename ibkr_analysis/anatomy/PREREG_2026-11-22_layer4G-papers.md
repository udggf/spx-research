# Layer 4 G - five new methods from the open-access paper round (written 22 Nov 2026 BEFORE running; owner "sure")
Source details: research\papers\PAPERS_L4_setups.md.
- Data: SPY 1-minute 2016-2023 (Layer 0) and ES futures 1-minute (market_data\hf_gemini\es_futures_1m_pre20251103.parquet).
- Split: DESIGN 2016-2019, CONFIRM 2020-2023, 2024-2025 locked.
- Costs: SPY shares 2 x ($0.0035 + $0.001) per share; ES one tick (0.25 point) round trip.
- Every claim is ONE pre-stated hypothesis. PASS needs:
  - the claimed direction with day-level t >= 2 on DESIGN;
  - the same on CONFIRM with t >= 2;
  - the claimed direction in >= 3 of the 4 CONFIRM years.

## G1 Third-Friday reversal (Baltussen, Terstegge & Whelan)
- On the 3rd Friday of every month: long SPY from Thursday's close to Friday's 09:30 open, then short from the open to Friday's
  close.
- Claim: the combined return (overnight leg minus intraday leg) is higher than the same two legs on all other Thursday-Friday pairs.
- Test: difference of means (expiry minus other), net of costs for two round trips.

## G2 Agreement rule (Baltussen, Da, Lammers & Martens)
- r1 = prior close -> 10:00; r2 = prior close -> 15:30.
- Both up: long 15:30 -> 16:00. Both down: short. Otherwise no trade.
- Claim: mean net result per trade > 0. Also shown: always-long 15:30-16:00 on the same days.

## G3 5-day RSI as a dealer-gamma proxy (Zarattini, Aziz & Barbon)
- The paper's own strategy: Noise Area at 30-minute marks, 1x, net of SPY costs (as Layer 3 test B, rebuilt for 2016-2023).
- Claim: the strategy's daily return falls as the previous day's 5-day RSI rises.
- Test: (mean on days with RSI(t-1) in the bottom third) minus (top third); thirds set on DESIGN. Claim: > 0.

## G4 VIX-at-open and weekday (same paper)
- Same Noise Area daily returns.
- G4a claim: days with VIX at the open in the top third (thirds set on DESIGN) earn more than the bottom third.
- G4b claim: Wednesday-Friday earn more than Monday-Tuesday.

## G5 ES overnight drift (Boyarchenko, Larsen & Whelan)
- Every trading day: long the front ES contract from 02:00 to 03:00 New York time. Front = the contract with the most volume that
  night.
- Claim: mean net return > 0 (net = one tick round trip). The gross mean is also shown.
