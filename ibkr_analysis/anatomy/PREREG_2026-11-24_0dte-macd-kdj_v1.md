# PREREG 2026-11-24: 0DTE MACD (5m) + KDJ (1m) pullback rule, v1

Filed 24 Nov 2026 22:35 AEST (12:35 UTC), before any result. Source: the rule text the owner pasted at 22:3x AEST
("Chart Setup & Parameters ... Time Stop (Crucial for 0DTE)"). It is a 0DTE strategy, kept apart from the daily
dip-buy (memory `spy-reversal-rule-is-0dte`). Research only; nothing is traded.

## Data

- **Underlying:** `D:\0dte\ibkr_analysis\minute_matrix\holdout_work_massive\panel_massive_2025_26.parquet`, SPY 1-minute
  bars 2016-01-04 .. 2026-07-09 (bar START minute `m`, 570 = 9:30 ET), full days only (`context_lib.Panel` rule: last
  bar 959 present and >= 300 bars). The Massive 2025-26 data were opened on 24 Nov (memory `massive-sealed-holdout`);
  no untouched minute history remains, so every period here is "used data". Laptop.
- **Options (stage 2):** `train2:~/mm/in/opra_0dte/<date>.parquet`, Databento OPRA cbbo-1m, SPY contracts expiring that
  day, 1,204 days 2016-01-08 .. 2023-12-29 (Fridays only early on, then M/W/F, then daily from late 2022). Row
  timestamp `ts_recv` = END of the minute. train2.

## Indicators (all computed on completed bars only)

- **KDJ (9,3,3) on 1m:** RSV = (C - LLV(L,9)) / (HHV(H,9) - LLV(L,9)) x 100 (50 when the range is 0); K = SMA(RSV,3,1)
  (exponential, weight 1/3); D = SMA(K,3,1); J = 3K - 2D. Run continuously across days.
- **MACD (12,26,9) on 5m closes:** DIF = EMA12 - EMA26, DEA = EMA9(DIF), HIST = DIF - DEA; continuous across days.
  At a 1m bar the value used is the last 5m bar that has CLOSED by that 1m bar's close.
- **VWAP:** session, typical price (H+L+C)/3 weighted by volume, from 9:30 to the current bar inclusive.
- **Opening range:** high / low of the 9:30-9:44 bars.

## Rule (base V1)

Decision at the close of a 1m bar whose close time is 9:45 .. 11:30 ET (bar start 584 .. 689). One position at a time;
after an exit a new signal may enter.

- **Call:** close > VWAP; 5m DIF > 0 and DEA > 0; min(J) over the 5 bars before this one < 20; J now > J previous;
  K crosses above D (K > D now, K <= D previous bar).
- **Put (mirror):** close < VWAP; 5m DIF < 0 and DEA < 0; max(J) over the previous 5 bars > 80; J now < J previous;
  K crosses below D.
- **Entry price (stage 1):** close of the signal bar. **Stage 2:** the option's ASK at the end of the NEXT minute
  (one minute after the decision; no fill at the decision instant).

