# PREREG 2026-11-28: copy model v2 with the owner's five clarified rules (v1)

Filed 2026-11-28 00:02 AEST (Python zoneinfo clock), before any result. Owner: "Yes" (add his clarified rules to the bot and re-test). Laptop only.

## The owner's rules (his words, 28 Nov; `OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`, "Owner's clarifications")
1. No entry when every timeframe is overstretched.
2. Sell confirmation at a stretched top: 1m loses its Bollinger middle line and fails to recover it, or the 1h candle flips to a down candle after
   a high (mirror for buys).
3. Oversold breakdown: no short; buy only once the lower lows stop and a bounce shows.
4. Stay in when price breaks an earlier intraday high (resistance; low for sells); otherwise out within 5-30 min.
5. Stay longer when 1m / 5m are stretched in the trade's direction while the daily is low in its band (room).

## Part 1: direction agreement (same 470 examples and 10 day-grouped folds as PREREG_2026-11-27_candle-shape-copy_v1)
New inputs added to the 64 (all known at the decision; 1m / 5m / 1h finished, the current 1h candle so far for the flip):
- `n_up_str` / `n_dn_str`: how many of the 6 timeframes sit near or beyond the upper / lower band (band position > 0.8 / < -0.8);
- `fail_mid_dn` / `fail_mid_up`: within the last 10 one-minute candles, a close crossed below (above) the 1m middle line, a later candle
  reached back to within 0.1 sd of it, and no close has been back above (below) it since;
- `flip_dn_1h` / `flip_up_1h`: the current 1h candle so far is down (up) and the hour's high (low) is the highest (lowest) of the last 20 hours;
- `ll_stopped` / `hh_stopped`: the lowest 1m low of the last 10 minutes is above that of the 10 before (and mirror for highs);
- `brk_hi` / `brk_lo`: the last close vs the session high (low) up to 30 minutes ago, in units of the 1m 20-candle sd.
Model: the v1 logistic (L2 0.2) on 64 + 10 inputs. **Pass: held-out agreement >= 68.8% (v1 63.8% + 5 points).**

## Part 2: his holding-time rule on real options (his own Desk calls, quotes as in PREREG_2026-11-27_owner-calls-real-options_v1)
For each of his priced Buy / Sell calls: the rule hold = 60 min if (rule 5 holds at entry: 1m or 5m band position beyond +-0.8 in the trade's
direction AND daily band position below 0 for a buy / above 0 for a sell) or (rule 4: within the first 30 min a 1m close breaks the session
high before entry, low for a sell); else 30 min. Compared with his own chosen holds and with fixed 30 / 60, ask in / bid out.
**Pass: rule mean > his own chosen-hold mean AND > both fixed holds, and > 0.** (Small sample, ~74 calls: read as a lead either way.)

## RESULT (2026-11-28 ~00:10 AEST; `copy_model_v2_rules.py` -> `.out`, `copy_model_v2_rules_part2.csv`)
Part 1: held-out agreement v1 63.8% -> v2 65.3% (desk 58.2 -> 61.2, moomoo 69.6 -> 69.2, IBKR 51.2 -> 57.0). **FAIL** (bar 68.8%).
The rules do show up in his choices as he described (before his sells vs buys: 1m failed retest of the middle line 11% vs 5%; 1h candle flipping
down after a high 11% vs 5%), but they fire on only ~5-11% of calls, so they barely move the copy.
Part 2 (74 priced Desk calls): his own holds +2.2% | rule -3.4% (60 min on 25 calls: 23 breaks, 3 room) | fixed 30 -3.9% | fixed 60 -1.7%. **FAIL.**

## CORRECTION (28 Nov 2026, found by Antigravity Task 2, confirmed by Claude)
Line 72 of `copy_model_v2_rules.py` used the wrong timeframes for rule 5: it tested 4h / D stretched and 1m on the other side of its middle,
instead of 1m / 5m stretched and D on the other side (SPEC order is 1m, 5m, 15m, 1h, 4h, D). Fixed copy: `copy_model_v2_rules_fixed.py` -> `.out`,
`copy_model_v2_rules_part2_fixed.csv`. With the fix, "room" fires on 8 calls (was 3) but the hold changes on only 4 of 74 calls.
All 74: rule -3.4% (unchanged; his own holds +2.2%). Full-screen 36 (m069+): rule +4.5% (was +1.8%), his own holds +12.1%, fixed 60 +9.6%. Still FAIL.
