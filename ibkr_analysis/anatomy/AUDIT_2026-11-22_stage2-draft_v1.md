# Claude's audit of the Stage 2 draft (minute model), 22 Nov 2026 ~21:00 AEST
Read-only. Files: `antigravity_replay\PREREG_STAGE2_DRAFT_v1.md` and `antigravity_replay\a100_run_stage2_minute.py` (1,079 lines).
Nothing was run and nothing was scored.

**Verdict: NOT READY.** The design is sound and most of it is correct, but five fixes are needed before the owner approves the
PREREG and launches.

## Correct
1. **Label causality** (`build_stage2_triple_barrier_events`, lines 86-212):
   - **Barrier scale:** `h_atr` = the previous day's ATR(14) x sqrt(60 / 390), known before the open.
   - **Entry and exits:**
     - entry at the open of bar m+1;
     - stop checked before the target on each bar; the stop fills at the worse of the open and the stop;
     - target checked on the bar's close, then a market exit at the next open;
     - the time / session-flat exit at `min(entry + 60, flat)`, filled at the next open.
   - **Skipped and late minutes:** halted minutes are skipped at m AND at m+1; no entries in the last 10 minutes.
   - **Costs:** $0.009 + $0.02 per share round trip.
   - **Session times:** the flat time is 15:58 on full sessions and 12:58 on early closes.
   - **Look-ahead:** the cut-2020 label rebuild matches.
2. **Nesting.** All of the following run inside each split's 6 training years:
   - the HMM (row 569, forward filter);
   - the column drop;
   - uniqueness weights over minute windows;
   - the inner year folds (purge + 1-session embargo);
   - feature selection on folds disjoint from calibration;
   - the Platt calibration and the threshold pick (on inner OOF only).

   The same K8 28-split / 7-path CPCV as Stage 1.
3. **Random benchmark** (lines 306-395): random entry minutes from the same candidate pool, with the same count per year and the
   same long / short mix. The replay uses the same exits, one position at a time, and the $100k rails (daily loss, open risk, the
   drawdown cut).
4. **Trial ledger:** N = 428,546 + 8 (Stage 1) + 4, with `--prior-trials` defaulting to 8.

## Must fix before approval
1. **The stop / target anchor differs between the labels and the replay.**
   - The labels anchor at the actual fill, `open[m+1]` (lines 159-160).
   - `Stage2MinutePolicy` anchors at bar m's CLOSE (lines 286-289).
   - So a replayed trade can exit at a different minute and price from its own label. The parity check (3 trades, fast vs
     engine) does not test this.

   Fix: set the stop and target from the fill price in the engine (pass the distances, not prices). Then add a label-vs-engine
   parity test on at least 1,000 random label events: the same exit minute, and the exit price within $0.01, for both sides.
2. **The entry-bar stop is ignored, which is optimistic.**
   - Both the labels (line 165) and the engine (`engine.py:627`) start stop checks at bar m+2, so a stop touched inside the entry
     bar after the open fill is ignored.
   - With stops of about 0.4 of the daily ATR, this matters.
   - The draft text says "j >= m+1", which does not match the code.

   Fix (conservative, in both places): after the fill, if the entry bar's low (long) or high (short) reaches the stop, assume the
   stop was hit, at the stop price plus slippage.
3. **The Holm family does not match the text.** The code tests a family of one (`holm_bonferroni([p_cl])`, driver line ~120);
   the draft says "jointly across all models scored". Recommended: the family = {Stage-1 B, Stage-1 E, Stage-2}, m = 3, using
   Stage 1's p-values from its summary file, and say so in the PREREG.
4. **The network component depends on the hardware.** `_fit_torch_mlp` (lines 425-433) silently returns None without torch /
   CUDA; train2 has neither. The fitted model would then differ from the pre-registered "LogReg + LightGBM + ResMLP" without
   anyone being told. Fix: either
   - run on a CUDA machine and make the runner STOP if CUDA is unavailable; or
   - pre-register the CPU ensemble (no MLP).

   This is the owner's choice of hardware.
5. **Every decision must be journaled (owner's rule).** The path replays run with `record_all_decisions=False` (lines 862, 884).
   Save:
   - for every decision minute on all 7 paths: date, minute, p_long, p_short, threshold, action, reason;
   - the full L1-L9 engine journal for path 0, at least.

## Minor
- **Feature-selection text:** the PREREG says MDA, but the code ranks by LightGBM gain / L2 coefficients (inside training,
  fine). Align the text.
- **Design constants:** stride 5, H 60, SL 1.0x, TP 1.5x, margin 0.04, top_k 48 and the 4-value threshold grid are fixed before
  any result, which is correct. Under the owner's rule for unknown numbers, a later search over them is new trials and must be
  added to the ledger.
- **Early closes:** labels exist only on the 7 early closes that `MarketWorld` keeps. The other 8 are skipped, the same as in the
  replay, which is consistent.

## Owner decisions needed after the fixes
1. Approve the PREREG text (with Holm m = 3).
2. Choose the hardware: the A100 with the network, or train2 CPU without it.
3. Give the launch word.

## RE-AUDIT after Antigravity's fixes (22 Nov 2026, ~21:35 AEST): PASS (read-only; nothing run or scored)
1. **Anchor.**
   - `OrderIntent.stop_dist / target_dist` (`engine.py:48-49`) are turned into the stop and target at the ACTUAL fill
     (`engine.py:365-377`).
   - `Stage2MinutePolicy` passes distances (runner lines 455-456).
   - The labels anchor at `open[m+1]`. They now agree.
2. **Entry-bar stop.**
   - The labels loop from `j = k_ent` (runner line 301).
   - Engine Step 2b checks `m_val >= entry minute` (`engine.py:644-645`). On the entry bar `min(open, stop)` is the stop price,
     and the STOP leg pays its slippage, which is conservative.
   - B / E (entries at the close) are unaffected, which agrees with the 8 / 8 calibration still matching.
3. **Parity test** (runner lines 1344-1425): a real engine replay of 600 long + 600 short non-overlapping label events. It
   asserts the same entry and exit minute, the same reason, and an exit price within $0.01. It deliberately includes entry-bar
   stops and early closes. Reported 1,200 / 1,200 exact.
4. **Holm m = 3** {Stage-1 B, Stage-1 E, Stage-2}, using Stage 1's real p-values from `stage1_filter_summary_v1.json` (B 0.00636,
   E 0.05592). `--stage1-summary` is required.
5. **Hardware.** `--hardware` is required.
   - `a100_gpu` stops hard without torch / CUDA (lines 129-142, 636-643).
   - `train2_cpu` is the pre-registered LogReg + LightGBM ensemble.
6. **Journal.** Every decision minute on all 7 paths is saved, plus the full L1-L9 journal for path 0
   (`record_all_decisions=True`, lines 1136-1159).
7. **PREREG text** matches the code:
   - split-gain ranking;
   - frozen design constants, with any later sweep counted as new trials;
   - entry-bar stops;
   - Holm m = 3;
   - strict N = 428,558;
   - the holdouts stay sealed unless all 3 gates pass AND the owner authorizes.

**Still the owner's:** approval of `PREREG_STAGE2_DRAFT_v1.md`, the hardware, and the launch word. Before a train2 run, the
updated `engine.py` and `a100_run_stage2_minute.py` must be synced, and `--verify-stage2` re-run there.
