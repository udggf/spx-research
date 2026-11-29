# Pre-registration: a fixed list of different SPY same-day strategies (18 Nov 2026, written before any of them is scored)

Owner, 18 Nov 2026: "we should try different strategy if one don't work, stick to what you recommend"; capital about USD 1,000;
cannot sell options outright, "open to look" (so the selling side appears only as $1-wide defined-risk spreads). Research only.
System B failed on 2022-2024 (`hf_score.log`), so this list is the next step. Nothing goes live.

## Process
1. Every strategy below is scored on 2022-2023 only (the script refuses dates after 2023-12-31). One contract. No tuning, no variants.
2. A strategy is a CANDIDATE only if, on 2022-2023: at least 60 trades; mean dollars per trade above 0 with t >= 2.0; positive in
   2022 and in 2023 separately; still positive without its best 2 trades; and the deepest drawdown of its running one-contract
   total is under $500 (half the owner's $1,000).
3. If there are candidates, ONLY the one with the highest t goes to 2024, once, with its rules frozen (PASS there: mean dollars per
   trade > 0 with bootstrap P < 0.05 and drawdown under $500). Then the 50 discovery nights on real quotes, then forward paper.
4. If there is no candidate, this list is closed; 2024 stays unused.

## Data and fills
Hugging Face SPY 1-minute stock bars and same-day-expiry option trade bars (bar-START stamps; a decision at T uses bars labelled
before T). Half days are skipped. Bought options: trade close of the bar ending at T plus 1 cent in, minus 1 cent out (latest bar
within 2 minutes; none = unpriced). Spreads: each leg 1 cent against us, in and out (exit bar: latest within 10 minutes, else the
leg's last trade after entry, flagged "stale"). $0.65 a contract per leg each way. Strike "ATM" = round(SPY).

## The list (all times ET; "open" = the 09:30 bar's open; one trade a day at most)
- S1 Opening-range breakout 30: range = high/low of 09:30-10:00. First 1-minute close above the high between 10:00 and 13:00: buy
  the ATM call; below the low: buy the ATM put. Hold 60 minutes.
- S2 Opening-range breakout 60: range 09:30-10:30, entries 10:30-13:30, hold 60 minutes.
- S3 Last-half-hour momentum: at 15:30, if SPY at 10:00 was above the previous day's close buy the ATM call, if below buy the ATM
  put; sell at 15:55.
- S4 Afternoon trend: at 14:00, if SPY is at least 0.5% above the open buy the ATM call; at least 0.5% below, the ATM put. Hold 90 minutes.
- S5 Fade a big morning: at 10:30, if SPY is at least 0.6% above the open buy the ATM put; at least 0.6% below, the ATM call. Hold 60 minutes.
- S6 Quiet-morning straddle (information only at this account size): at 10:30, if the 09:30-10:30 range as % of the open is among
  the 5 smallest of the previous 20 days, buy the ATM call and put. Hold 120 minutes.
- S7 Trend credit spread ($1 wide): at 10:30, if SPY is above both the open and the previous close, sell the put at
  round(SPY x 0.995) and buy the put $1 lower; if below both, sell the call at round(SPY x 1.005) and buy the call $1 higher.
  Needs a credit of at least 5 cents after the 1-cent penalties. Close at 15:45.
- S8 Blind iron condor ($1 wide each side): at 10:30 sell both spreads of S7 every day. Close at 15:45.
Reported for each: trades, win rate, mean and median dollars, t, total, without best 2, worst trade, deepest drawdown, by year,
unpriced and stale counts, and for bought options the mean return on cost.
