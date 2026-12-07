# Audit: busy-hour buy and the five candidate-vote pools (8 Dec 2026)

## Verdict

The attached code is mostly sound: I found no look-ahead and no minute off-by-one. The weak point is what the tests are allowed to claim.

"Buy when net >= 2 in a busy hour" is a candidate, not a tested result. No past period is out of sample for the card's score, the kept-back PASS rests on about 27 fresh trades, and the call PASS is mostly trades from the years where the rule was chosen. The five vote pools are honest negatives.

Every PASS / LEAN / FAIL word matches its written rule. The problem is in the rules themselves in three places (findings 2, 7, 9).

**Checked and found right:**
- rv60 uses closes t-60 to t, and the trade starts at t+1.
- Entry and exit indexing is the same in every loader.
- Layer tables are joined at minute t-1 with a close-parity check.
- The 5-minute bar index in `cv4` is asserted.
- Screening bounds hold in hws, cv1, cv2, tt, cv4 and cv5.
- `tt2` did refuse to read 2017-18.
- D3 counts agree between `hbl` (rv60 from `hri`) and `hbr` (rv60 inline) at 132 / 141, so the two rv60 codes agree.

## Must fix

**1. No period is out of sample for the net score.** In `svs8_train2_v1.py`:
- `P = {k: load(*v) for k, v in V.PERIODS.items()}`
- `up = pool({p: P[p][2][k] == 1 for p in P}) ... WU[k] = round(max(up["score"], 0.0), 1)`

With `YEARS = dict(build=3.86, check=1.97, early=1.99)`, that pool is 2017-18, 2019-20 and 2022 to Nov 2025. Every busy script reads these weights.

- "2017-18 is the cleaner half" and "2019-20 is not [in the build years]" are wrong for the weights.
- The weights are scores in cents, and busy hours carry most of the cents, so the fit leans on busy hours. I cannot size the effect from the bundle.
- The kept-back years are kept back for the busy cutoff and the bar, not for direction.
- This depends on `svs_train2_v1.PERIODS`, which is not attached.

**2. The kept-back PASS bar for U2 was written after most of its trades were seen.** The heldout prereg sets "pooled score >= 2.0; at least 40 pooled trades".
- At that point 31 of the eventual 58 trades were already known: +45.8c, score 1.89 (hbz).
- On the screening years the same situation raised the bar ("second look, so the bar is 3.0, not 2.0"). Here it did not.
- The lower-bar prereg said "that one form, unchanged" would go on. Three went, and D2 (a LEAN) did not.
- From the reported means, the 27 fresh trades are 11 in 2018 at about +110c and 16 in 2024-25 at about +0.5c.
- Relabel U2 on kept-back years as LEAN / candidate.

**3. Two files' own times contradict "before any number".**
- hbz: prereg "~07:35", result "~07:31".
- hbh: prereg "~07:42" cites three screening passes whose result is stamped "~07:43".
- Every prereg-to-result gap that day is 0-2 minutes, so the text cannot prove order.
- Check `git log` commit times against result-file mtimes. If order cannot be shown for these two, treat them as post-hoc.

**4. The forward recorder's parity is one-sided and does not cover the live path.** In `hb_fwd_record_train2_v1.py`: `out["PARITY"] = bool(out["only_filed"] == 0 and len(both) > 0 and ...)`.
- `only_mine` (the recorder flags a trade the test did not) is not required to be zero, and `qd` is built and never used.
- The check covers 9 rows in a quiet quarter.
- Parity runs `HC.card` on historical parquet. The cron runs on `hc_decisions.csv` and `HC.forward_inputs()`.
- The cutoffs are absolute levels, so a different bar feed shifts rv60 and the trade count without any error.
- Fix: require `only_mine == 0` on quote days, run it over 2022-23 (about 170 filed rows), and compare rv60 by slot on days where both bar sources exist.
- The recorder checks its own md5, so a fix means a v2 freeze (cheap if no U2 trade is stored yet) or a separate check script.

