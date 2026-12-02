# PREREG A17: forward paper recorder for the frozen tree model (arm T of A16)

**Status:** plan, written and committed before the first run. Claude, A-line, 2 Dec 2026.
**Owner:** "Go" (about 12:20 AEST, 2 Dec 2026) to the proposal "start it on the Yahoo feed without the quote logging and add the quotes once OpenD is up".

## 1. What this is
- It is **not a new design.** A16 froze arm T (gradient-boosted trees). This step only saves that model and records what it does on new days.
- No choice is made on 2022 to April 2026. May-Oct 2026 stays sealed (section 3 says exactly how its bars are touched).
- Paper only. No orders, no broker, no money.

## 2. The model that is saved
- Script `ag_a17_final_tree_train2_v1.py`. Same recipe and settings as `ag_a16_tree_train2_v1.py` (70 inputs, four symbols pooled, one model per action, seeds 101-105, the volatility-scaled target with the 9-cent hurdle).
- It is the next walk-forward step: **train to 31 Oct 2025; early stopping and the threshold quantile on Nov 2025 - Apr 2026** (SPY rows, 70% seed agreement, quantile grid 0.926 / 0.951 / 0.970 / 0.985, picked by the A16 scorer's own rule). Nothing after 30 Apr 2026 is read.
- Limit, stated now: in the backtest each test window began right after its validation window. Here the model is seven months old on its first forward day, because the sealed months may not be used to refresh it.
- **Check before the model is written:** fold 5 / seed 101 is retrained, saved and reloaded; the reloaded model must reproduce the A16 prediction file to within 0.10. Otherwise stop.

## 3. Data (all free)
- **SPY one-minute bars:** the moomoo history on train2 (ends 25 Nov 2026), then Yahoo's public chart endpoint, fetched daily (`ag_a17_fetch_bars_train2_v1.py`). Yahoo bars are converted to the moomoo convention (bar end time, New York). Where both have a bar, moomoo is used. A stored day is never overwritten.
- **Feed check before the first run** (`ag_a17_feed_check_train2_v1.py`): price difference and bar-time alignment on the days both sources have; Yahoo volume is multiplied by one fixed factor (the median moomoo / Yahoo ratio on those days) so the volume inputs stay in the training units. The result is logged whatever it is.
- **VIX daily close:** the training file to its last date, then the CBOE public file.
- **The sealed months.** A December day's inputs need earlier prices (for example the 250-day average). So the bars of May-Oct 2026 are read **only as price history behind later days**. No input row, score, trade or outcome is built for any day in May-Oct 2026: rows start on 2 Nov 2026 and the scorer stops if it sees an earlier one.
- **Dividends:** if the feed check shows the moomoo history is not dividend-adjusted, nothing is done (training had the same). If it is adjusted, the next SPY ex-dividend date (about 18 Dec 2026) will leave a step of about 0.3% between history and new bars; that is logged as a known limit and fixed before that date.
- Features come from the **unchanged A16 feature code**: `ag_a17_forward_prep_train2_v1.py` reads the A16 prep script and changes only the file list, the date range, the VIX file and the output name.

## 4. The trade rule (unchanged from A16)
- Decisions at each 5-minute close from 09:45 to 15:40. Score = the five seeds' average; a trade needs 70% of seeds on the same side.
- Enter when the score is at or above the chosen quantile of all scores on the previous 60 scored days (no trade until 20 days exist). One position at a time, at most 2 a day, 10 minutes between an exit and the next entry.
- Entry at the close of the minute after the decision; exit by the action's own style; flat by 15:55.

## 5. Warm-up and counted days
- Scores are built from **2 Nov 2026** so the rolling threshold has its 20 days. Those days are warm-up and never counted.
- **Counted days start on 2 Dec 2026** (New York date): the first session after the freeze was committed (`95ebd73`, 11:26 AEST 2 Dec = 20:26 New York, 1 Dec).

## 6. No-hindsight check (before the first counted day)
- The recorder builds each day after its close, so an input must not depend on anything after its decision minute.
- `ag_a17_nohindsight_check_train2_v1.py`: 12 decisions on 3 warm-up days are rebuilt with the future frozen (later days removed, later bars of the day made flat with zero volume). All 70 inputs must be identical to the normal build.
- **If any input differs, the recorder does not start,** and the finding is reported: it would mean the A11-A16 feature code looked ahead.

## 7. The ledger
- `a17_fwd/a17_forward_days.csv` (every day, trades or not) and `a17_fwd/a17_forward_trades.csv`. Append-only: a day is written once, on the first run after its close.
- Every later run recomputes old days and only reports a difference (`a17_forward_mismatch.log`). The ledger is never rewritten.
- Daily run by cron on train2 at 22:12 and 23:12 UTC, Monday to Friday (`ag_a17_daily_train2_v1.sh`). About two minutes of CPU at low priority. A missed week loses days (Yahoo keeps 7 sessions of minute bars); lost days are logged, not filled.

## 8. How it is judged (written before any forward result)
- **Unit:** cents of SPY move a trade. Cost reference: 9 cents a trade (1.3% of the 1DTE at-the-money premium, measured in A11-A16). Real option quotes are not logged yet (section 9).
- **Reads:** after every 60 counted trading days. The design is not changed between reads.
- **Forward PASS:** at a read with at least 250 trades, the mean is at or above +12 cents, the day-by-day t is at least 2.0, and the mean is above zero without the best 5 days. A pass earns the next stage (paper on real option quotes), not money.
- **Forward FAIL:** at a read with at least 120 trades the mean is below zero with t at or below -1.0; or at a read with at least 250 trades the mean is below +9 cents.
- **What this can and cannot show, stated now.** A trade's standard deviation is about 173 cents. At about one trade a day, 60 days give a standard error near 22 cents, so the first reads cannot tell +13 cents from zero. A t of 2.0 at a true +13 cents needs about 730 trades (about three years); at 250 trades it needs about +22 cents. So this recorder is slow by arithmetic. What it gives early: a check that the model behaves on new days as it did in the backtest (trade count, sides, exit styles), a warning if it is clearly negative, and the base for mid-price fill logging.

## 9. Not in this step
- **Live option quotes and mid-price fills** (review item 7, second half): need moomoo OpenD on the laptop, which the owner logs in to. Added when it is up.
- QQQ, IWM, DIA: not recorded (the bars are read on SPY).
- The Databento option-chain line (review item 8): separate, needs the owner's yes to the exact amount.

## 10. Cost
- None. Free data, train2 CPU only, no Modal.

## 11. Amendment after the feed check, before any forward score (2 Dec 2026, about 13:00 AEST)
The feed check (section 3) found two things the one-factor volume rule did not cover. Both rules below were set from the feed comparison only (no outcome was read) and are in `clean_volume` of the fetch script.
- **Prices agree:** mean close difference 0.1 to 0.5 cents on the four common days; bar times line up. The moomoo history is not dividend-adjusted, so nothing is done for dividends.
- **Volume differs on about 3% of bars.** Yahoo counts the opening auction in the 09:31 bar (moomoo shows 13% to 28% of it) and large block prints inside the day (55 to 760 times a normal bar; moomoo shows a normal bar). Otherwise the two agree bar for bar (median ratio 1.000).
- **Rule added:** the 09:31 bar is multiplied by 0.184 (the median of the four days). Any other bar except 16:00 that is above 40 times the median of the previous 20 cleaned bars is set to that median (in the moomoo history 99.9% of bars are under 20 times). The raw value is kept in the store.
- **A stored day needs 180 bars** (the feature code's own rule for a valid day), not 200: the half day of 27 Nov has 197 bars on Yahoo (its last 14 minutes are missing there).
- **Parity test added** (`ag_a17_feed_parity_train2_v1.py`): the four common days built from Yahoo bars and from moomoo bars, scored by the frozen model.
