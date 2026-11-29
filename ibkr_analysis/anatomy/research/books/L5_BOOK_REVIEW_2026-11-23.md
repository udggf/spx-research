# Layer 5 book review against today's diagnosis (Claude, 23 Nov 2026; owner: "check layer 5 improvement from research books")
**Sources reviewed:**
- `research\books\BOOKS_L5_trade_plan.md` (12 methods);
- `research\books2\BOOKS2_L5_trade_plan.md` (36 methods: Natenberg, Grimes, Chan, Sinclair, Bulkowski, Davey, Tharp, Carver,
  Lopez de Prado, Dalton);
- `research\books2\BOOKS2_L5_natenberg_v1.md`;
- `research\papers\PAPERS_L5_instrument.md`.

**Today's diagnosis** (`SPEC` 23 Nov, P2 saved predictions): direction AUC is about 0.55 overall, but 0.51-0.52 on small-move
decisions (6 bp) and 0.57-0.58 on big-move decisions (64 bp). The shortfall is coin-flip days diluting the score, plus weak direction
information overall.

## What the L5 books offer, by status
| Book method | What it does | Status here |
|---|---|---|
| 5B.29 Lopez de Prado meta-labelling | ML filter on an exogenous primary signal | DONE: Stage 1 (B / E filter) and C1 / C1b take-skip; failed |
| 5B.11 Chan conditional parameter optimisation | Parameters chosen by regime | DONE in effect: the strategy-menu chooser; failed (trend / fade < 0.5) |
| 5B.19 / 5B.25 Bulkowski pattern qualification | Pattern size / throwback / regime-tertile rules | DONE at L4 identification; no money |
| 5B.1 / 5B.7 Natenberg; 5B.15 Sinclair | Options-vs-shares gate; market-relative VRP | DONE in effect: P1 (straddle vs implied); 0.50-0.53 |
| 5B.20-5B.22 Davey; 5B.26 Carver; 5B.31 / 5B.33 Lopez de Prado | Validation: monkey tests, CPCV, DSR, PBO | IN USE in our gates |
| **5B.34 Dalton "markets to stay out of"** | **Mandatory stand-aside on non-trend / non-conviction days**, judged after the initial balance (10:30) | **NOT TESTED; directly targets the coin-flip days** |
| 5B.35 Dalton information-opportunity law | Enter immediately on one-timeframing drive days; resting limits at value on rotational days | Not tested. Execution (L7) and money, not AUC |
| 5B.32 Lopez de Prado bet sizing | Size = 2 N(z) - 1 from model confidence | Not tested. Money, not AUC (small bets on low-confidence calls) |
| 5.3 hysteresis entry / exit bands | Separate entry and exit thresholds | Not relevant to hold-to-close decisions |

## The one book method that fits the diagnosis: Dalton stand-aside filters (5B.34)
**Book rules** (Mind Over Markets 2nd ed., pp. 265-269), judged after the initial balance (10:30). Stand aside if:
- **Filter 1, non-trend day:** narrow initial balance (`IB_Rel` <= 0.65 of its 20-day median) AND no range extension beyond the
  initial balance AND a low volume pace (<= 0.70 x its 20-day median).
- **Filter 2, non-conviction day:** the open auction is inside the previous value area AND the market rotates without
  one-timeframing (the book also asks for no buying or selling tails; not available as a column).
- **Filter 4, pre-news:** only 2018+ calendar data, so leave it out (coverage).

**Available causal columns (Antigravity Wave 1B, audited):**
- `L2_dalton_ib_width_atr`, `L2_dalton_ib_ext_up_atr`, `L2_dalton_ib_ext_dn_atr` (from 10:29);
- `L1_dalton_open_rel_prev_va`, `L1_dalton_open_type` (from 09:59);
- `L1_dalton_intraday_1tf_30m`, `L3_dalton_rot_factor_30m` (30-minute marks);
- session volume from the base block (for the pace).

**Why it fits:** these filters are the book's ex-ante way to skip the days that end as small moves, exactly where our model is a coin
flip (0.51-0.52).

**Cheapest honest test (not run):**
- Apply the book gate, with its thresholds fixed in advance, to P2's SAVED out-of-sample predictions at rows >= 10:30.
- Compare the AUC on kept rows with 1,000 random subsets of the same size (the control).
- No model refit; counted as 2 trials (two heads).
- **Prior:** if the gate selects bigger-move days, kept-row AUC could rise toward 0.56-0.58. 0.60 is possible but not likely.
- **Pairing:** it can sit beside Antigravity's model-based gate (predicted move size from the 0.81 volatility model) in one
  pre-registration.

## Money-side book methods (they do not move AUC)
- **5B.32 bet sizing:** with the owner's bar on AUC, sizing cannot pass the bar. It would matter only in a money test.
- **5B.35 trade location:** the same; an execution change.
