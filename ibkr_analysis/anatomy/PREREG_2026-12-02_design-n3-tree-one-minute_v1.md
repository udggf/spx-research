# PREREG design N3: the honestly scored tree deciding at every one-minute close. One change to N1, same gate

**Status:** plan, committed before the dataset is built or anything fitted. Claude, 2 Dec 2026, about 23:30 AEST by the server clock. train2 CPU only.
**Owner (2 Dec, late):** "Try 1m tree if 5m interested, if diff shows" (try a one-minute tree beside the five-minute one and see whether it differs). Covered by the same night's instruction to carry on with the tree work.
**Nearest earlier test:** A11 (1 Dec) decided every minute, with a network and the old scoring; A12 moved to five-minute decisions to cut overlapping rows and did not lose anything measurable. A one-minute tree with the honest target and exits has not been run.

## What N3 is
- **N1 exactly** (real cents in volatility units, squared error, cap at the 99.8th percentile, four exit styles a side, the within-day band, 68 inputs with day-level bands, five seeds, the same folds, the same null run, the same gate G) **with one change: a decision at every one-minute close from 09:45 to 15:40** (about 356 a day, was 72).
- Dataset: `ag_n1m_dataset.npz`, built by a copy of Antigravity's N1 prep in which only the five-minute filter is switched off. Allowed rows only, asserted as in N1.
- **Integrity check before any fit:** every row of the one-minute file that falls on a five-minute close must equal the same row of the N1 file exactly (inputs, outcomes, exit minutes). The N1 file passed Antigravity's no-hindsight test; identical rows inherit it, and the other minutes go through the same code.
- **Two settings scale with the number of rows a day, stated now:** the rows-a-leaf minimum starts at 7,500 (five times N1's 1,500, so a leaf still covers about as many days), with the same audit of 30 distinct days; and incomplete days (a missing minute bar) are left out of the null run's shuffle, which needs equal days.
- The entry rule is unchanged: score in the top 2% of the previous 60 sessions and above 9 cents, one position at a time.

## What is judged
1. Null run: must find nothing. 2. Gate G, as N1: 30 trades in each test year, mean above the 9-cent cost, 3 of 4 years positive, t at least 1.5.
- **"A difference shows"** is answered by the gate itself and by two numbers beside N1's: trades in the four test years (N1: 13) and their mean (N1: -103 cents).
- If G passes: final models frozen, no reserved-year read without the owner. If G fails: logged, no further variant.

## What I expect, said first
- **G most likely fails (about one chance in ten of a pass).** The one-minute rows are five times as many but mostly repeat the five-minute ones (outcomes overlap almost entirely), so the tree has little more to learn from; with honest scoring it has found almost nothing to predict. More decisions a day do give more chances for a score to clear 9 cents, so the trade count should rise above 13; I do not expect those trades to be better.
- Cost: about an hour of prep and one to three hours of fitting on train2 CPU.

## Amendment 1 (2 Dec 2026, about 23:40 AEST by the server clock; BEFORE the dataset was finished and before any N3 fit)
**Owner:** "1m version should be same as cross market; the key I wanted to say is check possibility of re-entering any minute rather than every 5m."
1. **N3 now carries the 42 cross-market columns as well,** so it is N2 at one-minute decisions and the like-for-like comparison is N2 (five-minute, cross-market) against N3 (one-minute, cross-market). The columns are recomputed at every one-minute decision by `n3_xmkt_1m_train2_v1.py` with the same arithmetic as cycle A15; on every (date, minute) the A15 file also holds they must be identical, or nothing is fitted. 110 inputs.
2. **The question to answer is his:** does being able to enter, and to re-enter, at any minute help. On the one-minute grid the entry rule already allows it (a new trade may start at the first decision at or after the previous exit, which is now any minute). Reported for it, beside the gate: how many entries fall off the five-minute marks and their mean; how many are re-entries within 5 minutes of the previous exit and their mean; the same for later entries the same day; and N2's figures on the same lines.
3. Nothing else changes: the same null run, gate G, rows-a-leaf start of 7,500 and leaf audit. The queued chain was stopped before it had run anything and replaced.
- **Expectation, unchanged:** a pass is unlikely (about one chance in ten). The re-entry lines may show a difference in the count of trades; with trade counts this small a difference in their mean will not be readable.

## Stage 0 result and Amendment 2 (3 Dec 2026, 00:26 AEST by the server clock): the null run FAILED its rule; the run is stopped; a diagnostic is defined before it is run
- **Checks before the fit: both PASS.** Every one-minute row on a five-minute mark equals the N1 file exactly; the cross-market columns are identical on all 106,272 shared moments.
- **Null run (one shuffle, test year 2024):** with the 9-cent bar 72 trades on 25 days, **+48.2 cents, t 2.57: outside two standard errors, so FAIL by the written rule.** Without the bar 112 trades, +18.3 cents, t 1.13: inside. The gate was not run.
- **What I can and cannot say about it:** I can find no way for a shuffled outcome to reach the inputs, and 72 trades on 25 days with very large single outcomes (80% are the runner, 41 of the 72 are re-entries within 5 minutes on the same days) make one shuffle a noisy test. But the earlier null runs on the same shuffle were also positive with the bar (N1 +39 cents on 15 trades, N2 +33 on 47), so I do not wave it through. One shuffle cannot tell a leak from chance; several can.

**Amendment 2, written before any of it is run:**
1. **The null run is repeated with new shuffles and nothing else changed:** ten new shuffles on the five-minute cross-market configuration (N2), then six new shuffles on the one-minute configuration (N3). Only the shuffle seed differs.
2. **Reading, fixed now, on the with-bar check of the one-minute configuration** (the six new shuffles and the original, seven in all; a shuffle with fewer than 30 trades is counted as inside):
   - **CHANCE** if the average t of the seven is between -0.76 and +0.76 (two over the square root of seven) AND at most two of the seven are beyond 2 either way.
   - **BIAS** otherwise.
3. **If CHANCE:** the gate is run once, at the lowest priority, and its result is reported as "run under amendment 2". **If BIAS:** N3 stays stopped, and the pipeline's null is biased, which would also put N1's and N2's gates in doubt (both failed anyway); the cause is then looked for before anything else is fitted.
4. The ten five-minute shuffles are reported as the null distribution of the pipeline itself; they decide nothing here.
- This amendment is made after seeing a result and without the owner (asleep) or Antigravity. It replaces one noisy draw by seven with a mechanical rule, nothing irreversible follows from it, and no reserved year is read. It is flagged for both of them in the morning.

**Amendment 2, run details fixed before the first new shuffle (3 Dec 2026, 00:40 AEST by the server clock):**
- Shuffle seeds: one-minute 101-106, five-minute 201-210. The fit script gained one switch (`N1_NULL_SEED`, default the old seed) and the gate accepts the amendment-2 verdict file in place of the single null run; nothing else in it changed (two-line diff).
- Order: the six one-minute shuffles run first, then the reading, then the gate if CHANCE, then the ten five-minute shuffles. This is for the clock only (the nightly recorders start at 20:00 UTC); the shuffles are independent, so the order cannot change any number.
- A shuffle with fewer than 30 trades: counted as inside for the "beyond 2" count, as written. For the average the plan did not say what it contributes, so both readings are computed (its own t, and zero) and CHANCE needs both inside the limit: the stricter reading.
- Scripts: `n3_am2_chain.sh`, `n3_am2_verdict_train2_v1.py`.

## RESULT (03:49 AEST 3 Dec 2026 by the server clock): amendment 2 read CHANCE; gate G run once under amendment 2: NO PASS
**Amendment 2 reading (seven one-minute shuffles, with the 9-cent bar):** original 72 trades, t 2.57; the six new shuffles (seeds 101-106) made 0, 0, 0, 0, 1 and 0 trades. Average t 0.37 (limit 0.76), one of seven beyond 2 -> CHANCE by the written rule. Caution: the rule was met mostly because six shuffles did not trade at all with the bar, so the with-bar check carries little information; the without-bar check is the fuller one and is clean: 112 to 337 trades a shuffle, t +1.13, +0.99, -0.99, +0.80, +0.81, +0.22, -0.81 (average +0.31, none beyond 2). No sign of a leak.

**Gate G (real outcomes, cents before the 9-cent cost unless said):**
| test year | trades | days | mean | t |
|---|---|---|---|---|
| 2022 | 0 | 0 | - | - |
| 2023 | 25 | 4 | -14.5 | -0.46 |
| 2024 | 81 | 30 | +22.5 | 1.31 |
| 2025 (to 19 Nov) | 96 | 30 | +44.4 | 0.96 |
| pooled | 202 | 64 | +28.3 (+19.3 after cost) | 1.18 |
- Conditions: 30 trades each year NO (0 and 25); pooled mean above cost yes; 3 of 4 years positive NO (2); t at least 1.5 NO. **NO PASS. No models frozen. Reserved years not read. By the plan: no further variant.**
- Fragility: the whole after-cost total (+3,902 cents) is negative (-1,458) without the two best days.

**The re-entry question (owner: "check possibility of renetering ajy minute rather than every 5m"), descriptive, from the gate trades:**
- 160 of the 202 entries were at minutes off the five-minute marks: +31.3 cents, against +17.0 on the 42 entries on the marks.
- First entry of a day: 64 trades, -55.9 cents. Re-entry within 5 minutes of an exit: 98 trades on 29 days, +33.4 cents (85 of them within one minute: +18.2). Later entries the same day: 40 trades, +150.6 cents.
- Against the five-minute tree with the same inputs (N2: 162 trades, -35.4 cents): paired by day over the 100 days either traded, the one-minute tree was +111 cents a day better after cost, t 1.53. The difference is almost all 2025 (N2 -8,396 cents, N3 +3,394).
- Reading: the direction agrees with the owner's own record (the first call often fails, the quick re-entry is where the money is), but every split here was looked at after the result, rests on 29 to 64 days and on two very good days, and none reaches two standard errors. It is a lead, not a finding.

**The ten five-minute shuffles (finished 04:39 AEST 3 Dec; they decide nothing):** without the bar, t = -1.96, +2.67, -0.69, +0.36, -0.19, -0.05, +1.58, +1.56, -1.07, -1.47 and the original +0.16: average +0.08, so the pipeline is not biased. But the spread is about 1.4 where 1.0 is expected (one of eleven beyond 2, another at -1.96): the day-clustered t of this pipeline is somewhat generous, so a gate t should be read as roughly 1.4 times smaller (N3's 1.18 is nearer 0.85). With the bar, five of the ten made no trade; the other five were between -0.84 and +0.61.
