# REVIEW: pre-read code review of the N6 reserved-year read (v1)

Reviewer: Claude (independent; not the builder). 10 Dec 2026. Scope: `PREREG_2026-12-10_n6-reserved-year-read_v1.md` (with the build
section, Amendments 1, 2 and 3), `PLAN_2026-12-03_n6-chart-led-interaction-design_DRAFT_v1.md` sections 15-21, `n6_reserved_read_v1.py`
(sha256 `7bcbd20c1aae01ff498fb84835bc93700056a8126fad30cce0d00bb592d7364d`), the reused `n6_fwd_prep_train2_v1.py`,
`n6_fwd_score_train2_v1.py`, `n6_gate_train2_v1.py`, the generated wrappers and N1 code in `~/mm/ag_work/n6_reserved/`, and the four
`n6_reserved_*_results_v1.json` files and logs.

I did not run `read`, did not set `N6_RESERVED_READ=1`, did not create `REVIEW_GO.txt`, and computed no outcome of the reserved period.
The checks on train2 read only seen-period outcomes, or input bars of the reserved period (time stamps, volume, and prices for the
vendor-seam alignment). The temporary scripts were deleted and no process was left running. The recorders, crontab, forward ledger,
v2/ and crypto folders were not touched.

## Verdict: **GO**

No blocking defect. The non-blocking points below can be left as they are. Two are worth doing before launch, and neither needs a code
change: the manual hash check in N1, and fixing Amendment 3's open choices (N7).

## Checks made

**Hashes and copies.** The laptop and train2 copies have identical md5s: `n6_reserved_read_v1.py`, `n6_fwd_prep_train2_v1.py`,
`n6_fwd_score_train2_v1.py`, `n6_gate_train2_v1.py`, `n6_inputs_lib.py`, `holdout_2021.py` and the four result jsons. All four jsons
carry `script_sha256` `7bcbd20c1aae01ff`. The sha256 of every reused script on train2 today equals the `scripts` record in the
rehearsal json: prep `ee0b4a5b`, score `927edaf0`, N1 `f7b8b356`, lib `1ffd8d08`, gate `0b0f61da` (the freeze script), gate trades
`048c0046`, holdout `51824ddc`. Prep's inputs file is `e1b54409fb2d29a8`, the same as Amendment 2's note. `n6_reserved/scores/` is
empty. There is no `READ_STARTED`, `REVIEW_GO.txt` or result file.

**1. Frozen model unchanged.** `n6_out/frozen_v1/` is read-only. `params.pkl` sha256 `113f2171...` equals the manifest. The forward
scorer's head, executed from its own text (`n6_reserved_read_v1.py:331-338`), asserts that the manifest digest equals `_all`, that
`_all` equals `357a0660...bdac2`, and that `params.pkl` matches its manifest hash (`n6_fwd_score_train2_v1.py:25`). It also asserts
stage 1 only, no stage-2 models, actions [1, 5] and no cents hurdle (`:27`). Nothing in the read path fits anything:
`predict_units` is a fixed linear map (`:37-48`). **OK.**

**2. The trade rule equals the forward rule, and the gate's.** The forward branch runs from its own text with three changes only: the
input file, the date assert and the ledger file names (`n6_reserved_read_v1.py:303-305`). The loop (`n6_fwd_score_train2_v1.py:119-127`)
does the following, which is line for line the gate's `simulate` (`n6_gate_train2_v1.py:197-203`):
- takes the per-row maximum of the call-target and put-target units;
- sets the bar at the 0.98 quantile of the per-row maxima of `days[max(0, i-60):i]`;
- leaves `i < 20` untraded;
- enters when the score is at or above the bar and above 0 and `tm >= busy`, with `busy` set to the exit minute;
- charges 9 cents.

Units are equal: the gate's `su = cents / u` is the stage-1 prediction. The first 20 stretch sessions (20 Nov - 18 Dec 2025) are
warm-up, and 239 are counted from 19 Dec 2025. **OK.**

