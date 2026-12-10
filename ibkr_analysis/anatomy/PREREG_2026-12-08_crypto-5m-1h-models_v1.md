# PREREG: direction models for the 5-minute and 1-hour markets on the new rule (8 Dec 2026, ~11:00 AEST, Claude) - written before any data is read

**Owner, 8 Dec:** "Yes" (build a model for each horizon the way the 15-minute one was built; record a book for every 5-minute window).

## Data
- Binance 1-second files on train2 (price = (high + low) / 2). Decision 5 s before each window opens; every input uses only seconds before it.
- Label = the new rule by our proxy: average price over the window's last 60 s >= average over its first 60 s (5-minute: seconds 240 - 300 against
  0 - 60; 1-hour: 3540 - 3600 against 0 - 60). The same proxy agreed with 933 of 936 official 15-minute results.
- Fit: BTC + ETH, all of 2025. Check (never fitted): BTC + ETH, Jan - Oct 2026. Not used: 2021 - 2022 (reserved), 2024 (sealed), Nov - Dec 2026.

## Inputs (fixed now)
- Log returns over the last 1, 5, 15, 60 and 240 minutes; 60-minute realised volatility (1-minute returns); last-5-minute against last-60-minute
  volume; the 60-minute range over the volatility; the seven 1m / 5m card votes; UTC hour; weekday. Returns are also given divided by the 60-minute
  volatility.

## Model (fixed now)
- XGBoost, depth 3, 300 trees, learning rate 0.05, subsample 0.8, one model per horizon, BTC and ETH together, no tuning on the check months.

## Reading
- Check months: log loss against always-the-base-rate, AUC, calibration by tenths, and hit rate where the model's side chance is at least 0.55 / 0.58.
- WORTH THE REAL-ASK READ only if, on the check months: log loss below the base rate's, AND where side chance >= 0.55 the hit rate is at least 55%
  on at least 300 windows (5-minute) / 100 windows (1-hour).
- Real-ask read, if worth it (rule fixed now, the 15-minute one): buy the side when chance >= ask + fee + 0.03 and ask <= 0.60; fee rate 0.05 BTC,
  0.01 others (published); hold to the actual result. 1-hour: the hourly recorder's decision-time books for every BTC / ETH hour since 25 Nov.
  5-minute: the new recorder's books (from 8 Dec 10:50), read once at least 7 days have built up. Pass there: at least 50 trades, mean at least
  +4% a trade, t at least 1.5.

## Expected, written first
- 5-minute: the window is short and the two 60-second averages overlap little of it; expect AUC 0.52 - 0.55, check hit rate near 54% where it acts.
- 1-hour: drift over an hour is still small against noise; AUC 0.51 - 0.53.
- Chance the 5-minute model is worth the real-ask read ~35%; the 1-hour ~20%.

## RESULT (8 Dec 2026, ~11:20 AEST): 5-MINUTE WORTH THE REAL-ASK READ; 1-HOUR NO
`crypto_5m_1h_models_v1.py` (train2; output `research/m5h_models_v1.out`; models saved as m5h_model_5m_v1.json / m5h_model_1h_v1.json, frozen now).
- 5-minute (fit 210,240 windows, check 30,332): check log loss 0.69181 against the base rate's 0.69316; AUC 0.528. Side chance >= 0.55: 1,828
  windows (6.0%), right 55.7%; >= 0.58: 374, right 59.1%. Calibration close but a little over-confident at the top (said 0.564, got 0.548; said 0.615,
  got 0.569). **Meets the bar (log loss below base; 55.7% on 1,828 >= 300).**
- 1-hour (fit 17,520, check 2,524): log loss 0.69936, WORSE than the base rate's 0.69326; AUC 0.501; side chance >= 0.55 right 50.8%. No direction
  information on unseen months. Not worth the real-ask read; nothing to read the hourly books with.
- Against what was written first: 5-minute as expected (AUC 0.528 in the 0.52 - 0.55 written); 1-hour at the bottom of what was written (0.501).
- **Next (fixed above):** the 5-minute model, frozen as saved, is read at the real asks once the new recorder (`ct-book5m1h`, from 8 Dec 10:50 AEST)
  has 7 days of books: on or after 15 Dec 11:00 AEST. Bar: at least 50 trades, mean at least +4% a trade, t at least 1.5. The over-confidence
  at the top means the 3c margin matters; the rule is not changed for it.

