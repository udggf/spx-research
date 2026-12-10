I read the code and JSON and ran nothing. Figures marked "≈" are my arithmetic from the bundle.

## ITEM 1: findings

**1. Blocker (evidence): the builder attached is not the one that built the features.**
- `sfz.prep` patches `ag_a12_prep_train2_v1.py` and the features are read from `ag_a12_dataset.npz`. The bundle has `ag_a16_prep_symbol_train2_v1.py`, which writes `ag_a16_{SYM}.npz`.
- `sft_train2_v1.py` (which builds `G` and `kept_votes`) is also missing.
- Everything in findings 2 and 3 holds only if a12 equals a16 on these lines and `G` is the unmodified s3 code. I need the a12 file (or a diff) and `sft_train2_v1.py`.

**2. Note (a): the 1-hour RSI is causal in the attached code.**
- Column 12 is `h1_rsi14[i1h-1]`, the RSI(14) on the last finished hourly bar. Hourly bars end on the hour (first bar is 09:31–10:00).
- At 10:35 the value is as of 10:00, so it is 35 minutes old at every slot. The smoothing runs forward only.
- The "turns" run logic uses earlier 5-minute rows only. The cut is the 2022–25 tercile, as already noted.

**3. Note (a): the other vote inputs are also causal, as far as shown.**
- All higher-timeframe arrays are shifted or read at the previous bar. The 15-minute pivots need the next bar but are only read up to `i15-3`.
- In s3, the VWAP reclaim and breakout flags at bar p depend only on bars up to p, and the FOMC vote uses the published calendar.
- `rv60` ends at bar t.
- Whole-day filters (`n >= 180`, `L_d >= 120`, `n > 121`) use the day's final bar count. That is harmless but is hindsight in form.

**4. Should fix (a): 2017-18 may never have been outside the vote selection.**
- The screen in `svs_train2_v1.py` demands the same sign in build, check and early.
- If N2 was picked that way, 2017-18 was inside its selection. I need the script or addition that chose the four "turn" votes.

**5. Note (b): bar labelling.**
- By the code, m is the bar end in all three periods. This rests on two statements I cannot check: moomoo `time_key` is bar end, and the 2016–23 panel is bar start (sfz adds 1).
- Your alignment check does prove that bar close m and quote stamp m are the same instant in each source (≈1c against 11–23c one bar either side). That is what matters for look-ahead, and it confirms the +1 relabel for the early period.
- It does not prove "end" in absolute terms. That needs the vendor's rule for `ts_recv` on cbbo-1m; I believe it is the interval end, which would make m the bar end.
- It covers only the 335 priced rows (38 rows on 15 days in 2017-18) and does not report how many closes were missing.

**6. Should fix (b): `sfz.read` runs without a passed overlap check.**
- It accepts the argument `owner-word-amendment-2` in place of a pass.
- I need `sfz_check_v1.json` (`reproduced_pct`, `input_rows_differing_pct`, `share_result_max_diff_cents`) to know whether the rebuilt bars matched moomoo in 2019-20.

**7. Note (c): the busy cut is computed on 2019–20 and 2022–23 pooled.**
- It is one fixed number per slot, so 2017-18 and 2024-25 are out of sample for the cut values and 2019–23 is in sample.
- A fixed cut makes "busy" a volatility-regime picker. The share of slot-hours flagged is ≈15% (2017-18), ≈26% (2019-20), ≈40% (2022-23) and ≈18% (2024-25).
- 2017-18 `rv60` comes from another vendor's bars and was never compared with moomoo. Compare the two on the 2019-20 overlap.
- Whether the gate idea itself was chosen using 2024-25 needs `hct_train2_v1.py` and its prereg. `hbz_cuts_v1.json` is not in the bundle either.

**8. Should fix (d): SPY commission is half the stated rate.**
- `C.COMM = 0.013` is US$1.30 per contract round trip, which is US$0.65 each way. `O.COMM = 0.026` is US$1.30 each way for SPX.
- If SPY really costs US$1.30 each way, add 1.3c a share. On a US$2.50–4 put that is ≈0.3–0.5 points a trade.
- The SPY leg goes to ≈3.0%, the pooled score to ≈2.0, and to ≈1.9 with t+2 entry. I need the median SPY `ITM_ask` to fix these numbers.
- For SPX the commission is under 0.1 point either way.

## ITEM 1: verdict

No look-ahead is visible in the features, votes or `rv60`, and the alignment check proves the bar and quote stamps match. The answer is conditional because the a12 builder, `sft_train2_v1.py` and `sfz_check_v1.json` are missing. The busy cut is a fixed 2019–23 threshold that mostly selects volatile periods. The SPY commission is half of "US$1.30 each way", which puts the pooled score on or under its bar.

## ITEM 2: findings

**1. Note: the code does what the text says.**
- This covers the base, bootstrap, per-notional line, repricing variants, parity assert, SPY/SPX comparison and coverage table.
- Two things are not in the text: the minimum base of 5, and that parity reuses the same `valid`, `level` and `load` helpers. Parity proves the re-implementation matches, not that the helpers are right.

**2. Should fix: ADDS is overstated.**
- The 4.04 treats each cell's base mean as exact. An honest two-sided error would give ≈3.5 (my estimate). That is still clear.
- The three positive periods are the ones the vote was chosen on. 2017-18 shows -6c.
- The control is coarse (trend × VIX × slot). It does not test the vote against plain "the hour or day is already down".
- It is shares only.

