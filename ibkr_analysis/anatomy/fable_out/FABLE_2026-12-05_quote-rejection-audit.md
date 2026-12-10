[fable] thread qraudit | input 13600 tokens | this call up to about $2.54 | spent $42.41 of $199.00 cap
`FIX BEFORE RUN: (1) feat_SPY merge cannot be certified free of look-ahead; (2) downloader can silently duplicate pages, and the quote cache is keyed by row number; (3) float32 prices break the touch test; (4) levels, half-days and side differ from the text; (5) placebo cannot fail, size gate has no error bar; (6) sealed test is not defined or coded; (7) real run is not one-shot.`

Nothing here was executed; this is from reading the code, and I could not see `wm_lib`, `holdout_2021` or how `feat_SPY.parquet` was built.

## Short answers

1. **Look-ahead:** none found in the code shown. The touch search stops at the first hit, quote and trade inputs stop at t0 + 5 s, 1-minute inputs stop at the bar before the touch minute, and u10 and levels use only earlier bars. The exception is `feat_SPY` (B1).
2. **Definitions:** entry, sign, clipping, u10, folds and purge match the text. Levels, half-days and side do not (B4).
3. **Statistic:** C and the 5-session block bootstrap are right for day-clustered events, conditional on the fitted models. The placebo proves nothing (B5).
4. **Pass rules and sealed plan:** no on both (B5, B6). By the text's own numbers a pass is −2 to −4 cents per option trade, so it is not an edge.
5. **Crash or verdict risk:** B2, B3, B7.

## Blocking

**B1. `qr_features`, `c = g[g["m"] <= m - 1]`.**
- **Wrong:** this is safe only if `m` in `feat_SPY` is the end label of a finished bar and every `b0_*` column uses nothing later. I cannot check either.
- **Case:** if `m` is a bar-start label, a 10:03 touch gets the 10:00–10:05 bar, which holds four minutes of future. If `ed_20` uses today's daily close, it holds the whole day. Either fills the size gate through P and Q alike, and C would not flag it.
- **Fix:** for 300 random events, rebuild the 11 columns from bars cut off at label m−1 and require equality. Assert `0 <= m-1 - c["m"].iloc[-1] < 5`. Print the top-15% mean for sP as a tripwire.

**B2. Downloader.**
- **Page duplication (`alp_lib.get`):** after eight 429s the retry loop falls through with `j` still holding the previous page. That page is appended again and the same token is re-requested.
  - **Case:** times come out duplicated and out of order, so every `searchsorted`, "last quote" and size average is wrong, with no error. There is no limiter in the code (the docstring's 180/min is not implemented), so 429s are likely (I am assuming the free plan's 200/min cap).
  - **Fix:** `for ... else: raise`; a shared limiter at about 3 requests/s; `assert (np.diff(t) >= 0).all()` before saving and in features.
- **Cache identity:** files are `sec/{row}.npz` and existence means done. Features never compare the stored `di, m, side, level` with the event row.
  - **Case:** any fix in B4 renumbers events, and the 904 smoke files then supply other events' quotes.
  - **Fix:** name files `di_m_side` or assert the four fields; wipe `sec/` after any event change.
- **Gate:** require `errors == 0` and `no_file == 0` before the run.

**B3. Touch test on float32 (`astype(np.float32)`; `s*(mid-lv) >= -1e-9`).**
- **Wrong:** float32 spacing near 430 is 3e-5, far above the 1e-9 tolerance.
- **Case:** level 432.515, bid 432.51, ask 432.52 gives a stored mid of 432.514999, so the level is "not reached". t0 slips or the event becomes `no_touch`. The same happens for a locked quote at 432.52.
- **Fix:** `mid = np.round((bp+ap)/2, 4)` and tolerance 1e-6. No re-download is needed.

**B4. Definitions (choose text or code now; the population changes).**
- **Half-days:** `isfinite(c).sum() < 360` already drops whole half-days (210 bars), so the `EARLY` line does nothing. The text says afternoons only.
  - **Case:** if the bar file has prints after 13:00, the reverse happens: events up to 13:00 stay and are scored on a 13:10 bar.
  - **Fix:** say "half-days dropped", or keep m ≤ 751 and require the outcome label ≤ 780.
- **"Not yet passed":** the code means beyond the previous minute's close only. A level broken earlier and re-approached counts again. HOD/LOD is the extreme up to 16 minutes ago, even if exceeded since.
  - **Case:** high of 451.00 at 10:20, older high 450.50. At 10:27 price comes back up to 450.50 and is logged as a "HOD" touch.
  - **Fix:** require `nanmax(h[j-15:j]) < hod` (and `nanmax(h[:j]) < v` for PDH/ORH if first touch of the day was meant), or rewrite the text.
