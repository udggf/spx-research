# Round 3, Fisher (*The Logical Trader*): coding notes for `r3_fisher.py`

Plan: `PREREG_2026-11-26_specialist-book-r3_v1.md`. Source: `SETUPS_EXTRACT_2026-11-26.md` lines 91-922 (FISHER-ACD-01 .. 33).
Written 2026-11-26. Only trade counts were looked at while coding. No P&L, mean, hit rate or Sharpe was computed or seen.

**Summary:** 27 of the 33 ids are coded as 29 named setups (FISHER-ACD-28 and FISHER-ACD-30 each have two variants that the
extract names). 6 ids are skipped.

## Shared conversions and conventions (all setups)

| Item | Book (S&P 500 futures, Table A.5) | Coded for SPY |
|---|---|---|
| Opening range (OR) | 15 minutes, 09:30-09:45 | minute bars j 0..14 |
| A value | 2.00 index points | 2.00 / 1,200 = **0.1667 % of today's open** |
| C value | 1.50 index points | 1.50 / 1,200 = **0.125 % of today's open** |
| 1 tick | 0.25 point | 0.25 / 1,200 = **0.0208 % of price** (the same as round 2's TK = 0.0002) |
| 10 handles (FISHER-ACD-31) | 10 points | 10 / 1,200 = **0.833 %** |
| Time confirmation, half the OR | 7.5 minutes | **8 consecutive 1-minute closes** at or beyond the level, all after the OR [inferred: consecutive, not cumulative; 7.5 rounded up]. Entry at the close of the 8th minute |
| Time stops 1x / 2x OR | 15 / 30 minutes | the close 15 / 30 minutes after entry |

For SPY the S&P futures convention is used (15-minute OR, C = 0.75 A), not the stock convention (20-minute OR, C = A).

Rules applied in every setup:

- **Only one Point A a day.** The first A to confirm counts. A Point C is looked for only after the day's A.
- **Failed A or C level** [inferred]: price comes within 1 tick of the level, or trades through it, and the confirmation does not
  complete. The "snap-back" is the first minute that closes back on the near side of the level, and the trade enters at that close.
  A failed A must come before any confirmed A that day.
- **Point B** = the opposite OR edge. **Point D** = 1 tick beyond the far OR edge.
- **Stop wording.** "Exit if price trades below X" is coded as a stop at X − 1 tick. "Stop at X" is coded as a stop at X.
- **Time stop "not moved in the expected direction"** [inferred]: the close at the time-stop minute is not beyond the entry price
  in the trade's direction. The trade exits at that close.
- **Fills and exits follow the framework:**
  - a stop fills at its level, or at the minute's open if price gapped through it;
  - stops are checked before targets;
  - intraday trades exit at 15:55 (j = 385);
  - multi-day trades are booked on their entry day;
  - a trade still open on the last data day (2025-10-31) exits at that day's close.
- **One trade a day per setup** [inferred]: the first event of the day.
- **Early-close days.** Days that directly follow an early-close session are skipped by every setup that uses prior-day levels or
  gaps. The framework removes early-close sessions, so the previous day in the data is not the real prior session there. This
  affects the pivot-range setups (06-09, 11, 13-17) and 23, 27, 28 and 31. It is data hygiene, not a rule choice.

## Setup table

Trade counts per period: **2016-19 / 2020-23 / 2024-25**.

| ID | Status | Setup name in `build` | Rule as coded; [inferred] choices | Trades |
|---|---|---|---|---|
| 01 | coded | FISHER-ACD-01 Point A ORB (15m OR, A 0.167%, Point B stop) | Long on a confirmed A-up, short on a confirmed A-down; entry at the confirmation close. Stop at Point B (OR low − 1 tick for a long). Time stop 1x OR = 15 min (the extract gives 1x as the main rule; 2x appears elsewhere). Exit 15:55 | 736 / 866 / 392 |
| 02 | coded | FISHER-ACD-02 Point C reversal (C 0.125%, Point D stop) | After a confirmed A-up, short on a confirmed C-down (OR low − C); long mirrored. Stop at Point D. [inferred] time stop 1x OR (the book says 1x to 2x). Exit 15:55 | 69 / 120 / 41 |
| 03 | coded | FISHER-ACD-03 failed Point A rubber band | No confirmed A yet; a failed A-up leads to a short at the snap-back close (long mirrored). Stop at the failed A level. Time stop 2x OR = 30 min. [inferred] once price has traded beyond the far OR edge, exit on a close back inside the OR. Exit 15:55 | 822 / 888 / 402 |
| 04 | coded | FISHER-ACD-04 Point A pullback bounce | After a confirmed A, the pullback starts at the first close back through the A level. The trade is cancelled if Point B (OR edge − 1 tick) is hit first. [inferred] the bounce is the first close above the high of the bar that made the pullback low (mirrored for shorts), and it is the entry. Stop at Point B. Exit 15:55. First pullback only | 572 / 642 / 290 |
| 05 | coded | FISHER-ACD-05 failed Point C fade | After a confirmed A-up, a failed C-down leads to a long at the snap-back close (mirrored). Stop at the C level. Time stop 1x OR = 15 min (p. 33). Exit 15:55 | 86 / 176 / 66 |
| 06 | coded | FISHER-ACD-06 daily pivot range bounce | Pivot range (PR) from yesterday's high, low and close (formula p. 37). For a long: yesterday closed above PR and today opened above PR. [inferred] "near" = touches PR high. Entry at the first close back above PR high, if PR low − 1 tick was not traded before entry. Stop at PR low − 1 tick. Exit when price sits inside PR more than 3x OR (more than 45 consecutive closes). Exit 15:55. Short mirrored | 274 / 244 / 119 |
| 07 | coded | FISHER-ACD-07 daily pivot range breakout | A close beyond one side of PR, then a trade 1 tick beyond the other side, enters a stop order there. Stop 1 tick beyond the opposite PR edge. The setup is dead for the day once price has sat inside PR more than 45 minutes. After entry, the same 45-minute rule is an exit. Exit 15:55. First break of the day only | 311 / 356 / 165 |
| 08 | coded | FISHER-ACD-08 narrow pivot range + Point A | The setup is a filter, not standalone. [inferred] it is paired with the Point A trade (FISHER-ACD-01, the first listed pairing). [inferred] narrow = PR width ≤ 6 % of yesterday's range (the book's example is 5.6 %). The "normal prior range" condition is not applied (no number given) | 133 / 110 / 55 |
| 09 | coded | FISHER-ACD-09 pivot on gap day retest fade | Gap day t: opens below PR low and its high stays below PR low (gap-up mirrored). On the first later day that trades into the zone: short with a limit at PR low if that day opened below it. [inferred] the zone dies at its first touch (no trade if that day opens inside or beyond the zone) and is kept at most 20 trading days. [inferred] stop at the far zone edge + 1 tick. Exit 15:55 | 170 / 180 / 80 |
| 10 | coded | FISHER-ACD-10 3-day rolling pivot breakout, RPR trail | 3-day rolling pivot range (RPR) from the last 3 days' high, low and the last close (Table A.12 formula). Buy stop at RPR high + 1 tick, sell stop at RPR low − 1 tick; the first fill wins. The stop trails at the opposite RPR edge ± 1 tick, recomputed each day and checked from the open; the "RPR catches up to price" exit is this same stop. [inferred] no stop-and-reverse; flat until the next day. Multi-day | 375 / 362 / 167 |
| 11 | coded | FISHER-ACD-11 plus/minus day 30 days back, OR aligned | Plus day = OR entirely below PR and close above PR; minus day mirrored. Signal when day i − 30 was a plus day and today's OR is below today's PR (long), or the minus mirror (short). [inferred, extract's own standalone reading] enter at 09:45, no stop, exit 15:55. "Volatile session" filter not applied (no number) | 30 / 39 / 29 |
| 12 | coded | FISHER-ACD-12 half-year 2-week pivot breakout | Table A.11 form, the only one with numbers for SPY: A-up = 2-week high + daily A, A-down = 2-week low − A (A = 0.167 % of the window's close). Stop 1 tick beyond the opposite 2-week PR edge. Exit at the last close of June / December (2025 H2: 2025-10-31, data end). [inferred] window = first trading day through the Friday of the following week; one trade a half-year. The Ch. 2 form with a long-term A value is not codeable (no S&P value given) | 8 / 8 / 4 |
| 13 | coded | FISHER-ACD-13 good Point A through the pivot | Confirmed A and a trade through the far PR edge; entry at the confirmation close if it is already beyond PR, else a stop 1 tick beyond PR. [inferred] "PR near / beyond A" = part of PR lies beyond the OR edge on the A side. Skipped if price sat inside PR more than 45 minutes before entry. Stop 1 tick beyond the opposite PR edge. [inferred] time stop 1x OR. PR 45-minute exit. Exit 15:55 | 210 / 235 / 118 |
| 14 | coded | FISHER-ACD-14 failed Point A within the pivot | Failed A whose level lies inside PR. [inferred] "within, adjacent to, just beyond" taken as inside PR. Fade at the snap-back close. Stop at the far PR edge + 1 tick (the p. 65 summary rule). [inferred] time stop 2x OR, as FISHER-ACD-03. Exit 15:55 | 86 / 116 / 53 |
| 15 | coded | FISHER-ACD-15 Point C through the pivot | For a long: OR entirely below PR, a confirmed A-down, then a confirmed C-up and a trade above PR high (entry as 13). Stop at PR low − 1 tick. Exit 15:55. Short mirrored. Condition 3 ("C within or adjacent to PR") is not applied separately (unquantified) | 11 / 23 / 13 |
| 16 | coded | FISHER-ACD-16 late-day Point C pivot, overnight carry | As 15, but [inferred] "late" = entry at or after 15:00. The PR stop is held to the 16:00 close. Carried to the next day's open only if not stopped and the close is beyond both C and PR; otherwise exits at the 16:00 close | 4 / 6 / 4 |
| 17 | coded | FISHER-ACD-17 pivot first-hour high/low | A confirmed by 10:30. For a long: PR low ≤ first-hour low ≤ PR high, and the 10:30 close is within 15 % of the first-hour high (short mirrored). Entry at the 10:30 close. Stop at the A level. Time stop 2x OR = 30 min. Exit 15:55 | 10 / 24 / 3 |
| 18 | skipped | none | The two defining parts have no rule: the "exceptionally high volatility" regime and the "immediate-gratification scalp" exit (no number for either). What remains is FISHER-ACD-05 with a PR-coincidence filter | none |
| 19 | skipped | none | The author states there is no stop. The exit is "take profits quickly" (no number), and the choppy-regime trigger is qualitative | none |
| 20 | coded | FISHER-ACD-20 Macro ACD number line +-9 two days | Daily score from the ACD events and the close against the OR. One consistent reading [inferred where Figs 4.15/4.25/4.26 conflict]: <ul><li>+4: A-down, C-up, no Point D, close above the OR</li><li>+3: A-up and a failed C-down closing inside or above the OR</li><li>+3: a failed A-down, then A-up, closing above the OR</li><li>+2: A-up closing above the OR</li><li>+1: a failed A-down only, closing inside or above the OR; or a failed A-down, then A-up, closing inside the OR</li><li>0: everything else</li><li>negative scores mirrored [inferred: -1 symmetric, closing inside or below the OR]</li></ul>The number line is the 30-day sum. Long at the close of the 2nd consecutive day at ≥ +9, if the line has been ≤ 0 since the last long signal (the "from 0" rule). Exit at the close of the 2nd consecutive day at ≤ 0. [inferred] instant-gratification stop: exit at the 3rd close if it is not above entry. Short mirrored; one position at a time | 18 / 19 / 8 |
| 21 | coded | FISHER-ACD-21 PMA 14/30/50 slope alignment | Pivot price (H + L + C) / 3, simple moving averages (PMAs) of 14, 30 and 50 days. [inferred] slope = 1-day change (Appendix +/- tags). Long at the close of the first day all three slopes are up; exit at the close of the first day they are not. Short mirrored | 54 / 53 / 23 |
| 22 | coded | FISHER-ACD-22 moving average fake-out | Uptrend (all 3 slopes up) and a close above all three PMAs. [inferred] the pullback is a close below PMA 14. Cancelled if a daily low touches PMA 30. [inferred] entry at the close of the first day that closes back above PMA 14. Stop at the pullback low − 1 tick, checked on later days. [inferred, extract lists "PMA slope change"] exit at the close of the first day the slopes do not all agree. Short mirrored | 11 / 8 / 10 |
| 23 | coded | FISHER-ACD-23 island reversal + ACD signal, PMAs confused | Day 2 gaps beyond day 1; day 3 (today) opens back beyond day 2. [inferred] PMAs confused/neutral = the three slopes do not all agree (as of yesterday). Entry at the first ACD sell signal of the day (failed A-up, confirmed A-down, or C-down after A-up; mirrored for buys), if the island is still intact and price is back into day 1's range at entry. Stop at day 2's extreme. [inferred] target = PMA 14 (mean reversion) if it is on the profit side. Exit 15:55. The supporting number-line condition is not applied (optional) | 1 / 6 / 1 |
| 24 | skipped | none | Exit-only rule (8-day momentum flip); it has no entry | none |
| 25 | coded | FISHER-ACD-25 ACD reversal trade | Signal days = days with a confirmed A. A run of exactly two same-direction A days, [inferred] each with at most 2 neutral days (no confirmed A) between. No opposite C on the 2nd day. The next signal day is an opposite A whose level is beyond both earlier A levels. Entry at its confirmation close. Exit at an opposite C on the entry day, else at the confirmation close of a later day's opposite A. Multi-day; no overlapping trades | 29 / 31 / 12 |
| 26 | skipped | none | Discretionary: the support/resistance zone, its width and the retest entry are not defined | none |
| 27 | coded | FISHER-ACD-27 trend reversal trade (walk around the block) | [inferred] "sustained trend + gap to a new high" = open above the prior 63-day high (the book's 3-month example); mirrored for lows. Then: a confirmed A against the gap; [inferred] a failed C = a new intraday extreme or within 1 tick of C; a retrace to the middle of the OR (stop-type fill), with C not confirmed before entry. Stop at the C level. Target = new intraday low − 1 tick (or high + 1 tick). Time stop 2x OR = 30 min. Exit 15:55 | 1 / 2 / 0 |
| 28 | coded (2 variants named in the extract) | FISHER-ACD-28 MAH post-holiday, combined TRT form; FISHER-ACD-28 MAH post-holiday, pure gap-into-prior-range | First session after an NYSE holiday (a skipped weekday that is not an early-close removal). Open beyond yesterday's range and beyond the 63-day extreme [inferred, as 27]. Entry when price trades back to yesterday's high (short; long mirrored); combined form only after the 27 sequence (A against the gap + failed C). [inferred] stops: combined = C level; pure = session extreme so far + 1 tick. [inferred] multi-day hold: after day 1 the 3-day RPR trail of FISHER-ACD-10 ("manage via RPR") | combined: 0 / 0 / 0; pure: 1 / 2 / 1 |
| 29 | coded | FISHER-ACD-29 sushi roll 10-minute bars | Intraday 10-minute version (the daily version has no exit). Rolling windows on every bar: the prior 5 bars, then the latest 5. Bearish when the window first trades above the prior high and later below the prior low (minute order; same minute skipped), and the 5th bar closes below the prior low; bullish mirrored. Optional reversal entry at that bar's close. [inferred] stop = the outside window's opposite extreme; first roll of the day. Exit 15:55 | 551 / 590 / 278 |
| 30 | coded (2 variants named in the extract) | FISHER-ACD-30 outside reversal week; FISHER-ACD-30 outside reversal month | Calendar Monday-Friday weeks (holiday weeks count) or calendar months. Bearish: the bar trades above the prior high first, then below the prior low (order resolved by day, then minute; same minute skipped), and closes below the prior low; bullish mirrored. Entry at the period's last close. [inferred] stop = the period's opposite extreme, checked on later days. [inferred] exit at the close of the next opposite signal. No time exit (none given) | week: 12 / 13 / 7; month: 3 / 4 / 0 |
| 31 | coded (core) | FISHER-ACD-31 market misses the overnight ES call | ES 09:15 against ES 16:00 the day before: a rise of ≥ 0.833 % (10 handles), and the implied SPY price (yesterday's close × (1 + ES move)) is above the 9-day high. [inferred] the open misses the call when SPY's opening gain ≤ 60 % of the ES move (the book's ≥ 40 % shortfall). [inferred] "immediately sells off" = a sell stop 1 tick below the open, filled within the OR. [inferred] stop = the implied 09:15 call price. Target = yesterday's close. Exit 15:55. Mirrored for drops. The 09:15-09:30 news filter is not applied (no news data) | 0 / 1 / 0 |
| 32 | skipped | none | Needs the Daily Sentiment Index (data we lack); it is the core signal | none |
| 33 | skipped | none | Needs classified news and the pre-open expected call (data we lack); they are the core signal | none |

## Points worth knowing before the run

- **Converted A and C are small for SPY 2016-25.** Point A confirms on about 80 % of days (FISHER-ACD-01) and a failed A comes
  first on most days (FISHER-ACD-03). These counts follow from the 0.167 % conversion; Fisher's own A values used a proprietary
  volatility formula that he did not publish.
- **Setups with too few trades to read** (most likely fail the t-test on count alone):
  - FISHER-ACD-31 (1 trade). The funnel: 79 days had an ES move of ≥ 0.83 % into a 9-day extreme, but SPY's open missed the ES
    09:15 level by ≥ 40 % on only 1 of them. Since 2016, ES trades through 09:15-09:30 without a break, so the 2001 Globex-to-pit gap
    the setup relied on no longer exists.
  - FISHER-ACD-27 (3 trades).
  - FISHER-ACD-28 (combined 0, pure 4).
  - FISHER-ACD-23 (8 trades).
  - FISHER-ACD-30 month (7 trades).
  - FISHER-ACD-12 (20 trades).
- **Long holds.** FISHER-ACD-30 (week and month) has no time exit in the book, so a trade can hold for months. Each one is one
  multi-month result booked on its entry day.
- **Checks done (prices and minutes only):**
  - 8-close confirmation on 2016-06-16.
  - Point A, Point C, failed A, failed C and PR entries and exits against the minute bars on 12 sample days.
  - Overnight carry exit at the next open (FISHER-ACD-16, 2024-02-21).
  - NYSE holiday list for 2019 and 2023 (correct).
  - One island-reversal trade, made by a removed early-close session (2024-12-24), led to the early-close hygiene rule above.
