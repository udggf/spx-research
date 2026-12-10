I read the code and JSON and ran nothing. Line quotes are from the attached files.

## ITEM 1: findings

**1. Note: every vote input stops at bar t.** Hourly buckets are `(m - 541) // 60`, so hourly bars end on the hour.

| Input | Proof |
|---|---|
| F1 hourly turn (ctx 37) | `h1_c[i1h - 1] < h1_o[i1h - 1]` is the last finished hour; `px - f1_o` is the close of t against the forming hour's open; `h1_atr` is `rolling(14).mean().shift(1)` |
| F3 solid candle | `for j in range(p - 2, p + 1)`; `mb_` is `.median().shift(1)`; `ma_` is a trailing 20-bar mean; `mm[p] != tm[r]` pins p to bar t; the side comes from ctx 5/6 |
| F4 short stretch | X1m cols 5, 6 at `dec_gk` (trailing 20 / 100-bar mean and sd); ctx 4 |
| G2 breakout | `pv = i - 1` uses prior days only; `g2bar[j0:end] = sd` is non-zero at p only if the first break is at or before p and no opposite break has come by p |
| G3 heavy volume | `w = np.arange(p - 4, p + 1)`; `mv_` is `.shift(1)` |
| N1 (ctx 38) | `h1_n0_mid[i1h - 1]`; `calc_new0` is a trailing `rolling(21)` plus forward ewm |
| N2 (ctx 12) | `h1_rsi14[i1h - 1]`; `ewm(alpha=1/period, adjust=False)` |
| N3 (ctx 5) | count of `boll_forming(sum19[i], sq19[i], px)` at -0.70 or lower; every `sum19` is `rolling(19).sum().shift(1)` |
| N4 (ctx 4) | `d_sum19[d_i]` (prior 19 daily closes) plus `px` |
| Turn logic | `cont = np.r_[False, st[:-1]] & prev_ok` uses earlier 5-minute rows only |
| rv60 | `lr[i, j - 59:j + 1]` with `ffill(axis=1, limit=5)`: closes t-60 to t, same day |
| Busy flag | `rv60 > CUT[s][1]`; the five numbers in `hb_frozen_v1.json` equal `hbz_cuts_v1.json` to the last digit |

**2. Note: whole-day quantities are hindsight in form only.**
- These are `n >= 180`, `L_d < 120`, `loc_k + 2 >= L_d`, `np.isfinite(rem)` in the loaders, the whole-day search inside G2, and `.bfill()` at the sample start (before the first decision row).
- One could matter: a decision whose exit bar is missing drops out of the test. Count those rows per period.

**3. Should fix (wording): four whole-sample quantities are hindsight in substance.**
- **N1 / N2 / N4 cuts** are terciles of 2022–Nov 2025 rows. The effect is mild: one number each, and N2's is RSI ≈ 47.
- **Busy cut** is the 2/3 quantile of 2019–20 plus 2022–23, as in round 2.
- **Hourly weights** are scores pooled over all three periods. This is the largest of the four.
- **Kept votes** were chosen on 2022–Nov 2025.
- These are selection on outcomes, not timing leaks. The `exc` baseline is a per-period mean that includes the row itself; it is harmless.

**4. Note: the a12 file physically holds reserved-year rows.**
- It holds decisions and outcomes to 30 Apr 2026, and the reserved year starts 2 Dec 2025.
- No builder quantity spans the whole sample, so nothing flows back into allowed rows.
- The mask is `H.keep` / `H.refuse` in `holdout_2021.py`, which is not attached.

**5. Note: what reading cannot prove.**
- Nothing ties `ag_a12_dataset.npz` to this script.
- A cheap proof: cut the bars at minute t on about 20 days and rebuild with a generated copy, as `sfz.prep` does. Relax the `n >= 180` and `loc_k + 2` guards, then diff ctx 4, 5, 6, 12, 37, 38 and X1m 5, 6. They must be identical.
- `s3_frozen.json` is not attached. I inferred the five kept votes from `hc_frozen_v1.json`.

## ITEM 1: verdict

**NO LEAK FOUND IN THE ATTACHED CODE.** Every input of the nine votes, the turn logic, rv60 and the busy flag uses bars at or before t; entry is the close of t+1. Bar-end labelling rests on round 2's alignment check. This is a statement about timing only. The cuts, weights and kept votes were chosen on the tested years, so past figures remain selected figures. For 2017-18 this holds for the code, but the inputs are the rebuilt bars that failed the overlap check (90.4%).

## ITEM 2: findings

**1. Note: periods used in each choice.**

| Choice | Periods used |
|---|---|
| Five kept votes (s3) | 2022–Nov 2025 |
| Four turn votes (addition 3) | 2017-18, 2019-20, 2022–Nov 2025 |
| Tercile cuts | 2022–Nov 2025 |
| Hourly weights, 3-point bar | all three periods |
| Busy gate idea (`hct`) and cut values (`hbz`) | 2019-20 and 2022-23 only (`R.PER`, `T.d <= 20231229`) |
| Card v3 votes, N2-down sell | all four periods |