**3. Should fix: STURDY ENOUGH is overstated.**
- The 1.0 and 1.5 thresholds sat under numbers you already had (SPY-only 1.10, ≈1.9 without the best trade), so the tag could hardly fail.
- Against the original 2.0 bar every removal fails: 1.88, 1.84, 1.19, 1.10.
- The most influential day, 2 Nov 2022, is an FOMC day, and the 14:35 slot carries 64% of the result. Split 14:35 by FOMC and non-FOMC days.

**4. Should fix: SURVIVES hides two things.**
- The exit worry is closed for crossed or empty quotes.
- The SPY leg at t+2 scores 0.86, below a LEAN. A third of its edge goes in one minute.
- The pooled score at t+2 is 2.00, exactly on the bar before finding 8 of Item 1.

**5. Note: the put keeps about half of what a short in shares makes.**
- The put makes +5.2bp per notional. Shorting shares on the same 335 hours made ≈10bp after cost (69c on the US$680 scale).

**6. Note: "same trade" is shown only at 2022-23 prices.**
- In 2017–20, K+2 is ≈0.55–0.9% in the money.
- The useful conclusion is that the 2024-25 result is the period, not the instrument.

**7. Should fix: the mechanism paragraph is a story, not a result.**
- The script computes no sell-off split. The 90-signal window is set by where the SPX files start.
- From the filed year figures: Jan–Apr 2022 ≈ +21% (20 puts), May–Dec 2022 ≈ +5% (42), 2023 -6.9% (48). The "-1%" averages a winning stretch and a losing year.
- 2019 at +5.4%, 2024 at +3.8% and calm 2024-25 at +6.3% (57 puts) do not fit "sell-offs only".
- The forward VIX split is on shares, so it cannot test a claim about put payoff.

**8. Note: process.**
- There are no commit hashes for the rdpc prereg and result, which are one minute apart. The result file is still written last.

## ITEM 2: verdict

The script is faithful to the text and all three tags are correct by the letter. Each one is too kind: the thresholds were set under known numbers, ADDS rests on the selection years, and the result fails its original bar under every removal. Honest label: seen-data candidate; 2017-18 shows nothing; the SPY leg is not a lean with a one-minute later fill; "pays only in sell-offs" is a hypothesis.

## ITEM 3: findings

**1. Blocker (cannot determine): the card's recorder is not attached.**
- `hc_fwd_record_train2_v1.py` supplies `net`, `entry`, `exit`, `move_c`, `forward_inputs()` and the N2 cut used forward. Hindsight in those cannot be judged.
- The R1/R3 recorder for the RSI rule is not attached either.

**2. Note: the attached parts are causal.**
- `rv60` and all three cv3 reads use bars up to t only.
- In the stored files, t is the end minute of the decision bar. The fetcher's m is the bar end (Yahoo's start stamp plus one), and entry is the close of bar t+1.

**3. Should fix: figures are not kept back in the hb recorder.**
- `hb_summary.json` shows mean, hit rate and score from the first trade.
- hv2 does hold back, but its V1 arm is the same trades as hb's U2, so it is visible there.

**4. Should fix: the recorders do not match the addendum.**
- `hb_frozen_v1.json` says main is U2 and the due flags count U2. The addendum makes U1 the main reading.
- Nothing computes the U1 look or verdict on exactly the first 15 or 45 trades.
- hv2 `look` reads all trades so far, can be re-run at any count from 15, and has no verdict word.

**5. Should fix: sessions can be lost for good.**
- The fetcher stores a day only with 380+ bars and a last bar at 15:58 or later, and Yahoo serves 7 days.
- Halt days and thin deliveries are dropped silently. Those are the high-volatility days this rule depends on.
- A later day can be stored before an earlier one. Count and list dropped sessions.

**6. Should fix: the forward feed differs from the test feed.**
- The busy cut comes from moomoo bars and forward `rv60` comes from Yahoo bars.
- hb `parity` runs on moomoo 2023 bars, so it tests the code and not the feed.
- Compare `rv60` at the five slots on days both feeds have.

**7. Note: rows and pins.**
- Rows are appended and never rescored.
- hb writes three files in turn. A crash between them needs a hand repair.
- Nothing would show a hand edit; log a hash of each file every run.
- The md5 pins do not cover the fetcher, `yahoo_vol_scale.json` or the feature chain, as far as shown.

**8. Note: small differences from the tested rule.**
- cv3 trend returns 0 (not `no_reads`) with under 22 finished bars of history.
- The 5-minute trend counts the current close twice.
- Forward `rv60` needs 55+ returns; the backtest did not.

## ITEM 3: verdict

No hindsight is visible in what is attached, and the stamps are bar-end. The card's own recorder is unseen, so the main question stays open. The hb recorder does not hold figures back and still treats U2 as main. Volatile sessions can vanish from the record, and the busy flag runs on a feed it was never checked on.

## ITEM 4: findings

**1. Note: the fixes do what your answer says.**
- Groups and summary keys match the addendum.
- The cap is 0.10 / 0.05 with its own ledger.
- The wrapped `save` strips all five figure keys on every path through `M.main`, and the log filter hides the per-trade figure.
- Flags refresh while the entry stays frozen. A missing exit counts at zero.
- The self-test is consistent with the code by reading.

**2. Should fix: "the first 15 / 45 cannot change later" is not yet true.**
- Refreshed flags, a late SPY bar, or a session stored out of order can insert an hour ahead of ones already read.
- Write the first-N keys to a read-only file at the first look and read only those.

**3. Note: smaller points.**
- The 2-point group's verdict uses score 1.0. I need the original option-book prereg to confirm that is "as first written".
- The self-test does not exercise `M.main`, the log filter or out-of-order arrival.
- The cron comment still says US$1.00.

## ITEM 4: verdict

The wrapper is ready except for finding 2. Freeze the looked-at trade list before the first look.