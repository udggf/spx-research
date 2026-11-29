# The owner's reversal rule traded with SPY 0DTE options on real bid / ask quotes, 2016-2023
Written 25 Nov 2026 09:52 AEST (clock-read), BEFORE any result. Owner: "Yes test reversal".
The rule is confidential and stays local (`trading_strategy_v1.txt`, coded as in `layer4_identify_owner_v1.py` / `layer58_owner.py`).

## What was already known (disclosed before running)
- Layer 4 (22 Nov): the rule marks real 15-minute swing tops / bottoms (8 of 8 years), but no better than any bar that closes outside
  the band (z about 0 against "stretched-only" bars).
- Layer 5 + 8 (22 Nov): as a SPY share trade it FAILED (2016-19 about -0.4 to -6.5 bp a trade; 2020-23 +3.4 bp, carried by 2020).
- Layer 5 options (22 Nov): 0DTE ATM options on 2022-23 TRADE prints, exits 5 / 20 / 60 min with fixed targets / stops: FAIL
  (-$3 to +$1.4 a contract, t below 1).
- What is new here: real bid / ask quotes (Databento cbbo-1m) for 8 years, a design / confirmation split, and exits that follow how
  the owner trades (back to the middle band, a fixed 30 minutes, or held to 15:55).

## Data
- Signals: SPY 1-minute panel 2016-2023 (`~/mm/in/spy_1m_2016_2023_panel.parquet`, `context_lib.Panel`, full days only).
- Options: `~/mm/in/opra_0dte/<date>.parquet`, SPY options expiring that day, strikes within the day's range +/- 2, 1-minute bid / ask.
  Only days with a same-day expiry exist (Mon / Wed / Fri from 2016, every day from late 2022).
- A quote stamped T is the book at T; a decision at the close of the minute with index e (0 = 09:30) is at stamp e + 1; orders fill
  at stamp e + 2 (one minute later), as in L5-O.