## Should fix

**5. The forward verdict is not protected.**
- `hb_summary.json` is rewritten nightly with `after_cost_c`, `right_pct` and `day_unit_score`. The "first look at 15" and "verdict at 45" rest on nobody opening it.
- Nothing snapshots the verdict at the 45th trade, and no consequence is written for a fail.
- "About 6 months ... 28 a year" uses the quote-day rate including 2020 and 2022. At the kept-back rate (15 a year), 15 trades is a year and 45 is three.
- By my estimate from the kept-back spread, the chance of score >= 1.5 at 45 trades is about 64% if the true edge is +45c, 29% at half that, and 7% at zero.

**6. Recorder robustness.**
- The guard `if np.isfinite(...).sum() >= w - 5 else np.nan` is not in the tested `rv60_of`.
- `b.pivot(...)` dies on a duplicate bar, and (d, t) in `hc_decisions.csv` is not checked for uniqueness.
- A day is stored as soon as the card's file has it and is never rescored, with no check that it is complete.
- `put(cp, N); put(tp, ...); put(dp, days)` is three writes. A crash between them trips the "half-written run" assert every night, with no alert.
- The record is shares only, while the money claim is the call.

**7. Option tests (`svs9_train2_v1.day`, used by hbc; mirrored in hbp).**
- The prereg says commission "each way"; the code subtracts once: `r[nm] = (b - a - COMM) / a * 100`. Check that `C.COMM` is round-trip.
- The exit bid is not passed through `O.valid`.
- The RESULT gives no signals-versus-priced count and no `why` counts.
- 93 of 111 U2 calls come from the years where U2 was chosen. Kept-back is 18 trades in 2018 (+4.67%), with nothing after 2023.
- The RESULT's own figures (+25.0% when SPY rose, -36.9% when it fell) put break-even at 59.6% up-hours. U2 was right 60% of the time on kept-back years.
- The PASS is a cost conversion of share results already seen, not new evidence.

**8. Holdout guards have gaps.**
- `holdout_2021.refuse` tests only `in_holdout`. It lets through 20 Nov - 1 Dec 2025, the 2021 margins and everything after 2 Dec 2026.
- `svs8_train2_v1.load`, the loader of every card row, has no guard.
- `hbr_train2_v1.py`: `sp = sp[HO.keep(sp.di.to_numpy()) | True]` does nothing. 2021 daily closes feed the 200-day average for 2022 (look-back only, no outcomes). `hbp` does the same.
- `hbz_cuts_train2_v1.py` has no date filter of its own.
- `cv2c` reaches 2024-25 with `P2.SPAN["build"] = (20240102, 20251119)`, so nothing in code enforces the kept-back rules.
- Fix: make `refuse` use `~keep`, and keep a ledger of every kept-back read.

**9. The reserve slice was opened against the plan.** The PLAN says 2024-25 is "only for step-2 passes". R2b and R20 failed step 2 (1.20, 0.74), yet their after-the-fact busy cells were read there. Both failed, so no false claim came of it.

**10. One approval covers three openings.** "I gave u approval" is cited for hbz, hbh and pool 1. Each opening needs its own word naming years and purpose.

**11. Baselines are missing.**
- Never reported: buy every busy hour; busy with net < 2; busy with the sign of the last hour's move.
- Without these, "the card's direction" is not separated from "big hours continue".
- Scores are raw cents with a fixed 9c cost, which makes any edge proportional to move size look busy-only. Report in rv60 units too.

**12. The score treats days as independent, but trades come in episodes.**
- 2020 and 2022 hold 307 of U1's 376 screening trades; 2017 holds none.
- `hbh` and `hbr` figures match (2024 +9c = above 200-day +9c; 2025 +35c = below +35c). That suggests all of 2025's roughly 19 U2 trades fall on days SPY was below its 200-day average. Confirm in `hbr_result_v1.json`.
- Add a month-clustered score.

