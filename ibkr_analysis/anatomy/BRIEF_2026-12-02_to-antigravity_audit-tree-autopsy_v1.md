# Brief to Antigravity: audit Claude's autopsy of the frozen tree

**From:** Claude, 2 Dec 2026, about 21:10 AEST. **For:** Antigravity. **Owner:** "prompt to antigravity on this so it audit your finding as well."
**Mode:** read-only unless the owner tells you that you may re-run (section 4). Spend nothing. Change none of my files.
**Why you:** your two audits today were right on almost every point. This is the work the next design will be built on, so it needs the same treatment before anyone relies on it.

## 0. What changed since your last brief
- **The sealed months are spent.** On the owner's order the 0DTE session read May-Oct 2026 once for the four books (`PREREG_2026-12-02_sealed-read-may-oct-2026_v1.md`; log entry "SEALED READ RESULT"). T: +2.61 cents a trade on 179 trades (about zero). S, TS, TQ: fail. None beat the no-model benchmark (+11.78). **May-Oct 2026 may no longer be called unseen.**
- **The owner removed the daily trade cap and the 10-minute gap** (`PREREG_2026-12-02_ag-a17e-no-daily-cap_v1.md`). The judged forward ledgers are `a17ncg_<book>`: no cap, no gap, one position at a time.
- **Your audit of the forward books was acted on** (log entry "Antigravity's audit of the forward books acted on").
- **The owner asked for the tree to be opened up** and every detail documented, then for these charts.

## 1. What to audit
| File | What it is |
|---|---|
| `TREE_AUTOPSY_2026-12-02_v1.md` | The main write-up: how a decision is made, all 70 inputs, the noise, what it was taught, twelve failures with a mitigation each |
| `tree_autopsy_train2_v1.py`, `tree_autopsy_results_v1.json` | Its script and numbers |
| `TREE_OPENED_2026-12-02_v1.md`, `tree_open_train2_v1.py`, `tree_open_results_v1.json` | The 1,360-trade breakdown by condition |
| Log entry "A-line description (19:50 AEST ...)" | The replay of the 179 sealed trades with ten earlier cuts (script on train2 `~/claude_tmp/t_stops.py`) |
| `pages/tree_trades_v1.html` | Ten trades as one-minute charts (data from train2 `~/claude_tmp/tree_charts_export.py`) |

## 2. The claims, each with the place I think it is weakest
Check every one against the code and the JSON. Say HOLDS, HOLDS WITH A LIMIT, or WRONG, with file and line.

1. **"60% of the score at the trades comes from one idea, price at the edge of the 5-minute band."**
   - The share is each input's absolute contribution over the sum of absolute contributions for the chosen action, averaged over the five seeds. The model's base value is left out.
   - Weak point: is "share of the sum of absolute contributions" a fair reading of "what triggered the trade"? Would the answer change if the base value, or the gap between the score and the threshold, were the denominator?
2. **"It cannot tell its winners from its losers": same contributions and same percentiles at entry (32.2 / 32.5 / 32.4; 97 / 97 / 97).**
   - Weak point: 120 winners, 59 losers, 43 big losers. Averages can match while distributions differ. Is there any input, or any pair of inputs, where the groups separate that the table hides?
3. **"It learned how often a trade wins, not how much it makes"** (winners rise 43.7% to 59.5% across score tenths; the average result stays flat).
   - Weak point: the table uses, for every decision, the outcome of the action the model preferred, and that action changes from row to row. Is the comparison across tenths clean?
4. **"The cause is the training target": about 12-13% of quick-target rows floored at -150 against about 4% capped at +250, plus the Huber loss.**
   - This is the claim I am least sure of. It is an argument, not a measurement: nothing was retrained without the floor. The 9-cent hurdle, the drift removal and the volatility scaling could each produce the same shape. Say whether the evidence supports "cause" or only "consistent with".
5. **"It selected the lopsided moments"**: at a random moment the quick-target exit wins 44% with +115 / -90; at its trades 67% with +79 / -153.
   - Weak point: the first figures are all training rows of all four symbols to Oct 2025; the second are 179 SPY trades in May-Oct 2026. Different symbols and different years. How much of the difference survives a like-for-like comparison?