**Exits**, checked at each later 1m close, first one wins (stage 1 exits at that close; stage 2 at the option's BID at
the end of the next minute):
1. Target: J > 100 (call) / J < 0 (put).
2. Invalidation: close below the lowest low of the signal bar and its 5 previous bars (call) / above the highest high (put).
3. MACD flip: a newly closed 5m bar's HIST is against the trade (< 0 call, > 0 put) while the previous 5m bar's HIST was not.
4. Time stop: 30 minutes after entry, if the close is not beyond the entry price in the trade's direction.
5. Hard exit 14:30 ET.
6. Stage 2 only: option bid >= 1.25 x entry ask (the +25% option target, the middle of the text's 20-30%), full exit.

## Variants (all pre-listed; each read on its own; none is chosen on these results without saying so)

- V2 strict: J extreme < 0 / > 100 in the setup.
- V3 KDJ on 3m bars instead of 1m (setup over the 5 previous 3m bars; decision at 3m closes).
- V4 MACD filter on 15m instead of 5m.
- V5 fast MACD (6,13,5) on 5m.
- V6 V1 + structure: skip a call whose close is within 0.10% below the opening-range high, skip a put whose close is
  within 0.10% above the opening-range low.

## Controls (stage 1)

- **C-filter:** on each signal day and side, one random bar (seeded, `numpy` seed 20261124) in the same 9:45-11:30
  window where the same VWAP + MACD condition holds but no KDJ trigger fires; same exits. Tests whether the KDJ trigger
  adds anything over the trend filter.
- **C-any:** one random bar on the same day in the window, same side, no conditions; same exits.

## Readings (fixed)

Stage 1 result unit: signed underlying return entry -> exit (%, direction of the trade), before costs.

- **IDENTIFIES** (per variant) if all of: (a) mean signed return above C-filter's in each period P1 2016-2019,
  P2 2020-2023, P3 2024-9 Jul 2026; (b) pooled day-block permutation p < 0.05 (signal vs C-filter, 2,000 shuffles of
  the label within days); (c) still above C-filter after removing the 2 best signal days. Report win rate, trades a
  year and average hold too.
- **Stage 2 runs** for every variant (owner 24 Nov: option tests are gated by money, not by an identification bar), on
  the option quote days only. Contract: 0DTE, call strike = highest listed strike <= spot (ATM / 1 ITM), put strike =
  lowest listed strike >= spot. Cost $0.65 a contract each side. A trade with no quote for the contract at entry is
  skipped (counted); no quote at exit -> the next minute's bid, else the last bid seen (counted).
  **MONEY PASS** if mean return on premium after costs > 0 in both P1 2016-2019 and P2 2020-2023 with >= 30 trades in
  each, and the total stays positive without the 2 best trades. Also shown on a $10k account at 10% of the account per
  trade (memory `spy-option-size-ceiling-50pct`: up to half allowed; 10% is the reporting size here).
- No retuning after these results. Any further idea becomes a new pre-registered part.

## Files

`zdte_macd_kdj_s1_v1.py` (stage 1, laptop) -> `zdte_out_v1\s1_run.log`, `s1_result_v1.json`, `s1_trades_v1.csv`.
`zdte_macd_kdj_s2_v1.py` (stage 2, train2 `~/mm`) -> `zdte_out_v1\s2_run.log`, `s2_result_v1.json`, `s2_trades_v1.csv`.

## RESULT (23:0x AEST 24 Nov; `zdte_out_v1\s1_run.log`, `s2_run.log`, JSON + CSV beside them): NO VERSION MAKES MONEY

**Stage 1 (SPY's own move, 2016 - 9 Jul 2026).**
- **IDENTIFIES by the fixed reading:** V1 base (p 0.038), V3 3m KDJ (p 0.027) and V5 fast MACD (p 0.039).
- **Does not:** V2, V4 and V6.
- **The pass is thin.** Signal trades average -0.008% .. +0.005% of SPY (about 0-2 cents) over a 7-18 minute hold, with 49-62% winners.
- **Why it passes:** they beat C-filter only because random entries under the same MACD + VWAP filter LOSE (-0.006% .. -0.018%). Random same-side entries with no condition (C-any) did better than the signal in every period. The KDJ trigger is better than a random pullback entry, but it adds no move of its own.

**Stage 2 (0DTE SPY options, 2016-2023, 1,204 expiry days; ask in, bid out, one minute after each decision, $0.65 a contract each side).** Every version loses in both periods:
- mean on premium -2.1% .. -5.7% a trade;
- 36-52% winners;
- a $10k account at 10% a trade ends at $452 .. $3,703 per period.

**MONEY PASS: none.** Best was V3 (3m KDJ): -3.2% / -2.1% a trade, median +1.75% in 2020-23.

The C-filter control also loses (-2.9% .. -7.7%), so the trigger is a little better than random timing. It is not enough to pay the spread and time decay on a 7-minute hold with no move behind it.

No retuning (as filed).