**13. The planned lift tests cannot be tested honestly on filed years.** Dropping 14:35 and the at-the-money strike have both been seen: every period is read by slot and the ATM figure is known. They can only run forward, side by side; the recorder already stores all slots.

## Notes

- `cv4` has no finite filter on the outcome. 4,975 = 995 × 5 means half-day afternoon slots are in. Whether they are zeros or NaN depends on `context_lib.Panel`.
- In `tt`, `tt2` and `cv2` the 5-minute frame counts the current price twice (the last finished bar closes at t).
- R10 takes only the first cross in the window, and R17 is never evaluated at 10:35 (`k >= 75`).
- Text slips: "9.8 years" should be 7.8; U2 pooled is +66.6c, not +69c; the summary's "call on 2022-23" was three periods.
- "A100 says nothing" is too strong. What was shown is that no single-feature third reached 2.5. The two-step screen also has perhaps 30-50% power, so a FAIL is not a refutation.
- The one-run guard is a file-exists check. A crashed run leaves no trace.
- The VIX file ends 2 Nov 2025, so the last sessions in `hbr` use a stale value.

## Kept-back data spent

| Years | Card | Busy idea | New inputs |
|---|---|---|---|
| 2017-18 | Inside the weights; card ladder, calls, entry test | Five reads (hbz, hbh, hbc, hbr, hbp). 2017 has no U2 trade, so this is 2018 | Pool 1's ten; R20, R2b, R11 with busy and card-silent cells; `cf_ind_macd`; pending SOTpl |
| 2024 - 19 Nov 2025 | Inside vote cuts and weights | Three reads (hbz, hbh, hbr). No option quotes | busy × R2b, busy × R20; otherwise unread |
| 2021; 20 Nov 2025 on | Not read | Not read | Not read |

For U2, nothing unread is left outside the reserve.

## The standing claim

- **Selection years:** 135 trades, +75.7c, score 3.26. It was the best of four forms on the years where "busy" was found, with in-sample weights.
- **Kept-back years:** 58 trades, +45.5c, score 2.11. 2024 earned +9c, 14:35 loses, and the fresh trades are as in finding 2.
- **Same-day base rate:** D3 scored 3.20 on screening and then failed. U1 went from 3.20 to 1.21. Two busy cells positive in three periods read -51c and -46c on clean years.
- **My judgement:** continuation after a large hour is plausible in shares, but expect well under +45c. I put it at about even odds that anything survives. The call has shown its required 60% up-hours only on selection years.

**The single most informative next test** is one read of the frozen U2, exactly `hb_frozen_v1.json`, on 20 Nov 2025 - 7 Dec 2026.

- It is the only existing block where weights, cutoffs and the choice of U2 are all out of sample. It is worth one year of the forward record today.
- It is the owner's reserved year, so it is his call. 2021 can stay for the next design.
- Run it through the recorder's own functions, so it also tests the live path.
- Write the rule first: U2 against "buy every busy hour" on the same days, and dead if after-cost <= 0 on 20 or more trades.
- Buy the call quotes for those trades.
- Expect 15-35 trades. That can kill the rule or keep it alive, not prove it. By my estimate, confirming +45c at 80% power takes about 80 clean trades, and +30c about 190.
- Before spending it, run two free checks that can only hurt the claim: the baselines in finding 11, and U2 with weights refitted without the test period.

## Could not check

- `svs_train2_v1` / `svs4_train2_v1` / `sft_train2_v1`: period bounds, how the nine votes were chosen, and look-ahead in the votes.
- `hri_train2_v1`: the rv60 behind the cutoffs, and how many other splits were tried before "busy".
- `hc_fwd_record_train2_v1`: everything the live recorder reads.
- The quote loaders (`sfi`, `sfo`, `sfc`): stamp convention, `valid`, `COMM`.
- `context_lib` / `a100_features_v2`, and how the layer tables were built.
- The result files themselves (I saw only the RESULT text) and the git history.