**3. No reserved outcome before `read`.**
- `prep`: the generated inputs code has the two `sim_4_exit_styles` calls and `mv_15` replaced by NaN or -1. I diffed the generated
  parity, devcheck and inputs files. The inputs code asserts all-NaN outcomes and writes no `Y_*` or `mv_15m` key
  (`n6_reserved_read_v1.py:286-295`, `:318`, `:323`). The saved keys are `X1m, X5m, Xctx, day_start_rth, dec_dt, dec_entm, dec_gk,
  dec_tm`.
- `power` uses only gate trades and prep's session count. `rehearse` uses gate trades, a synthetic chain and seen days.
- Both assert that the flag is unset (`:436-437`). `prep` and `read` assert that it is set (`:434-435`).
- `read` refuses without the GO file, without the four jsons at this script hash, without parity and rehearsal passes, or with stored
  scores (`:613-617`). **OK** (see N5 on the wording).

**4. Words coded as written.**
- Primary (`words`, `:79-90`): CONFIRMED needs a stretch mean after 9 cents above 0, and a pooled weekly sign-flip bootstrap p
  (`boot_p`, the gate's own line `n6_gate_train2_v1.py:277-278`, seed 20261203) on the 907 gate trades plus the stretch trades of at
  most 0.025. CONTRADICTED needs mean + 1.96 x the day-clustered se below 0 (fill 4). Gate weeks and stretch trade weeks never share an
  ISO-week label: the shared week 2025-W47 holds only warm-up days.
- SHARES-COST (`shares_word`, `:93-102`): stretch alone, `result_c - 2`, its own weekly bootstrap p of at most 0.05 and mean > 0. The
  gate trades take no part, as Amendment 2 says. It is called at `:144`.
- The rehearsal reproduces the gate exactly: p 0.0842, +9.00, se 6.02, t 1.50 / 1.38, without the two best days +5,197.4. The
  coin checks give 1 of 20 and 0 of 20. **OK.**

**5. Half days.**
- The cut list `{2025-11-28, 2025-12-24, 2026-11-27, ...}` is patched into the build (`:283`), the scorer's `spy_bars` (`:299-300`)
  and the bar counts (`:391`).
- In the generated N1 code a decision needs `loc_k + 2 < L_d`, so the last decision on a 210-bar day is 775 (12:55). The exit
  simulation's loop stops at `L_d - 2` and an unfinished trade exits at `L_d - 1`, which is m 780, the 13:00 close. The 15:54 time
  exit cannot fire.
- `read` asserts at most 779 and at most 780 (`:367-373`).
- **The date list is right.** NYSE 13:00 closes in 20 Nov 2025 - 2 Dec 2026 were 28 Nov 2025, 24 Dec 2025 and 27 Nov 2026 only.
- **3 Jul 2026 was not a half day.** It was a full closure: the observed Independence Day, since 4 Jul 2026 fell on a Saturday. It is
  in `HOLIDAYS` (`:41`) and has no bars.
- 2 Jul 2026 was a full session: 390 bars and 25.2M shares after 13:00 in moomoo.
- A scan of every moomoo day from Jul 2024 to Nov 2026 by volume after 13:00 finds no other short day in the stretch. The lowest are
  the known half days (and Columbus Day, which is a normal session). **OK** (see N3 and N4).

**6. Vendor seam.**
- The Yahoo store is already in end-of-minute stamps: 571-960 on full days, the same as moomoo.
- On the overlap days 20-25 Nov 2026 (1,560 minutes), moomoo and Yahoo closes agree at shift 0: mean absolute difference $0.0019 and
  95.6% identical. At shift -1 or +1 they differ by $0.43.
- Yahoo `volume` (rescaled by A17) against moomoo: the median ratio per minute is 1.00 on all four days. This matters because the S1
  input is relative volume.
- The split is moomoo up to 25 Nov 2026 and Yahoo from 26 Nov, in the build, in `spy_bars` and in the counts.
- The A17 store is append-only for days already present (`ag_a17_fetch_bars_train2_v1.py`: `d not in have`) and is replaced
  atomically, so the stretch's Yahoo bars cannot change between prep and read. **OK** (see N3).

**7. Options are shown only.** The words are computed and written to `RESULT.partial` before `reprice` (`:624-628`). `reprice` runs
in `try/except Exception` (`:629-632`). Nothing it returns feeds `words` or `shares_word`. **OK.**

**8. Marker, result and GO.** The marker is created with `O_CREAT|O_EXCL`, mode 444 (`:405-408`). The result is written once to a tmp
file, chmod 444, then `os.replace`, and refused if it exists (`:411-414`). All outputs are made 444 afterwards (`:638`). The result
holds the frozen-model hash and the hashes of the scripts and outputs (`:633-636`). `REVIEW_GO.txt` is required (`:613`).
Rehearsal 4 tested all of this in a temporary folder. **OK** (see N1 and N2).

**9. Does exact parity cover the stretch's build path?** Mostly, and I extended it.
- The reserved parity (10-19 Nov 2025, 576 rows) runs through the same wrapper and forward bar path as the stretch, with a different
  window only.
- I also compared the 78-session devcheck build (1 Aug - 19 Nov 2025, 5,616 rows, same path, scored by `inputs_from(forward=True)`
  with the Amendment-2 cut list) with the development dataset. All differences were exactly 0: the 20 inputs, the volatility unit, the
  8 outcomes, the exit minutes and the entry minutes.
- Parity does not reach three things:
  - (a) the 4 Yahoo sessions: the seam was checked above;
  - (b) the half-day cut: checked by reading the code above;
  - (c) the NO_OUTCOME patch: `read` rebuilds without it and requires every input array, and every session's X1 hash, to equal
    prep's (`:619-624`, `:356-358`).
- The forward VIX file (`VIX_History_fwd.csv`) is not covered by parity, and it does not matter. VIX enters only `Xctx` columns 43-44,
  and the frozen model's 20 inputs use `Xctx` columns 0, 3, 4, 8, 28, 40, 41 and 42 only (`n6_fwd_score_train2_v1.py:71-73`).

## Defects

All defects are **non-blocking**.

**N1 (non-blocking). `read` does not compare the reused scripts with the hashes recorded at rehearsal.** `n6_reserved_read_v1.py:614-617`
checks only this script's hash in the four jsons. The forward prep, forward scorer, N1 builder, `n6_inputs_lib.py`, gate script and
gate-trades csv are hashed into the result (`:636`) but not compared with the rehearsal json's `scripts`.
- Effect: if one of them changed between rehearsal and read, the X1-hash and array checks would catch an input change. A change in
  `predict_units`, in the scorer's loop or in the gate csv would not be caught.
- Today all seven match. Adding an assert would change the script hash and force prep, power and rehearsal to run again.
- Recommended instead: right before launch, run `sha256sum` on those seven files and compare with
  `n6_reserved_rehearse_results_v1.json["scripts"]`.

**N2 (non-blocking). The start marker is created before the rebuild, the reverse of the PREREG's stated order.**
`n6_reserved_read_v1.py:618-622` creates the marker and then builds with outcomes. The build section, item 10, lists the rebuild check
first.
- The code's order is the stricter one: no outcome exists before the marker.
- Effect: any build failure or input mismatch uses up the one read. A human then has to remove the marker, and that removal must be
  written down. The PREREG text should match the code.

**N3 (non-blocking). 27 Nov 2026 (counted session) is missing 12:46-13:00 in the Yahoo store.**
- The store holds m 571-766 and 781. The 781 bar is dropped by the 13:00 cut, which leaves 196 bars.
- Effects:
  - the last decision is 12:40, not 12:55;
  - a trade still open exits at the 12:46 bar's close, not at 13:00;
  - the minute-window inputs of 30 Nov, 1 Dec and 2 Dec 2026 shift by 14 bars.
- Amendment 2 as built says an open trade exits at the 12:59 bar's close on every half day. That is not true for this day.
- This is the forward code's own treatment and is causal, so it stays. The A17 fetcher's completeness rule for early closes (180+
  bars, no last-minute check) is what let the short day in.
- Size of the effect: at most a few trades on one of 239 counted sessions. `read` logs it under `half_days`.

**N4 (non-blocking, wording). The moomoo bars after 13:00 on half days are not padding.** They are real after-hours prints labelled
inside 571-960: 9.4M shares after 13:00 on 28 Nov 2025 and 3.5M on 24 Dec 2025. The same holds on every development half day
(2024-07-03, 2024-11-29, 2024-12-24, 2025-07-03).
- The Amendment-2 cut is correct for the stretch.
- The frozen model's training data kept these bars on every half day of 2018-2025, so the stretch's half days are treated differently
  from training. This was declared before the read and accounts for the 47 later sessions whose inputs changed.
- Correct "padded" in the PREREG text.

**N5 (non-blocking, wording).** "Reads no stretch data" (rehearse) is loose. Rehearsal 6 calls `spy_bars(True)` through `inputs_from`
and `score_and_analyse` (`n6_reserved_read_v1.py:363`), which loads all stored bars, the reserved period included, as price history.
Only Aug-Nov 2025 keys are looked up and no reserved outcome is computed or stored. Better words: "reads reserved-period bars only as
price history; computes no reserved outcome".

**N6 (non-blocking).** The trades csv stores `u` rounded to 3 decimals (`n6_fwd_score_train2_v1.py:126`). The shown calm, normal and
volatile bands (`n6_reserved_read_v1.py:150-151`) and Amendment 3's u >= 0.8 cut therefore count a u in [0.7995, 0.8) as non-calm.
Full precision is in `scores/<date>.npz["u"]` (`:115`). Negligible, but Amendment 3 should name which one it uses (N7).

**N7 (non-blocking; Amendment 3, commit 71d17f9).** The NON-CALM word's script is not written or hashed. Its seed, its se convention
for "the whole 95% range", and its source of `u` are not stated. Fix all four in writing before the read: script hash, seed 20261203,
day-clustered se as in fill 4, and the trades-csv `u` (3 decimals) or the score files' `u` (full precision). Otherwise the word is
open to choices made after the outcome is known.

**N8 (not a code defect, already disclosed).** The primary word's false-CONFIRMED rate at a true mean of 0 is 6.0%, not 2.5%, because
the gate's own trades are pooled in. The stretch-alone line is the cleaner read.

## Amendment 3: the coordinator's questions

1. **Does the read write each trade's `u`?** Yes. The forward branch, run unchanged, writes `u` in every row of
   `n6_reserved/n6_reserved_trades.csv`: `"u": round(float(s["u"][j]), 3)`, `n6_fwd_score_train2_v1.py:126`. The full-precision
   per-row `u` is also stored in each `n6_reserved/scores/<date>.npz` (`:115`). Both are hashed into the result and made read-only,
   which still allows reading. `u` is also carried into `n6_reserved_option_trades.csv`.
2. **Is that `u` the decision row's ex-ante volatility unit divided by the frozen training median?** Yes. `u = vol[m][o] / MED`
   (`:113`). `MED = PRM["median_dec_vol_train"]` comes from the frozen `params.pkl` (`:29`), 0.0131367 (the manifest has the same
   value). `vol` (`:76-80`) is the mean daily high-low range of the 14 prior sessions (`rolling(14).mean().shift(1)`, days of 180+
   bars) over the prior session's close, with a floor of 0.0008. It is known before the session opens, so it is ex-ante. On seen days
   it equals the development `dec_vol` exactly: the devcheck difference is 0.
3. **Anything in the harness that blocks computing the word afterwards?** Nothing blocks it. The blocking-entry count Amendment 3
   promises (sessions where a calm entry blocks a later non-calm one) can be computed from the score files. They hold `tm`, `units`,
   `u` and `exit_m` per row. Recompute each day's bar from the files; do not use the 4-decimal `bar_units` in the days csv. See N6 and
   N7 on rounding, the seed and the se convention.