## Rules (three, fixed now)
Indicators on 15-minute bars (continuous across days): Bollinger (20, 2) on closes, RSI(6) (Wilder), NEW0 mid line
(5-bar exponential average of the close's position in the 21-bar high-low range).
- **R_main** (as coded on 22 Nov): CALL when the 15m close < lower band, RSI(6) < 25, NEW0 mid < 20 and the latest 1-hour RSI(6) < 25;
  PUT when close > upper band, RSI(6) > 80, NEW0 mid > 80 and 1-hour RSI(6) > 80.
- **R_doc** (the document's wording): CALL when close < lower band and RSI(6) < 25 (NEW0 not required: "not always necessary");
  PUT when close > upper band, RSI(6) > 80 and NEW0 mid > 80 (看顶).
- **R_mtf** (the document's 15m + 1h + 4h check): R_main plus the latest completed 4-hour bar's RSI(6) < 25 (call) / > 80 (put).

## Trades
- Decisions at 15-minute bar closes from 09:45 to 15:15; one trade open at a time; only on days with a same-day expiry.
- Contract: same-day expiry, **ATM** (the listed strike nearest SPY at the decision) and **1 ITM** (one dollar in the money).
- Entry at the ASK at stamp e + 2; skipped if the ask is under $0.05 or missing.
- Exits:
  - **E1**: the first later 15-minute close back at the middle band (call: close >= the 20-bar average; put: <=), else 15:55;
  - **E2**: 30 minutes after entry;
  - **E3**: held to the quote stamped 15:55.
  Each exit sells at the BID one minute after the exit decision. If that bid is missing, the next quote up to 5 minutes later is used; otherwise the trade is dropped and counted.
- Cost: bid / ask as quoted plus $0.70 a contract each side.
- Result per trade = (exit bid - entry ask - 0.014) / entry ask (share of premium), plus $ a contract. Also reported: mid to mid
  before costs.

## Reading (fixed now)
**Primary cell:** R_main, ATM, E1, calls and puts together. It PASSES only if all of these hold:
1. mean net return per trade > 0 in BOTH 2016-19 and 2020-23;
2. the day-block bootstrap 95% lower bound over 2016-23 is > 0;
3. at least 6 of 8 years are positive;
4. the mean stays > 0 without each year's 2 best trades.

The other 17 cells (3 rules x 2 strikes x 3 exits) are reported in full. A cell is a LEAD only if it meets all four with a 99.7%
bound (18 cells tried). Calls and puts are also shown apart.

Reference line, descriptive: "stretched only" (15m close outside the band, nothing else), same exits. It shows whether the rule's extra conditions add anything.

**SPX:** the owner trades SPX. No intraday SPX option quotes exist here (the SPX pulls are closing quotes only), so this test is SPY
only. An SPX intraday check would need its own pull (free estimate first).

Even a PASS is on used years: 2024-25 were opened for other candidates, and the next check would be forward paper.

## RESULT (25 Nov 2026 ~10:05 AEST; `reversal_0dte_quotes_v1.py`, run on the laptop with the copied quotes in `rev0_mm\`, output `optB_out_v1\rev0\`): FAIL, no lead
- **Primary (R_main, ATM, back to the middle band):** -30.7% a trade in 2016-19 (81 trades), -6.5% in 2020-23 (149); 1 of 8 years positive; bound -24.0%. FAIL.
- **All 18 cells and the reference line are negative over 2016-23**, from -0.4% (R_mtf ATM E1, 60 trades) to -25.6% a trade. No lead.
- **The loss is not just cost.** Mid to mid before costs is also negative in most cells (R_main ATM E1 -9.6%, R_doc -15.4%).
  The rule adds nothing over a plain band close: R_doc -21.2% against "stretched only" -16.7%.
- **Fixed 30 minutes (E2)** loses least; holding to 15:55 (E3) loses most.
- **Puts lose much more than calls:** R_main ATM E1 puts -31.5% (124), calls +4.3% (106).
- **Descriptive, after the run:** R_main calls are -16.1% in 2016-19 (32) and +13.1% in 2020-23 (74), positive in 2017 and 2020-23.
  This is the same split as the daily dip-buy calls (lose before 2020, win after). R_mtf calls: -34.9% (9) / +32.1% (18). Too few trades, and found after the run: not a lead.
- **Reading:** the owner's rule does find turning points (Layer 4), but as a same-day option trade it loses before and after
  costs, in every exit and strike tried. Fading strength with puts is the worst part.


## PART 2 (filed 2026-11-25 10:07 AEST, clock-read, BEFORE it is run; owner "Sure" to: calls only, only in an uptrend)
**Reason, written now:**
- Part 1's losses came mostly from puts (fading strength in a rising market).
- The daily dip-buy works only above the 200-day average, so the same condition is applied to the intraday bottom signal.
- **Disclosure:** Part 1 already showed that calls did better than puts (R_main calls +4.3% a trade, 2016-19 -16.1%, 2020-23 +13.1%), so this part is not blind to that. The uptrend condition itself comes from the daily dip-buy, not from Part 1.

**Change from Part 1:**
- CALL signals only.
- Only on days when SPY's dividend-adjusted daily close was above its 200-day simple average at the PREVIOUS close (known before the open; daily data `optB_out_v1\stitched_daily_now.csv`, the same series as the dip-buy).
- Everything else as Part 1: the three rules, ATM / 1 ITM, exits E1 / E2 / E3, the costs, the reference line "stretched only" (calls, uptrend).

**Reading:** as Part 1.
- Primary = R_main, ATM, E1. All four tests, with the 95% bound.
- Other cells are a LEAD only with the 99.7% bound. 36 cells have now been tried on these quotes (Part 1 + Part 2).
- Also reported: the same calls on days BELOW the 200-day average, to show whether the filter is what makes the difference.

### PART 2 RESULT (25 Nov 2026 ~10:20 AEST; `reversal_0dte_quotes_v2.py` -> `optB_out_v1\rev0_p2_up\`, `rev0_p2_down\`): FAIL, no lead
- **Primary (R_main, ATM, E1, calls, uptrend days):** -19.0% a trade in 2016-19 (28), +16.3% in 2020-23 (47); all +3.2%; 4 of 8
  years positive; -25.3% without each year's 2 best; bound -13.4%. FAIL.
- **Uptrend days, every cell:** R_doc -9% to -20% a trade, the reference line -8% to -26%. R_mtf has only 14-16 trades. No lead.
- **Below-200-day days (the opposite of the reason given):** R_main calls do better, +7% to +12% a trade (30-37 trades). 27-32 of those trades are in 2020-23, and every cell is negative without each year's 2 best. Not a lead.
- **Reading:**
  - The uptrend filter does not rescue the intraday reversal calls.
  - The 2016-19 loss / 2020-23 gain split remains in every subset; it is the period, not the trend filter, that decides the sign.
  - 36 cells tried on these quotes, none passed. The reversal rule as a same-day option trade is closed.
