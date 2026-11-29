# PREREG 2026-11-28: stop-loss and holding past 60 min on the owner's priced Desk calls (v1)

Filed 2026-11-28 08:50 AEST (Python zoneinfo clock), before any result. Owner: "Sure also another thing does stop loss improve my thing"
(after "Does evidence support holding longer"). Research only. Quotes cut on train2 by date and minute only (no directions, no real trades).

## Data
- His 74 priced Replay Desk Buy / Sell calls (`owner_calls_options\owner_calls_priced_v1.csv`); subset "full-screen" = m069+ (36 calls).
- New cut `owner_calls_options\extract_quotes_v2.parquet`: same files, strikes and rules as `extract_quotes_v1.py`, minutes t-1 .. 16:00 ET.
- Pricing as `price_owner_calls_v1.py`: ATM strike at t+1, buy at the ask at t+1, sell at the bid of the latest quote stamped <= the exit minute.
  Must reproduce his own-hold results in `owner_calls_priced_v1.csv` to < 1e-6 before anything else is read.

## Question 1: does a stop-loss improve his own holds?
Exit = his own chosen hold (5 / 15 / 30 / 60), except sell at the first minute k in 1..hold where the bid return <= -S%.
S in {20, 35, 50}. Same three stops also on fixed 60.
**Lead if:** a stop beats his own holds by >= 3 points a trade on the full-screen 36 AND on all 74, AND its symmetric trim (drop 2 best, 2 worst) also beats his own trim.

## Question 2: does holding past 60 min help?
Fixed holds 60, 90, 120 min and "to 15:55 ET" (capped at 15:55; a hold that would pass 15:55 exits at 15:55). Also "his own hold, but his 60-min calls held to 120 / 15:55".
**Lead if:** a longer hold beats fixed 60 by >= 3 points a trade on the full-screen 36, with its trim also higher, and does not lose on all 74.

## Limits stated now
36 / 74 trades against the 140-200 needed; a "lead" is only a rule to carry into the 80-moment SPX desk or forward paper. No stop or hold length
beyond these 3 + 4 settings will be read for a verdict.

## RESULT (2026-11-28 ~09:10 AEST; `stops_longer_holds_v1.py` -> `.out`, `.csv`; reproduction of his holds 1.4e-14 on 74)
Note: holds of 60 min or less exit at their own minute (as the original pricing, up to 16:00); only holds > 60 are capped at 15:55.
- Stops on his holds (full-screen 36 / all 74): none -> +12.1 / +2.2; -20% -> +9.3 / -1.2; -35% -> +9.8 / +2.8; -50% -> +10.0 / +1.8. **No lead** (all trims lower).
- Past 60 (fixed): 60 -> +9.6 / -1.7; 90 -> +4.3 / -8.0; 120 -> +6.9 / -12.3; to 15:55 -> -18.4 / -26.3. **No lead.**
- His 60-min calls held to 120: +16.8 full-screen but +0.5 on all 74 (vs +2.2): not a lead; to 15:55 worse (+4.0 / -10.5).
Verdict: stop-losses cut his results; holding past about 60 min does not help on his desk calls.

## CORRECTION - NaN-bid fix (28 Nov ~22:15 AEST, bug found by Antigravity: a missing bid now counts as $0; old outputs kept as *.pre_nanfix.out):
Holds to 15:55 worse (fixed -26.3 -> -28.3% all 74; his 60s to 15:55 -10.5 -> -11.7%); every verdict unchanged. Desk pricing (owner_calls_priced_v1) unchanged.
