# Crisis-Friday options (24 Nov 2026; written BEFORE any quote below is downloaded or any 1993-2014 SPY move is looked at)
**Owner:** "Keep inproving" (after E_WKND2's VIX 20-25 check failed, `PREREG_2026-11-24_E-weekend-tail-options_v1.md` AMENDMENT 1).

## Why
E_WKND2 (12 in-sample nights, 2016-23) leans on about 5 crisis episodes. To learn whether "near-money options held over a crisis
weekend" is a repeatable rule, the test needs many more crisis weekends than E's own signal gives. This widens the night set to EVERY
crisis pre-weekend session and replaces E's minute signal with a daily one that also exists before 2016.

## Nights (fixed)
Every session whose next session is >= 3 calendar days away (weekend or holiday) and whose PRIOR-day VIX close is >= 25.
- 2016-01 .. 2026-11-20: 80 sessions. 12 are E_WKND nights already seen (reported apart); **about 68 are unseen**.
- 1993-02 .. 2014-12: 243 sessions (SPY daily moves only; see part B).

## Rule CF1 (primary; trial ledger +1)
- **Direction:** fade the day's move. The day's open -> 15:59 move (daily close in part B) is down: buy a call; up: buy a put.
- **Instrument:** the listed strike nearest 1% out of the money (within $1, entry ask >= $0.05), first expiry on or after the next session.
- **Fills:** buy at the ask stamped 15:59; sell at the bid stamped 15:59 on the next session; $0.70 a contract a side.
- **Size:** 1% of the account in premium per night.

Reported beside it (not chosen, same nights, same prices): calls only, puts only, both (one call + one put), CF1's placebo (the opposite
side), the at-the-money version of CF1, and the shares version (SPY 15:59 -> next 15:59 in CF1's direction).

## Part A: real prices, 2016-26 (Databento OPRA cbbo-1m, about $0.2 of the owner's $10)
SPY calls and puts from the money to 1.5% out, 15:50 on the night through 16:01 on the next session. Spot at 15:59 from the SPY
1-minute file (`hf_spy_stock_1m.parquet`, to 2026-01-14), later from the daily close.
**Pass (unseen nights only):** CF1 mean return on premium > 0 with a 95% bootstrap interval above zero, >= 3 distinct episodes (calendar
quarters) paying >= 3x, and a positive total without each year's 2 best nights. CF1 must also beat its placebo.

## Part B: long history, 1993-2014 (a model, not a tradable record)
- SPY daily OHLC from Yahoo's free chart API (raw prices).
- Option prices are MODELLED: Black-Scholes with implied vol = k x VIX, and k per side fitted to the part-A real 15:59 asks of the 1%
  out-of-the-money options (the ask already contains the spread). Expiry is the next session's close; the payoff is intrinsic value there.
- Weekly options did not exist for most of 1993-2014; this measures whether the MOVE pays, not whether the trade was available.
- Reported by year and by crisis (1997-98, 2000-03, 2008-09, 2010-11); same pass rule as part A, on modelled returns, read as support only.

## What does NOT change
B, G3, E_WKND and E_WKND2 stay as registered. Any money use stays the owner's decision.

## RESULT (scored once, 24 Nov 2026; outputs in `crisis_friday_out_v1/`)
Data: 79 of 80 nights saved (2026-11-20 needs a live licence, 403), about $0.08 of the owner's $10. 68 unseen nights; CF1 had a usable
1% out-of-the-money quote on 61 of them.

**Part A, unseen nights (real prices), return on premium:**
| Arm | Nights | Mean | Median | 95% interval | Nights >= 3x | Without each year's 2 best | 1% of account | Years positive |
|---|---|---|---|---|---|---|---|---|
| **CF1 (fade the day, 1% out)** | 61 | **-0.57** | -1.00 | -0.84 .. -0.23 | 3 | -41.9 | **-29.7%** | **0/8** |
| Placebo (follow the day) | 66 | +0.01 | -1.00 | -0.43 .. +0.50 | 8 | -26.6 | -0.8% | 3/8 |
| Calls only | 65 | -0.07 | -0.99 | -0.48 .. +0.41 | 6 | -25.9 | -5.5% | 3/8 |
| Puts only | 62 | -0.48 | -1.00 | -0.79 .. -0.08 | 5 | -41.1 | -26.2% | 0/8 |
| Both (call + put) | 61 | -0.36 | -0.92 | -0.59 .. -0.11 | 4 | -24.9 | -20.2% | 0/8 |
| CF1 at the money | 62 | -0.32 | -0.93 | -0.56 .. -0.04 | 2 | -25.8 | -18.2% | 1/8 |
| Shares (CF1's direction) | 64 | -0.00% | | | | | -0.2% | 1/7 |

Seen E nights (12, in-sample, for reference only): CF1 +1.22, 6 nights >= 3x. The unseen nights reverse it.

**PASS part A: FALSE.** The mean is below zero with the whole interval below zero, the total without the best nights is negative, no year
is positive, and CF1 loses to its placebo by 0.50 of the premium a night.

**k fit (IV / VIX at the 15:59 ask, 1% out):** calls 0.62 (middle half 0.54-0.73), puts 0.71 (0.62-0.81); 79 nights each side.

**Part B, 1993-2014 modelled (support only):** CF1 242 nights, mean -0.10 (-0.35 .. +0.20), 34 nights >= 3x, 4/13 years positive;
placebo -0.16; calls -0.04; puts -0.22; at the money -0.07. By crisis: 1997-98 +0.21 (30 nights), 1999-2003 -0.22 (106), 2007-09 -0.06 (69),
2010-14 -0.04 (37). Even priced at the cheaper modelled vol, no arm is positive with its interval above zero.

**Reading:** buying 1%-out options over high-VIX weekends does not pay on unseen nights, in either direction or both. The 72x-style nights
exist (3 of 61 for CF1, 8 of 66 for the placebo) but the weekend decay and the ask paid on the Friday cost more than they bring. The
strong E_WKND / E_WKND2 figures came from the 12 nights the idea was built on. This closes the high-VIX weekend option line; E stays a
shares playbook. Trial ledger: unchanged (+1 already counted for CF1).
