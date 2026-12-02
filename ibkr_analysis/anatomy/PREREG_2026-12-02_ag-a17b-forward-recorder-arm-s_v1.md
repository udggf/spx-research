# PREREG A17b: second forward paper book, arm S (the SPY-only network of A16), beside arm T

**Status:** plan, written and committed before the first run. Claude, A-line, 2 Dec 2026.
**Owner:** "Go" (about 14:40 AEST, 2 Dec 2026) to recording the SPY-only network as a second forward book. Antigravity reviewed the idea read-only and agreed, with one condition (section 5).

## 1. What this is
- **Not a new design and not a re-ranking.** Arm S was one of the five arms of A16. A16's freeze rule picked arm T; that rule had no cost gate, and with one it would have picked arm S. The stored A16 numbers cannot rank S above T or T above S (S's newest fold is +49.06 / +11.54 / -0.40 cents across its three seed groups). The rule is not rewritten. Both are now recorded on new days.
- Nothing is scored on 2022 to April 2026 beyond what the saved recipe itself needs (section 2). May-Oct 2026 stays sealed exactly as in the A17 plan, section 3.
- Paper only. Free data. train2 CPU. No Modal cost.
- **The A17 book (arm T) is not changed in any way.**

## 2. The model that is saved
- Script `ag_a17b_final_net_train2_v1.py`. It takes the training function of `ag_a16_modal_moe_v1.py` as text and runs it unchanged (only the dataset path, and the trained weights are returned). Arm "S": SPY rows only, batch 512, 8 passes, best pass by validation loss, seeds 101 to 112.
- Next walk-forward step, the same as arm T in A17: **train to 31 Oct 2025; early stopping and the threshold quantile on Nov 2025 - Apr 2026.** Nothing after 30 Apr 2026 is read. Same limits as stated in A17: that window was already used once in A16, and the model is seven months old on its first forward day.
- **Hardware difference, stated now:** A16 trained on an A100; this trains on train2's CPU. The starting weights are the same for a given seed but the batch order differs, so a CPU model is a fresh draw from the same recipe, not a copy of an A16 model.
- **Check before the forward models are written:** fold 5 / seed 101 is retrained on the CPU and compared with A16's stored predictions for that fold on SPY rows. The CPU run's score correlation with the stored seed 101 must be no more than 0.05 below the correlation between the stored seeds 101 and 102 (two A100 runs of the same recipe). Otherwise stop and report.

## 3. Trade rule, data, ledger
- The same as A17 sections 3, 4 and 7: same bar store, same forward feature build (`fwd_SPY.npz`), same rolling 60-day quantile threshold (none before 20 days), 70% seed agreement, one open at a time, at most 2 a day.
- Score per action = the model's value output plus 25 times its action probability, as the A16 scorer reads the network.
- Own ledger files: `a17_fwd/a17s_forward_days.csv`, `a17s_forward_trades.csv`, `a17s_forward_summary.json`, append-only with a mismatch log. Run by the same daily cron script, after arm T's step.

## 4. Counted days
- Warm-up scores from 2 Nov 2026, never counted (as arm T).
- **Counted from the first New York session that opens after the 12 model files are saved and their hashes are committed.** If that is before 09:30 New York on 2 Dec 2026 (00:30 AEST, 3 Dec), arm S counts from 2 Dec like arm T; otherwise from the next session. The date is written into the scorer before the commit, not after a result.

## 5. Checks on the network's own inputs (Antigravity's condition)
The A17 checks covered arm T's 70 values at the decision bar. The network reads 24 one-minute bars and 8 five-minute steps. Both checks are repeated on those sequences before the first counted day (`ag_a17b_checks_train2_v1.py`):
- **No hindsight:** the same 12 frozen-future cases; the full input tensors of each decision (24 x 12, 8 x 10 and the 48 context values) must be identical. Any difference: the book does not start.
- **Feed parity:** 20-25 Nov built from Yahoo bars (cleaned volume) and from moomoo bars, scored by the 12 saved models. If the score correlation is below 0.99, the book does not start and the finding is reported. The raw-volume figure is reported beside it.

## 6. How it is judged
- The same reads, pass rule and fail rule as A17 section 8, applied to this book on its own counted days.
- **Two books, stated now:** with two books the chance that one passes by luck is higher than with one. A pass on either earns only the next stage (paper on real option quotes), and the read will show both books side by side.
- The same arithmetic applies: at about one trade a day the early reads cannot tell +13 cents from zero.

## 7. Cost
- None. About one to two hours of train2 CPU once, then a few seconds a day.

## 8. Amendment before the first counted session (2 Dec 2026): this book needs t of at least 2.5 for a forward pass (arm T keeps 2.0), and the comparison with the no-model benchmark is after cost. Full text: `PREREG_2026-12-02_ag-a17d-control-plain-reversal_v1.md` section 5.