- **Ties:** when HOD = ORH the high is labelled HOD; when LOD = ORL the low is labelled ORL (tuple ordering). `lt` then differs by side for the same situation.
  - **Fix:** an explicit priority, the same on both sides.
- **Side:** the text puts side in P; the code excludes it. Also `s * b0_rsi*` mirrors only if RSI is centred at 0.
  - **Fix:** add `side` to P; if RSI is raw, use `s*(rsi-50)`.
- **Midpoint touch:** this matches the text, but with a 1-cent spread the mid reaches a level only after the offer there is gone.
  - **Case:** touches where the offer holds (the cleanest rejections) go to `no_touch`, and still block that side for 4 minutes.
  - **Fix:** print the `no_touch` share and confirm this is the intended population; otherwise use the first trade at the level.

**B5. Placebo and size gate (`qr_test`).**
- **Placebo:** quotes from another day say nothing about this event, so C(placebo, P) sits at or below zero and p > 0.05 is nearly automatic. It can only veto by luck.
  - **Case:** it does not test the real alternative, which is spread, size and volume inputs standing in for the day's regime.
  - **Fix:** swap Q within the same day (count days with one event) and require `Q_vs_placebo` C > 0 at p < 0.01. That comparison is already computed and unused.
- **Size gate:** it is a point estimate on roughly 1,500–1,800 events, with a standard error of about 0.03–0.04 by my estimate. So 0.25 and 0.18 cannot be told apart.
  - **Also wrong:** the cut is ranked inside each test fold, so it uses later predictions and leaves no number to freeze. `v` is built and never used.
  - **Fix:** bootstrap the top-bucket mean with the same blocks, write the rule as a point and a lower bound, and print it per era and for sP.

**B6. Sealed plan.**
- **Wrong:**
  - The run fits 25 models per input set and saves none, so there is no "the model" and no cut.
  - "Both eras" cannot be met, because the sealed period is all era 2.
  - "Same conditions at p < 0.05" has no p for size.
  - No sealed event, feature or test script exists.
- **Fix (now, before dev outcomes are read):**
  - In the real run, also fit final P and Q on dev sessions before the last 15%, stop on the last 15%, and save them with hashes.
  - Set the cut at the 85th percentile of the final Q predictions on that last 15%.
  - Write the sealed rule: C > 0 at p < 0.05, positive in both halves, and the top-bucket rule as a number.
  - Write and audit the sealed scripts.
- **Power:** about 1,100 sealed top events gives a standard error near 0.04. A true 0.25 fails "≥ 0.25" half the time.

**B7. One shot.**
- **Wrong:** `real` can be rerun and overwrites `qr_real.json`.
- **Fix:** refuse if the file exists, delete `QR_RUN_ALLOWED` on start, store code and feature-file hashes and drop counts, and require both rehearsal JSONs from the same hashes.

## Not blocking

- **u10 gaps:** `min_periods=20` leaves u10 missing from 12:50 for 20 sessions after each early close. That is roughly 130 dev afternoons and about 6% of events, all in Nov–Jan and July. State it or use a local 15.
- **t0 check:** nothing checks that the mid was short of the level before the hit. If it is already through when the minute opens, t0 is the first quote of the minute. Count these.
- **Late trade print:** a mid touch whose first trade at the level prints after t0 + 5 s is selected on later data. This is rare in SPY; count it.
- **Feed check:** assert that the max trade price in seconds 20–80 is at or beyond the level for each event. This checks bar labels and feed agreement.
- **Entry drop:** events with no quote in the 2 s before entry are dropped uncounted, in the test file. Count them or use the prevailing quote.
- **Horizon and spacing:** the horizon runs from entry, while the text says from decision (differs for about 1 in 60). Spacing is by minute label, so 4 min 1 s is possible.
- **P contents:** `pierce` and `speed20` are quote-derived but sit in P. This is stricter for Q, but say so.
- **Unlisted settings:** Huber loss, feature and bagging fractions and patience 50 are not in the text.
- **Trade conditions:** they are not stored, so late, average-price and derivatively-priced prints are signed and counted. Keep `c`, `x`, `u`.
- **Rehearsal leaks:** the swap keeps real means by era × side × half-hour, and `y_sd` is real. Demean within pool and drop `y_sd`.
- **Rehearsal coverage:** noise mode breaks day clustering, so it does not test the bootstrap. Add a mode that flips each day's outcomes by one random sign. Plant 0.05 and 0.10 as well; 0.30 only proves the plumbing.
- **Session count:** I count about 921 calendar sessions without 2021, against 897 in the text. Say which are missing.

## If it passes

A top-bucket mean of +0.25 u10 from five seconds of top-of-book in SPY would be very large. Assume a leak (B1) or a regime proxy (B5) until those two checks are passed.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+13596 cache write, 0 cache read) out 90341 | $3.7496 | total $46.16 of $199.00 | saved /home/replay/fable/out/qraudit_01.md