**2. Should fix: the turn votes are what chance gives.**
- The 1.9 threshold was set from the filed result, just under the weakest of the four (1.96).
- With 109 events tried, four at |t| ≈ 2 is roughly the chance count, and three of the four are the same "hourly weakness" event.
- N2 has the wrong sign in 2017-18 at the hourly hold (-4c), yet carries the top down-weight of 3.3.

**3. Note: the gate's own selection is clean of 2017-18 and 2024-25.**
- By the code, `hct` and `hbz` read neither period.
- The votes and weights under the gate are not clean of them.
- I could not check `svs3_train2_v1.py`, `svs3_result_v1.json`, or the `hct` prereg; none is attached.

**4. Blocker (cannot determine): the reserved year's state.**
- Dec 2025–Apr 2026 sits in the a12 file with outcomes.
- `s3_reserved_prep.npz` exists, because the dry run needs it.
- s3 has a `read` mode whose result file I cannot see.
- The forward recorder loads Aug–25 Nov 2026 bars as look-back.
- I need `holdout_2021.py`, a statement of whether `s3_read_results_v1.json` exists, and a statement of what cycles A11–A17 did with Dec 2025–Nov 2026.

## ITEM 2: verdict

No tested period is outside every choice. 2017-18 and 2024-25 are outside the busy gate only. Two blocks are untouched by the attached chain: 23 Dec 2020–9 Jan 2022 and the reserved year. I cannot confirm either is clean. The only sure judge is the forward record, which stands at zero trades. My NO LEAK finding does not establish an effect, so it does not meet the owner's condition for opening the reserved year.

## ITEM 3: findings

**1. Blocker (cannot determine): the forward features.**
- `card()` reads `a17_fwd/fwd_SPY.npz`, built by `ag_a17_forward_prep_train2_v1.py`, which has never been shown.
- `ag_a16_prep_symbol_train2_v1.py` and the fetcher are not in this bundle either.
- `parity` runs on the a12 file with moomoo bars, so it tests the card logic and not the forward file.
- I need those three files. Failing that, rebuild the first stored session with the a12 code on the same bars and diff the eight columns.

**2. Note: the recorder itself adds no later bar to a vote.**
- Votes come from `W.comp2` (same code as Item 1) with `W.CUT.update(Z["cuts"])`.
- `entry`, `exit` and `move_c` are outcomes by design.
- `early_close` uses the whole day's volume and only affects `why`.

**3. Note: the N2 cut is the same by construction.**
- The forward value is -0.11977 (RSI ≈ 47.0), copied from `svs4_result_v1.json`.
- The tests recompute it with the identical line.
- No printed number in the bundle proves it. Print `W.CUT` from an svs8-style load and diff.

**4. Should fix: figures are not held back in the card recorder.**
- `hc_summary.json` gets `after_cost_c`, `right_pct`, `day_unit_score` and `by_hour` from the first trade.
- The scrub covers `hb_summary.json` only.
- `hc_decisions.csv` holds `move_c` for every row and every vote, so the hold-back is an honour system.

**5. Note: rows.**
- Rows are appended and never rescored.
- Nothing shows a hand edit or deletion; there is no hash log.
- Signals with a missing entry or exit bar are left out of the trades file. Count them at each look.
- A feed that stops at 13:00–13:02 passes `complete()` and is stored for good.

**6. Should fix: `fwd_reads_look` does not freeze its first 15 / 45.**
- It uses `head()` on a sorted frame, so a late-arriving earlier session changes the set.
- Copy the key-file method from `hb_u1_look`.
- The script otherwise matches its header, and no figure shows before 15.

**7. Should fix: `fwd_reads_look2`.**
- It matches its header on the main point: it writes nothing, and no figure shows before 15.
- The `HYPOTHESIS` word is looser than the prereg: it never checks "near zero" in the low-VIX half, and has no noise allowance.
- At 15 trades a half can be one or two trades.
- There is no stale-VIX check.
- Its file-reading lines have never run on real files; the self-test covers `build()` only.

**8. Should fix: `hb_u1_look`.**
- It matches its header.
- Add `assert len(X) == N`; today a vanished keyed trade just shrinks the read silently.
- It writes a HOLDS / FAILS file for the 2-point group too. State which file governs.

**9. Note: nested readings defeat the counts.**
- R3 is about 90% of R1, and U2 sits inside U1.
- The first look at the larger reading shows most of the smaller one before its own count.

**10. Note: the scrub does what it says, with weaknesses.**
- It shares the `.tmp` filename with the recorder.
- It runs on the clock, not on the recorder's exit.
- A hand run of the recorder leaves the figures in place until the next cron.

## ITEM 3: verdict

The card recorder's own code does not use a bar after t, and uses the filed cut. The forward feature file's builder is unseen, so "can a stored decision use a later bar" is CANNOT DETERMINE until the three files in finding 1 arrive. Figures are not held back for the card (`hc_summary.json`). The four small scripts match their headers and none shows a figure before 15 trades. Two things remain open: `fwd_reads_look` can change its first-N set, and nested readings reveal each other early.