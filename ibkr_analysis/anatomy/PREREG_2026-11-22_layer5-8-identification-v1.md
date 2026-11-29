# Layers 5 and 8 re-measured as IDENTIFICATION (written 22 Nov 2026 BEFORE running; owner "go")
Rule: every applicable layer is passed on "does it identify what it claims"; money only at the A100 end.

## Signal sets
- **S1:** owner's reversal rule, 15m (confidential, as layer58_owner.py).
- **S2:** pooled 15m reversal candles that passed Layer 4 identification.
  - Codes: HAM, SS, SE, DCC, PRC, DJS_T, DJS_B, HX_B, CA_B, CA_S, plus Crabel upthrust / spring.
  - DJ_N is excluded: about 2,000 a half, it would swamp the others.
  - Bars where an S1 signal fires are dropped.
- True reversal = a 15m Layer 1 swing pivot on the signal bar or the next 3 (as Layer 4).
- Paths are 1-minute, from the minute after the signal candle closes, same day.

## Items and claims
- **L5-1 confirmation entry.**
  - Confirmed = a later 15m candle (k+1 .. k+3) closes beyond the signal candle's opposite end (below its low for a bearish signal).
  - Claim: confirmed signals are true reversals more often than all signals.
- **L5-2 structural stop at the signal candle's extreme** (high for a short, low for a long).
  - Claim: it is hit (1-minute high / low, within 90 minutes) more often on false signals than on true reversals.
  - [info] Share of true reversals stopped out; the same with the stop 0.5 ATR further out.
- **L8-1 stop exit.**
  - Claim: after a stop-out, price keeps going against the trade. That is, 30 minutes later it is beyond the stop price, on the
    same side.
  - Baseline: every minute 09:31-15:00, the share that moves the same way over the next 30 minutes.
- **L8-2 swing trailing exit** (TRAIL as layer58_owner: the stop follows each new confirmed 15m swing).
  - Claim: when it exits, the move in the trade's favour is over. That is, 60 minutes later (same day) price is not better than at
    the exit.
  - Baseline: every minute, the share that does not move in that direction over 60 minutes.
- **L8-3 Crabel clock (GETAWAY).**
  - Claim: trades not in profit 10 minutes after entry are losers at 90 minutes more often than all trades.
- **[info, no claim]** Time exits T30 / T60 / T90 / close: the share of the 90-minute best price reached by each mark.
  - They are settings for the A100.
- **[info]** Entry price distance from the true extreme (ATR) at the signal close, the next open and the confirmation close.

## PASS (per item and signal set)
- The claimed rate above its comparison in DESIGN 2016-19 and CONFIRM 2020-23;
- two-proportion z >= 2 in each half;
- above it in >= 75% of the years with >= 5 cases;
- >= 30 cases per half.
