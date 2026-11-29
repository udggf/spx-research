# PREREG 2026-11-29: method bot MB1 - the owner's written process as rules, numbers searched for money on the A100 (v1)

Filed 2026-11-29 16:40 AEST (Python zoneinfo clock), before any MB1 code was run. Owner: "give it how I do it and let it learn, apply it,
it might be better than me in application of those methods"; "agree, but use A100 where possible". Copying his clicks failed on later days
(TP2). MB1 does not copy him: it applies his process (`OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md`, clarifications 1-11) and is judged
only on market outcomes. Market candles only; nothing of his goes to Colab.

## Honest status of the data
Every SPY day 2016-2026 has been used by earlier research (the Nov 2025 - Jul 2026 file was opened on 24 Nov for playbooks B / E). MB1's
numbers have never been fitted on any period, but the TEST period is not pristine. A pass there is strong evidence, not proof.

## Splits (by date)
- FIND: 2017-01-03 .. 2021-12-31 (2016 is EMA / band warm-up).
- CONFIRM: 2022-01-03 .. 2024-12-31.
- TEST: 2025-01-02 .. last day. Opened once, for the single rule chosen on FIND + CONFIRM.

## The rules (his process; every number in [] is searched)
Decision minutes 10:00-15:00, every minute.
- **Bands:** position = (close - 20-bar middle) / (2 sd), on each timeframe's finished bars. 4h / D use the forming bar so far.
- **Reversal (long; short is the mirror):** all of
  1. the higher frames are stretched: at least [k = 1, 2, 3] of 15m / 1h / 4h / D have position <= -[th1 = 0.6, 0.8, 1.0], OR (when
     [new0 = off, 1h, 4h]) NEW0 is in a pit on that frame (short, mid and long all < 15);
  2. the short frames are turning: the 1m close is above its middle line and was below it within the last [n = 3, 5, 10] 1m bars;
  3. a solid confirming candle: the last 1m candle is up, with body / range >= [beta = 0.5, 0.6, 0.7] and body >= [gamma = 1.0, 1.5] x the
     median body of the 20 before;
  4. lower lows have stopped ([L = off, 5, 10]): the lowest low of the last L 1m bars is above the lowest low of the L before;
  5. support holds ([lvl = off, on]): price is above the nearest significant 15m swing low (yesterday + today, 11-bar pivot with a >= 40% tail
     or tested twice within 0.25 ATR).
- **Pullback in a trend (long; short is the mirror):** the daily position is > 0 and the daily EMA stack is >= +2 (8 / 20 / 60 / 120 / 250);
  the 5m position was <= -[th3 = 0.5, 0.8] within the last 12 5m bars; plus rules 2-3 above.
- **Setups used:** [setup = reversal, pullback, both].
- **Waits:**
  - chasing: no long if the 1m or 5m position is >= [th2 = 0.8, 1.0, off];
  - gap: on a day whose open gapped more than [g = 0.5%, 1.0%, off], no entry before 10:30;
  - all stretched: no long if 15m, 1h, 4h and D are all >= +0.8 (clarification 1).
- **Exit:** [exit = E2-60 (5m middle line lost for 2 closes or a 1h rejection, cap 60), REV-60 / REV-120 / REV-close (1m closes back below
  its middle line twice in a row, or the 1h candle turns down after making a high above the previous hour's high; cap 60 / 120 / 15:55)].
- **Episodes:** a trade starts only on the first minute of a run of signal minutes. It is measured as SPY's move from the close of t-1 to
  the close before the exit minute, signed by side.
- **Grid:** 3^9 x 2^3 x 4 = 629,856 rule sets.

## Choosing and judging
1. **FIND:** keep rule sets with >= 150 trades. Rank by the day-clustered t of the mean move; the top 50 go to CONFIRM.
2. **CONFIRM:** a rule passes if
   - mean > 0;
   - day-clustered t >= 2;
   - it beats random timing in >= 95% of 2,000 draws (same number of trades on each day at random minutes 10:00-15:00, same side, same exit);
   - and it survives Holm across the 50.
   The passer with the highest CONFIRM t is the one rule.
3. **TEST, once:**
   - pass = mean > 0, day-clustered t >= 1.65, and above random timing in >= 95%;
   - **money check:** the same trades priced with real SPY 0DTE / 1DTE ATM options where the laptop has quotes (Databento, Nov 2025 -
     Oct 2026): ask in, bid out, NaN bid = $0.
   - MB1 is "better than him at applying his method" only if it passes TEST AND the option check is positive. His own real entries over the
     same months are shown beside it, on SPY move, from the laptop only.
4. If nothing passes CONFIRM, MB1 stops there and TEST stays closed.

## RESULT (2026-11-29 ~16:50 AEST; Colab L4 (no A100 free); results in colab_kit/method_bot_mb1/results/mb1_find_confirm.csv)
- **0 of the top 50 passed CONFIRM, so under the registered rule MB1 stops and TEST stays closed.** The binding condition was Holm: the best
  CONFIRM p was 0.0068, against a first Holm step of 0.05 / 50 = 0.001.
- What the search found is one consistent family, his REVERSAL setup:
  - higher frames stretched: at least 3 of 15m / 1h / 4h / D at or below the lower band (th1 1.0, k 3);
  - 1m reclaims its middle line within 3 bars;
  - a solid candle (body >= 50% of range, >= the median body);
  - lower lows stopped over 5 bars;
  - E2 exit.
- Best member: FIND 2017-21 +0.071% a trade (272 trades, t 2.39); CONFIRM 2022-24 +0.074% (135 trades, t 2.47); above random timing in
  100% of 2,000 draws (random mean -0.020%).
- The same size of effect appears in both periods. Many of the 50 are duplicates: the gap and pullback-dip numbers do not change a
  reversal rule, so the real number of distinct tests is nearer 15-20.
