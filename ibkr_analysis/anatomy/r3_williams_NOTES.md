# Round 3, group WILLIAMS: coding notes (r3_williams.py)

Source: Larry Williams, *Long-Term Secrets to Short-Term Trading* (1999), as given in `SETUPS_EXTRACT_2026-11-26.md` lines 923-1749.
Plan: `PREREG_2026-11-26_specialist-book-r3_v1.md`. Coded 26 Nov 2026 with trade counts only: no P&L, mean, hit rate or t was computed or seen.

**Result: 24 of 29 ids coded (31 setup names in `build`), 5 skipped.**

## Conventions used by every setup

- **Dollar stops:** the book's own point value, $250 a point (the printouts' "P. Value $2.500"; the big S&P contract was cut to $250 in
  Nov 1997), index level 1,000. A $X stop is X / 250 points = X / 250,000 of price, applied as a fraction of the entry price:
  $1,500 = 0.60%, $1,750 = 0.70%, $2,000 = 0.80%, $2,500 = 1.00%, $3,000 = 1.20%, $3,250 = 1.30%, $3,500 = 1.40%.
  **Change:** the first coding used $500 a point (half these widths), as the original brief said. The coordinator corrected the brief
  to $250 a point before any scoring; every dollar amount in `r3_williams.py` goes through `usd()`, so all stops changed together. No
  P&L of any kind was seen before or after the change.