## ERRATUM AND RERUN (8 Dec 2026, ~16:40 AEST): the label above was wrong; corrected 5-minute model is much stronger
The RESULT above built the start average from the 60 s AFTER the open. Chainlink's twap60 at t0 is the mean of the 60 s BEFORE it (checked on 5 Dec:
0.38 bp against 9.3 bp). Refit with that fix only, everything else unchanged: `crypto_5m_1h_models_v2.py` (models m5h_model_5m_v2.json sha256 45df074a...,
m5h_model_1h_v2.json). The v1 result above stands as the record of the wrong-label run.
- 5-minute v2 (check months, never fitted): log loss 0.68445 against base 0.69314; AUC 0.574; side chance >= 0.55 on 41.6% of windows, right 59.1%;
  >= 0.58 on 20.9%, right 61.3%; calibration close at every tenth (said 0.571 got 0.579; said 0.630 got 0.651). WORTH THE REAL-ASK READ.
- 1-hour v2: log loss 0.69996 against base 0.69334 (worse); AUC 0.503. No; the 60 s before the open is a small part of an hour.
- The 15 Dec real-ask read on every 5-minute window uses the v2 model (frozen as saved), same rule and bar.

## EARLY LOOK (9 Dec 2026, 08:00 AEST, owner "Start now"; written before any number) - NOT COUNTED, the 15 Dec read is unchanged
- Data: the new recorder's 5-minute books (VPS data/book5m1h/books_20261208.jsonl, FIRST row per t0 / coin, horizon 5m; book ~3.9 s before the
  open) for BTC / ETH / SOL / XRP, 8 Dec 10:55 - 9 Dec ~08:00 AEST, settled on the recorded official outcomes (outcomes.jsonl).
- Inputs: build() from crypto_5m_1h_models_v2.py unchanged, on train2 1-second files to 7 Dec plus 8 Dec 1-second klines fetched from Binance's
  public klines API into a separate folder (early5m/; the daily-fetch folders are not touched). Model m5h_model_5m_v2.json as frozen.
- Rule as written above: buy the model's side when side chance >= ask + fee + 0.03 and 0 < ask <= 0.60; fee = rate x ask x (1 - ask), rate 0.05 BTC,
  0.01 others; hold to the official result; return = won / (ask + fee) - 1. Reported: all four coins together, then each coin, and BTC + ETH (the
  fitted coins).
- Purpose: an early sign only (~250 windows a coin). Whatever it shows, nothing changes in the rule, the bar or the 15 Dec read date, and nothing goes
  live on it.

**15 Dec read, added 9 Dec ~08:23 AEST:** besides v2 on every window, read v3-5m (m5_m3inputs_v3_v1.json), M3-5m (m5_m3alone_v1.json) and BLEND-5m
(log-odds mean of v2 and M3-5m) on windows from 9 Dec 08:00 AEST on, same rule and bar; inputs built as in crypto_5m_m3inputs_v1.py (windows(), with
the other coin). See PREREG_2026-12-09_crypto-5m-why-it-failed-and-m3-inputs_v1.md. Also N2 (m5_native_N2_v1.json; inputs from
crypto_5m_native_v1.py native_span() + windows()), see PREREG_2026-12-09_crypto-5m-native-inputs-bigger-trees_v1.md.

**15 Dec read - FINAL RULES (owner 9 Dec ~08:55 AEST: "Adopt all", main model N2; after the independent review). These replace the lines above where
they differ. Written before any forward book is opened.**
1. Windows: every four-coin 5-minute window opening from 9 Dec 08:40 AEST (first open after the last freeze, N2 at 08:37) to the read time.
2. Inputs: build from at least one day before the first scored window (8 Dec start), so no rolling input is empty on the first day.
3. Books: the first row per window / coin with its book time between t0 - 5 s and t0; skip the window if the recorded size at the best ask on the
   model's side does not cover a $3 stake.
4. Rule unchanged: side chance >= ask + fee + 0.03, ask <= 0.60, fee 0.05 BTC / 0.01 others, hold to the official result.
5. t: per-window sum of returns across coins, then 10,000 draws of hour blocks; t = mean a trade / bootstrap standard error.
6. MAIN MODEL N2 (m5_native_N2_v1.json). PASS: 50+ trades, mean >= +4% a trade, t >= 1.5. The others (v2, v3-5m, M3-5m, BLEND-5m) count only with
   t >= 2.0 and the same 50+ / +4%; otherwise "candidate only".
