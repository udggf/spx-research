# Outside research reply (owner pasted 7 Dec 2026 ~23:55 AEST): predictors of an index ETF's next 60 minutes - claims and our status

The prompt did not describe our strategy. The reply's full text is in the session transcript; this file keeps the claims and what we have on each.
Its framing: at 60 minutes direction is barely predictable (R2 0.1-0.8%), size is (25-45%); what survives is forced flow, not information.

| # | Claim | Our status (7 Dec) | Data on train2 |
|---|---|---|---|
| 1 | Day's move to 15:00 continues 15:00-16:00 (forced end-of-day hedging) | Related forms failed (close drift FAIL final, playbook H); this exact form at the hourly slots NOT tested; our last slot is 14:35-15:35 | SPY 1m: yes |
| 2 | Size of the next hour from de-seasonalised realised variance + VIX1D + event dummy | NOT tested; size, not direction: use = which option / when to skip | SPY 1m, VIX1D daily: yes |
| 3 | Same clock hour on the previous 1-3 days predicts today's same hour (repeat institutional schedules) | NOT tested | yes |
| 4 | Dealer gamma sign switches the last hour's move between continuing and reversing | GEX direction FAIL earlier (moomoo GEX); as a switch on the last hour NOT tested | partial (GEX history) |
| 5 | A sharp 30-min move on heavy volume reverses, only when VIX is high and no news | NOT tested hourly (VIX split of the card failed, a different question) | yes |
| 6 | Drift before big scheduled releases only when short-dated implied vol built up | NOT tested; 5-10 cases a quarter | VIX1D / VIX9D daily: yes |
| 7 | Signed option flow over the last 30 min | NOT tested hourly | `options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet` |
| 8 | Bond move not yet answered by stocks; relief after 13:00 auctions | TLT last hour: nothing (tonight, `hov`); auction-day form NOT tested | TLT 1m: yes; auction calendar: no |
| 9 | Cap-weight vs equal-weight divergence | No RSP bars; nearest = biggest-7 lead, LEAN 2.78 tonight | no RSP |

Said dead by the reply: futures-cash lead-lag, raw order-flow imbalance, VPIN, plain RSI / MACD / Bollinger rules, TICK, unconditional pre-FOMC drift.
Note: our card's votes are of the "plain TA" kind the reply calls dead; our own record is thin positive, so the forward record is the judge.

Test order (cheap, data on file, each with its own prereg): 3 same-slot lag; 5 VIX-conditioned reversal; 1 day-move continuation at 14:35; 2 size
forecast (as an option-choice tool). 4, 6, 7, 8 after those. Screening years as the wide screen: 2019-20 and 2022-23 only; 2017-18 and 2024 - 19 Nov
2025 held out.