- **Fills:** MOO = O[i,0], with the protective stop checked from bar 0. MOC = C[i,389]. Stop entries use `F.first_hit` (the level, or the
  open of a minute that gapped through it). Protective stops fill at the level, or at the open of a minute (including a day's first bar)
  that gapped through it.
- **"First profitable open" (bailout):** the first dO[k] with k > entry day that is beyond the entry price (strictly). There is no
  maximum hold, because the extract gives none. The stop or the bailout always ends the trade. A position still open at the end of
  the data is dropped.
- **One position at a time per setup** [inferred: the book tests single-contract systems]. A new signal is ignored while that setup's
  trade is open. One exception is WILLIAMS-09 (see below). An entry may happen at the same open at which the previous trade bailed out.
- **No tick offsets.** Stop entries are placed at the level itself ("at or above", H >= level), as F.first_hit does [inferred:
  the extract gives no tick offset].
- **Same-minute ties:** when two levels are hit in the same minute, the one nearer that minute's open is taken as hit first.
- **"Yesterday" or "Friday"** means the previous full session in the frame (`i-1`). "Monday" means `F.wd == 0`. A Tuesday after a
  Monday holiday is not counted as Monday [inferred: plainest reading].
- **Booking:** every trade is booked on its entry day, net of `F.COST` (a stop-and-reverse pays the cost on each leg).

## Table

| id | status | name in build | rule as coded, conversions, [inferred] choices | trades 2016-19 / 2020-23 / 2024-25 |
|---|---|---|---|---|
| WILLIAMS-01 | coded | WILLIAMS-01 swing-point trend change SAR | Ch. 9 trigger (one of the two triggers the extract lists; Ch. 1's bar-break trigger not coded). Daily swing points: inside bars (H<=prev H and L>=prev L, prev = the preceding bar [inferred]) excluded. A swing high is a non-inside bar with H strictly above the neighbouring non-inside bars, confirmed when the next non-inside bar closes. Always in: buy stop at the latest confirmed swing high, sell stop at the latest swing low, both resting all day; the stop is the opposing swing point (= the reversal); no $ stop (none given). [inferred] A swing level the market had already crossed when the position was taken is stale until a new swing point replaces it. Without this, crossed levels flipped the position every minute (fixed as a bug). | 112 / 110 / 37 |
| WILLIAMS-02 | coded | WILLIAMS-02 Monday lower open buy | Monday with O < previous C: buy MOO, $3,000 stop = 1.20%, exit Monday close C[i,389]. Only the primary Fig. 3.9 exit is coded (the extract lists 5 exits; one variant). | 79 / 87 / 28 |
| WILLIAMS-03 | coded | WILLIAMS-03 always-in O+-50% range SAR | Table 4.3 open anchor: buy stop O + 0.50 * R(t-1), sell stop O - 0.50 * R(t-1), R = H-L of yesterday; always in, stop and reverse, no stop; levels rest all day and can reverse more than once a day. The close and H/L anchor variants are not coded. | 466 / 501 / 239 |
| WILLIAMS-04 | coded (2 variants) | WILLIAMS-04 TDW vol breakout 50/50 ; ... 40/200 | Long only Mon-Wed at O + kb * R(t-1); short only Thu/Fri at O - ks * R(t-1); (kb, ks) = (0.5, 0.5) Fig. 4.18 and (0.4, 2.0) Fig. 4.19. Stop $1,500 = 0.60% [inferred: p. 67 "same as the bond test", $1,500 picked over 50% of range]. Bailout exit. Exit and reverse on an opposite-day signal (an open long is reversed by a Thu/Fri sell stop). | 390 / 405 / 179 ; 294 / 311 / 145 |
| WILLIAMS-05 | coded | WILLIAMS-05 3-day swing vol breakout | SV = max(H[t-4] - L[t-1], H[t-2] - L[t-4]) with t-1 = yesterday; buy stop O + 0.80 SV, sell stop O - 1.20 SV; $1,750 stop = 0.70%; bailout; exit and reverse. [inferred] No order when SV <= 0 (no abs()). | 105 / 93 / 33 |
| WILLIAMS-06 | skipped | - | Its core is the T-Bond filter (data we lack). The no-bond base version is WILLIAMS-05 (coded); the TDW combo is defined only with the bond filter. | - |
| WILLIAMS-07 | coded (2 variants) | WILLIAMS-07 Monday open-to-close ; WILLIAMS-07 Monday 3-day hold | Buy Monday MOO, no stop; exit Monday close, or close of entry + 3 trading days (dC[i+3]) [inferred: "3 trading days after entry"]. The Thu/Fri short observation is not coded. | 186 / 184 / 87 (both) |
| WILLIAMS-08 | coded | WILLIAMS-08 Monday O+5% Fri range | Monday buy stop at O + 0.05 * R(previous session) (5%, the extract's reading); $3,000 stop = 1.20% [inferred from Fig. 6.2]; exit Monday close C[i,389]. | 175 / 178 / 81 |
| WILLIAMS-09 | coded | WILLIAMS-09 TDM 6-8/19-22 3-day hold | Buy MOO on TDM 6, 7, 8, 19, 20, 21, 22; exit close of entry + 3. Stop [inferred: p. 88 para 5]: none on the entry day, $2,000 = 0.80% after (chosen over para 1's $2,500). [inferred] Each TDM is simulated on its own, as Table 6.6 tests them, so trades of neighbouring TDMs overlap. | 271 / 275 / 124 |
| WILLIAMS-10 | coded (2 variants) | WILLIAMS-10 after 1 down close ; ... after 3 down closes | C[t] < C[t-1] (or three consecutive lower closes); buy MOO t+1; $3,250 stop = 1.30%; exit close of t+2 = entry + 1 [inferred: the extract's trade-count reading, same as WILLIAMS-11]. Down close = close to close. Buy-every-day baseline not coded. | 324 / 351 / 145 ; 60 / 71 / 27 |
| WILLIAMS-11 | coded (2 variants) | WILLIAMS-11 30d up 9d pullback ; ... Monday | C[t] > C[t-30] and C[t] < C[t-9]; buy MOO t+1; exit close of entry + 1; $3,250 stop [inferred from p. 94]; Monday-entry variant. | 98 / 106 / 54 ; 30 / 29 / 19 |
| WILLIAMS-12 | coded (2 variants) | WILLIAMS-12 outside down day lower open ; ... ex-Thu | Outside day (H > prev H, L < prev L) closing below the previous low; next open below that close: buy MOO; $2,000 stop = 0.80%; bailout. Variant: no Thursday entries. | 8 / 21 / 2 ; 6 / 15 / 2 |
| WILLIAMS-13 | coded | WILLIAMS-13 Tuesday 3 up closes sell Wed | Tuesday is the third consecutive up close (at least 3, as written) and closes above Monday's high: short the next session's open [inferred: MOO], $2,000 stop, bailout. | 20 / 22 / 9 |
| WILLIAMS-14 | coded | WILLIAMS-14 smash day reversal | Daily bars. Close below the previous low: buy stop at that day's high, next session only. Close above the previous high: sell stop at that day's low, next session only. A gap beyond the level fills at the open [inferred]. Stop $2,000 = 0.80% [inferred: the stop of every other Ch. 7 S&P pattern, inside the p. 224 $1,750-2,500 range]; bailout exit [inferred: Ch. 11]. No trend qualifier (not defined). | 164 / 196 / 77 |
| WILLIAMS-15 | coded | WILLIAMS-15 hidden smash day | Buy setup: up close with (C-L)/(H-L) <= 0.25 (the optional C < O "strongest" filter not used); buy stop at its high next session only. Sell setup: down close, (C-L)/(H-L) >= 0.75 and C > O; sell stop at its low next session only. Stop $2,000 [inferred], bailout [inferred]. | 26 / 24 / 6 |
| WILLIAMS-16 | coded | WILLIAMS-16 specialists trap | Mechanical box and trend [inferred; the book gives no numbers]. Breakout bar t closes above max H[t-10..t-1] (box at most 10 bars). None of the 5 bars before t closed above its own prior-10-day high (box at least 5 bars). Up trend: C[t-6] > C[t-36] (Williams' 30-day comparison from p. 95, measured before the box). Sell stop at min(L[t], C[t-1]) on t+1..t+3 (one fill per setup). The buy trap is the mirror image (close below the 10-day low, down trend, buy stop at max(H[t], C[t-1]), 1-3 bar window [inferred by symmetry]). Stop $2,000 [inferred], bailout [inferred]. | 13 / 15 / 4 |
| WILLIAMS-17 | coded | WILLIAMS-17 Oops TDW | Buy on Mon/Tue/Fri when O < previous L: buy stop at the previous L, day t only. Sell on Thursday when O > previous H: sell stop at the previous H. $2,000 stop = 0.80%; bailout. Both sides in one setup. | 92 / 92 / 49 |
| WILLIAMS-18 | coded | WILLIAMS-18 Oops 9d MA filter | Buy on Tue/Wed/Fri with SMA9(t-1) < SMA9(t-2) and O < previous L; sell on Wed with SMA9(t-1) > SMA9(t-2) and O > previous H; entries at the previous L / H; $2,000 stop; bailout (Fig. 7.34 bars). The rolling 1-day SMA9 slope is the extract's reading. | 49 / 39 / 17 |
| WILLIAMS-19 | coded | WILLIAMS-19 Oops after TDM 17 | TDM >= 18 and O < previous L: buy stop at the previous L; $2,000 stop [inferred]; bailout [inferred]. TDM 1-5 of the next month not included (the extract gives that only for bonds). | 13 / 13 / 8 |
| WILLIAMS-20 | skipped | - | The T-Bond 15-day filter is part of its core and the extract defines no no-bond version. | - |
| WILLIAMS-21 | coded | WILLIAMS-21 intraday GSV fade | Limit buy at O - 1.80 * mean(O-L, 4 prior days), stop O - 2.25 * that mean. Limit sell at O + 1.80 * mean(H-O, 4 prior days), stop O + 2.25 * that mean. Orders rest from the open to 15:54 (j <= 384). Exit 15:55 (F.run default) [inferred: the extract gives no exit; the brief's intraday default]. [inferred] The two sides are independent (both can fill on one day). | 402 / 419 / 187 |
| WILLIAMS-22 | skipped | - | The Friday T-Bond uptrend filter is part of its core; no no-bond version is defined. | - |
| WILLIAMS-23 | coded | WILLIAMS-23 3-bar MA 15m swing trend | 15-minute RTH bars (the recommended default), one continuous series across days [inferred]. Trend from 15-minute swing points (same definition as 01): up when price trades above the latest confirmed swing high, down below the latest swing low. A level already crossed at the previous trend change is stale until replaced [inferred, same bug fix as 01]. Up trend and flat: limit buy at the 3-bar mean of lows of the last 3 COMPLETED bars [inferred: the extract's lagged reading], skipped if that is at or below the latest swing low (p. 138 guard). Target: limit at the 3-bar mean of highs, active from the next bar [inferred]. Stop: a trade below the latest swing low (the trend reversal), no $ stop (none given). Short is the mirror image. At most one entry per bar [inferred]; repeated re-entries; flat at 15:55 [inferred]. The 18-rally-bar cancel rule is not used. | 5876 / 5916 / 2741 |
| WILLIAMS-24 | skipped | - | Needs intraday 30-minute T-Bill/T-Bond prices to build the Will-Spread (core, data we lack). | - |
| WILLIAMS-25 | coded (2 variants) | WILLIAMS-25 TDM1 buy ; ... target months | Buy MOO on TDM 1; no stop on the entry day, $1,500 = 0.60% stop from the next session; bailout. Variant: skip January, February and October. The bond-filtered variant is not coded (data we lack). | 48 / 48 / 22 ; 36 / 36 / 16 |
| WILLIAMS-26 | coded (2 variants) | WILLIAMS-26 3rd-last TDM 6-session hold ; ... TDM1 to TDM4 close | The extract names two specifications. Prose: buy MOO on the third-to-last trading day (`tdm_left == 2`), $1,500 stop = 0.60%, exit close of the 6th session counting the entry day as session 1 (entry + 5) [inferred]. Chart: buy MOO on TDM 1, no stop, exit close of TDM 4 (entry + 3). | 48 / 48 / 22 (both) |
| WILLIAMS-27 | skipped | - | The entry signal is a T-Bond 14-day channel breakout (core, data we lack). | - |
| WILLIAMS-28 | coded | WILLIAMS-28 close top 35% 5-day hold | (C-L)/(H-L) >= 0.65 (the caption reading): buy MOC C[i,389]; exit close of entry + 5 (the first printed hold of 5/10/15/20/25; one variant). $3,500 stop = 1.40% [inferred: Truth 2 on the next page; the amount is missing here], checked from the next session. | 178 / 203 / 81 |
| WILLIAMS-29 | coded | WILLIAMS-29 1-day high breakout 13-day hold | X = 1 (the first printed lookback of 1/5/10/15/20; one variant): yesterday's H < the day before's H (shifted setup filter, as written); buy stop at yesterday's H; $3,500 stop = 1.40%; exit close of entry + 13. | 87 / 115 / 39 |

## Checks done (counts and individual trades only)

Counts in the table are after the $250-a-point correction. Wider stops end fewer trades early, so the one-position-at-a-time setups
lose some trades: 04, 05, 09, 10, 11, 14, 17, 18, 28 and 29 changed. Setups with no $ stop, or a $ stop that never binds the count,
did not change.

- Trades per setup per year were printed. All setups trade in every year, except a few years of the rare patterns (12, 15, 16).
- Individual trades were checked against the bars, before and after the correction:
  - WILLIAMS-03 2016-01-05: short at O - 0.5R = 200.18, reversed at the next day's buy level 199.25.
  - WILLIAMS-04 2016-01-06: buy at 198.33 + 0.5 * 1.85 = 199.25; stopped at 198.06 = -0.60% ($1,500).
  - WILLIAMS-17 2016-01-15: Friday open 186.77 below the previous low 187.66; filled at 187.66; stopped at 186.16 = -0.80% ($2,000).
  - WILLIAMS-25 2016-02-01: no stop on the entry day; stopped the next session at 191.37 = -0.60% ($1,500).
  - WILLIAMS-29 2016-01-12: stopped at 191.11 = -1.40% ($3,500).
  - WILLIAMS-10 2016-01-07: stopped at 192.79 = -1.30% ($3,250).
  - WILLIAMS-01 2016-01-13: short at the 2016-01-11 swing low 189.82, confirmed by the 2016-01-12 bar.
  - Exit days: WILLIAMS-09 exits only on entry + 1 to + 3 (no entry-day stop); WILLIAMS-28 holds 5 days or less.
- **Bug found and fixed:** in WILLIAMS-01 and 23, swing levels that had already been crossed made the position flip every minute
  (up to 278 trades a year in 01). The stale-level rule above fixed it. No rule was changed because of trade counts.