7. Information test, every model, every book window from rule 1 (no price rule): logistic regression of the official result on the model's log-odds,
   with the market's log-odds (mid of the Up ask and 1 - Down ask) as a fixed offset; window-clustered standard errors. "Knows more than the price"
   only if the coefficient is positive at one-sided p <= 0.025.
8. Report each coin, and BTC + ETH against SOL + XRP.
9. A PASS is not a pilot: it earns ONE second forward week (16 - 22 Dec) for that single model under the same rules; the pilot is decided after it.

### EARLY LOOK RESULT (9 Dec 2026, ~08:05 AEST): NO PROFIT on the first night (not counted)
`crypto_5m_early_look_v1.py` (train2; output early5m/early_look_v1.out). 1,016 book windows, 1,004 with an official result.
- Model right on all windows 53.6%; where side chance >= 0.55, 54.8% (438) - below the 59.1% of the Jan - Feb check.
- Rule trades, all four coins: 224, won 47.8%, mean ask 0.484, **-1.4% a trade**, total -3.2 stakes, t -0.20 (Up 127 / Down 97).
  BTC 52: +5.1%; ETH 52: -0.9%; SOL 53: +1.7%; XRP 67: -9.4%. BTC + ETH: 104, +2.1%, t 0.21.
- By AEST hours: 00-06 -18.5% (61); 06-12 +46.1% (33); 12-18 -4.9% (69); 18-24 -6.2% (61).
- Reading: at asks near 0.48 the trade needs about 49% wins after fees; it won 47.8%. Where the model and the book disagree by 3c+, the book has been
  right slightly more often. One night is noise (t -0.20); the 15 Dec read on 7 days stands unchanged.
- Two script fixes before the result line printed (httpx -> urllib; D.take -> D["take"]); no rule touched.

## ERRATUM 2 (8 Dec 2026, ~19:15 AEST, from the independent review of M3): the "check months Jan - Oct 2026" were 1 Jan - 26 Feb 2026 only
No 1-second files exist on train2 for Mar - Oct 2026 and the builder skipped missing months silently, so every "check" figure in this file comes from
about 53 days (Jan - Feb 2026), with a 9-month gap to the trading period. The figures stand for those days; they are a smaller check than stated.

## INTERIM PEEK (9 Dec 2026, 14:54 AEST, owner "wanted to see how 5m doing today") - DECIDES NOTHING, the 15 Dec read and its rules are unchanged
Same code as crypto_5m_read_1215_v1.py with the date lock removed (scratch copy, separate folder peek1209). 72 windows 08:40-14:35 AEST, 288 coin-windows.
N2: 17 trades, won 58.8%, +18.4% a trade, +3.1 stakes, t 0.88. v2: 61, 42.6%, -7.6%. v3-5m: 29, 44.8%, -7.4%. M3-5m: 31, 45.2%, -6.4%.
BLEND-5m: 22, 50.0%, +7.0%. Information test: none yet (N2 z 1.42, p 0.078). Too few trades for anything; nothing changes.

## INTERIM PEEK 2 (10 Dec 2026, ~10:55 AEST, owner "check 5m how did it go last night") - DECIDES NOTHING, the 15 Dec read and its rules are unchanged
Same code as crypto_5m_read_1215_v1.py with the date lock removed and trades saved (train2 peek1210_read_v1.py, folder peek1210). 312 windows
9 Dec 08:40 - 10 Dec 10:35 AEST, 1,248 coin-windows.
- N2: 114 trades, won 60.5%, +19.9% a trade, +22.7 stakes, t 2.16 (would clear its bar if read now; it is not read now).
  9 Dec day 08:40-18:00: 40, won 47.5%, -2.4%. Night 18:00-08:00: 56, won 67.9%, +32.5%. 10 Dec 08:00-10:35: 18, won 66.7%, +30.6%.
  BTC + ETH 56, +3.4% (t 0.29); SOL + XRP 58, +35.9% (t 2.84).
- v2 250, +9.1%, t 1.42. v3-5m 154, +15.4%, t 1.87. M3-5m 148, +17.9%, t 1.89. BLEND-5m 114, +21.8%, t 2.63.
- Information test: none at p <= 0.025 (N2 p 0.049). One good night after a flat day; 26 hours is not 7 days. Nothing changes.
