# PREREG A17c: the two tree gaps as forward paper books (SPY-only tree; tree with the bar sequences)

**Status:** plan, written and committed before the first run. Claude, A-line, 2 Dec 2026.
**Owner:** "Make sure gaps will be run" (about 15:45 AEST, 2 Dec 2026), after Claude named two gaps in the A16 model set that Antigravity's review had found.

## 1. What this is
- A16 ran its tree model only on the four-symbol pool and only with the 70 values at the decision bar. Two versions were never run:
  - **Book TS: the same tree on SPY rows only.** One change from arm T: the training rows.
  - **Book TQ: the same tree with the bar sequences.** One change from arm T: the inputs. It gets the 48 context values plus all 24 one-minute bars (12 values each) and all 8 five-minute steps (10 values each), 416 values, the same tensors the network reads.
- **They are run forward only.** The owner's freeze (no design chosen on 2022 to April 2026) stands, so neither is scored on those years. Nothing is known about how they would have done there, and nothing will be computed.
- Everything else is arm T's recipe unchanged: LightGBM settings, 5 seeds (101-105), volatility-scaled target with the 9-cent hurdle, one model per action. No setting was tuned for these books.
- Paper only, free data, train2 CPU, no Modal. Books T (A17) and S (A17b) are not changed.

## 2. The models that are saved
- Script `ag_a17c_final_tree_gaps_train2_v1.py`, using the fit / save / predict functions of `ag_a17_final_tree_train2_v1.py` (whose save / load path was proven against A16 in A17).
- Train to 31 Oct 2025; early stopping and the threshold quantile on Nov 2025 - Apr 2026, by the same rule as books T and S. Nothing after 30 Apr 2026 is read. For book TS the training rows, the early-stopping rows and the target's scaling use SPY rows only (as arm S did).
- Reading the validation months for early stopping and the quantile is part of the recipe and is the only use of old data. No walk-forward result is produced.

## 3. Trade rule, data, ledger, counted days
- As A17 sections 3, 4 and 7. Same forward feature file. Ledgers `a17_fwd/a17ts_forward_*` and `a17_fwd/a17tq_forward_*`, append-only with mismatch logs, written by the same daily cron script after books T and S.
- Warm-up scores from 2 Nov 2026. **Counted from the first New York session that opens after the model files are saved and their hashes committed** (2 Dec 2026 if that is before 09:30 New York, else the next session).

## 4. Checks
- **No hindsight:** already covered. Book TS reads the 70 decision-bar values checked in A17; book TQ reads the sequence tensors checked in A17b. Both checks found all 12 frozen-future cases identical.
- **Feed parity** (Yahoo bars against moomoo bars on 20-25 Nov, scored by each saved model, no outcome read): a book whose score correlation with cleaned volume is below 0.99 does not start, and the finding is reported.

## 5. How they are judged
- The same reads, pass rule and fail rule as A17 section 8, each book on its own counted days.
- **Four books now (T, S, TS, TQ), stated before any result:** the chance that one of four passes by luck is about four times that of one. A pass earns only the next stage (paper on real option quotes). Every read shows all four side by side.
- **What the two new books can answer, and how:** TS against T (does SPY-only training help the tree?) and TQ against T (do the bar sequences help the tree?), each by the paired day-by-day difference on the same counted days. That comparison is sharper than either book's own mean, because both books trade the same days; it is still slow at about one trade a day.

## 6. Cost
- None. About one hour of train2 CPU once, then a few seconds a day.

## 7. Amendment before any forward day exists (2 Dec 2026, about 16:27 AEST; owner: "I approve dont undertrain")
- The first fit of book TQ ran into arm T's cap of 400 trees on most of its models (for example 384 to 400 on four of six actions), so the early-stopping rule (stop after 30 rounds without a better validation loss) never got to decide. With 416 inputs the tree needs more rounds than with 70.
- **Change, for book TQ only:** the cap is raised from 400 to 2000 trees. Everything else is unchanged, and the early-stopping rule now sets the length. The first fit is discarded; no forward day was scored with it.
- This uses the validation loss only, which the recipe already used. No trade result on 2022 to April 2026 is computed.
- **Not changed:** arm T (the frozen design keeps its 400 cap, as scored in A16; a few of its models also end near the cap, which is part of what was frozen) and book TS (its models stop well below the cap).

## 8. Amendment before the first counted session (2 Dec 2026): books TS and TQ each need t of at least 2.5 for a forward pass (arm T keeps 2.0), and the comparison with the no-model benchmark is after cost. Full text: `PREREG_2026-12-02_ag-a17d-control-plain-reversal_v1.md` section 5. Each book now starts through its own start file (`a17_fwd/model/start_<book>.json`, first counted day inside), written when its hash and feed-parity figure are committed.
