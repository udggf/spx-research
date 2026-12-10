# PREREG F1-RP: re-pricing a random 30 of the 118 older dip-call trades from the raw quotes, with separately written code

**Status:** plan, committed before the run. Claude (A-line session), 2 Dec 2026, about 23:35 AEST by the server clock. Read-only on the 0DTE session's quote stores (`~/mm/conf_v1/c30/quotes`, `c47/quotes`). No quote is bought. No model.
**Owner:** "Go" (to the offer: nobody outside the 0DTE session has checked the option prices in the 2013-2015 and 2016-2022 files).

## What is checked
The 118 priced signal rows of `c30/cycle30_sessions_v1.csv` (84) and `c47/cycle47_sessions_v1.csv` (34), column `r1601`. **30 are drawn at random** (seed 20261202, without replacement, from the 118 in date order).
For each, my own code, written from the rule as the log states it and without reading the 0DTE session's script:
1. Open the signal day's quote file; take the quotes stamped 16:01 New York.
2. Expiry = the earliest listed expiry after the signal day among those quotes.
3. Strike = the one where the call and the put are closest in price at that minute (mid prices), among strikes that have both.
4. Entry = that call's ask at 16:01. Exit = the same contract's bid at 15:55 New York in the next session's file; no bid = 0.
5. Return = (exit bid minus entry ask minus $1.40 a contract) over the entry ask.

## How it is compared
- **Level 1, fully independent:** my strike, my prices, against the file's `r1601`.
- **Level 2, their strike:** where my strike differs from `r1601_K`, the same pricing on their strike, so a difference in strike choice is not mistaken for a difference in prices. Entry ask against `r1601_prem`, exit bid against `r1601_exit_bid`.
- A trade MATCHES at level 2 if the return is within 0.5 of a percentage point.
- **PRICES CONFIRMED** if at least 28 of the 30 match at level 2 and the average difference is within 1 point either way. Otherwise every mismatch is listed with both sets of numbers, and the 0DTE session is asked before anything is concluded.
- Also reported: how often my strike equals theirs, and the mean return of the 30 under my fully independent pricing beside theirs.

## What it cannot show
That the signal days themselves are right (the rule that picks them), or that quotes after the close could really be traded at the size needed. It checks the arithmetic from stored quotes to returns.

## RESULT (2 Dec 2026, about 23:45 AEST by the server clock): PRICES CONFIRMED, 30 of 30 exact
Script `f1rp_reprice_train2_v1.py`, numbers `f1rp_results_v1.json` (train2). The 0DTE session's script was not read; its stores were read only.
- **30 drawn at random from the 118:** 22 from 2016 to Apr 2022 and 8 from 2013-2015, spread over every year from 2013 to 2022.
- **Level 1, fully independent (my strike, my prices): my code picks the same strike in 30 of 30 and gives the same return in 30 of 30. The largest difference is 0.00 of a point.** Mean return of the 30: +31.93% by my pricing, +31.93% in the file.
- **Level 2** was therefore the same comparison: 30 of 30 MATCH; mean difference 0.000.
- The exit quote at 15:55 was found in the file of the next session for 29 of the 30; for the other 1 there was no quote for that contract at that minute and the bid was counted as zero, as the rule says, and the file agrees.
- Expiry of the 30 trades: 1 to 7 calendar days after the signal day (1 day for 10 of them, 2 to 5 days for 15, 6 or 7 days for 5).
- **What this confirms:** the step from stored quotes to returns in the two older files is right: expiry, strike, entry ask, exit bid, commission.
- **What it does not confirm:** the signal days themselves, and whether quotes one minute after the close could be traded at the size needed.

## Addendum, done after the result and labelled as an extension (about 23:55 AEST): all 118, not only the 30
After the run the 0DTE session sent the details of its rule that a plain reading would miss (entry at the first of 16:01 to 16:03 with a valid pair; exit at the first quote of 15:55 to 15:58; both windows three hours earlier on early-close days; Saturday-dated monthly expiries). I then ran my same code on every one of the 118 trades.
- **116 of 118 identical** to the file with my plain reading (same strike, same return, largest difference 0.00).
- **The other 2 are the two special cases it had described, and both match exactly once handled by hand:** 24 Dec 2018, an early-close day (entry 13:01: strike 235, ask 2.33, exit bid 9.00, +285.67%); 16 Aug 2013, where the nearest symbol is a Saturday-dated monthly that stopped trading that day, so the next expiry is the following week (strike 166, ask 1.18, exit bid 0.55, -54.58%).
- **So 118 of 118 older trades are confirmed from the raw quotes.**

## Addendum 2 (2 Dec 2026, about 23:25 AEST by the server clock): the signal days re-derived from daily prices. 182 of 182
Owner: "Sure all approved". Script `f1sd_signal_days_train2_v1.py`, numbers `f1sd_results_v1.json` (train2).
- The dip-buy v2.0 rule as written in `PREREG_2026-11-26_forward-paper-v20_v1.md` (2-day RSI sum under 35; fear = VIX at 30 or more; the v1.2 dip conditions on the 200-day average and the 20 / 60 / 120 / 250-day averages; deep = below the lower band or a fall of 1.5 times the usual; ordinary = the rest), coded separately on SPY daily prices from 1993, dividends and the VIX close.
- **Every signal day and every trigger letter matches the trade files:** 2013-2015 35 of 35; 2016 to Apr 2022 84 of 84; May 2022 to Nov 2026 63 of 63. No day only in mine, none only in theirs, no letter different.
- **Disclosure:** while locating the data files I saw the tracker's signal function, so this is a replication with separately written code and my own RSI, not a blind one.
- **With this the chain is checked end to end by someone other than its author:** daily prices to signal days (this), signal days and quotes to returns (118 older trades here; the 2022-2026 file by Antigravity), returns to period and pooled figures (F1-RA).
- **What no check can remove:** the rule was shaped on data that includes most of these years, and the newest stretch is where the option form was found.