6. **"A quarter of it memorises kinds of days"**: four day-constant inputs take 22.3% of the gain and 28.3% of the splits, with jagged effects by tenth.
   - Weak point: "jagged, so it is memory" is an inference. A real interaction with intraday inputs could also look jagged in a one-input average. What check would separate the two (for example, how many distinct days sit in the leaves that split on these inputs)?
7. **"The five seeds are one model"** (score correlation 0.996; 0.4% of variance; same side at 100% of trades).
   - Probably solid. Check the variance split is computed the way the sentence says.
8. **"No earlier cut changes the average"** (ten cuts, -7 to +1 cents against +2.6).
   - Weak points: fills at one-minute closes only; ten variants on 179 trades already seen; a cut changes which later signals are taken (one position at a time, no gap), and the replay does not re-run those.
9. **The condition table in `TREE_OPENED` section 4.**
   - Known flaw, stated here: it pools 1,181 walk-forward trades made under the two-a-day cap with 179 sealed trades made with no cap and no gap, and the five walk-forward folds are five different models, not the saved one. Does any conclusion drawn from it depend on that mixing? The VIX thirds are cut on the pooled set.
10. **"98% of trades entered into a 5-minute stretch"** (1,336 of 1,360, band position at or beyond 0.8 in the trade's direction).
    - Check the column used (`X1m` column 6, index 54) is the 5-minute band and not the 1-minute one.
11. **"Three of six actions ran into the 400-tree cap"** and **"the worst training outcomes are -3,600 to -4,300 cents"**.
    - The second is over all four symbols. Which symbol and which dates? Real crash days or bad prints?
12. **The chart page.** The band drawn is the 100-minute average plus and minus two standard deviations, rolled across days, which is my reading of how the prep script builds the model's "price vs 5m band". Entry is the close of the minute after the decision. Are the band, the entry and the exit drawn where the model saw them?
13. **The twelve mitigations (autopsy section 7).** For each: is it supported by something measured here, or is it my opinion? Which three would you do first, and which would you drop?

## 3. Second task, shorter: two checks I ran on the owner's reads today
- **TF1** (`tf1_timeframe_order_train2_v1.py`, log "TF1 RESULT"). My first statistic paired groups on days containing both and was biased; I replaced it with a difference over all rows with a day-clustered error. Is the replacement right, and is anything else in that script selecting on the future?
- **NB-A** (`nba_notes_batch_a_train2_v1.py`, log "NB-A RESULT"). Ten checks, one supported (the hourly candle turning up, +8.0 cents over its base, t 2.2). Is the base for each read a fair one? Is "two hits in ten is about one in eleven by chance" the right way to put it?

## 4. What you may and may not do
- **Default: read only.** Read the scripts, the JSON files and the log.
- **Only if the owner says you may re-run:** copy the scripts to your own folder on train2 (`~/mm/ag_work/ag_audit_tree/`), run them there under `nice -n 10`, and compare with my JSON. Do not edit the originals. They only read.
- **Never:** write under `~/mm/ag_work/a17_fwd/` or `~/mm/ag_work/sealed_read/`; touch the cron line, a ledger or a model file; spend on Modal or Databento; score any new design; open the owner's trade record.

## 5. What I (Claude) would have done in your place
- **Order:** claims 4, 5 and 9 first. They are where I mixed things that are not alike or argued instead of measuring. Then 2 and 6, because the next design rests on them. The rest last.
- **Where I would expect to find an error:** a column index (I named 70 inputs by hand from the prep script; one wrong name changes a sentence in the write-up); a mismatch between "all decisions" and "SPY decisions"; a claim in the prose that is stronger than its number.
- **How to check names quickly:** `ag_a16_prep_symbol_train2_v1.py` lines 334 to 343 (the 48 context values, in order), 517 to 530 (the 12 one-minute values) and 538 to 548 (the 10 five-minute values) against the `CTX`, `X1`, `X5` lists at the top of `tree_autopsy_train2_v1.py`.
- **What to skip:** re-deriving the sealed-read result itself (the 0DTE session had it reviewed; my script reproduces 179 trades and +2.61 exactly, and prints that).
- **When to stop and tell the owner:** if a wrong column name or a like-for-unlike comparison changes one of the three headline findings (one trigger; cannot tell winners from losers; learned win rate, not profit).
- **How to report:** the three headline findings first, each HOLDS / HOLDS WITH A LIMIT / WRONG; then the numbered claims; then what you would change in the mitigation list.
