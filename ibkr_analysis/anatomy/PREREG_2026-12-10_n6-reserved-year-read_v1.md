# PREREG: one read of the reserved year with the frozen N6 model (v1)

Written 10 Dec 2026 (Brisbane), before any reserved-period bar is opened for N6. **Owner, 10 Dec 2026:** asked "Read the reserved year
(2 Dec 2025 - 25 Nov 2026) with frozen N6, yes or no?", answered **"Yes"** (after: "I think it's a pity that we gave up on the N6
interaction result ... there's some potential that I can see still being useful"). On 3 Dec the owner had chosen "dont read 2 yet" and
Antigravity had advised against reading it (`AG_REAUDIT_2026-12-03_n6-part2-freeze_v1.md`); this decision replaces that one.

## What is read, and what is not
- **The model:** N6 exactly as frozen, `n6_out/frozen_v1/` (sha256 `357a0660ee412bc8ba96049295c71e1e7b894bbc2a1b0a32e30ef0e8d47bdac2`),
  the chart model alone (`PLAN_2026-12-03_n6-chart-led-interaction-design_DRAFT_v1.md` sections 15-20). Nothing is refitted, changed or
  tried in another form. The input path is the audited forward path (`n6_fwd_prep_train2_v1.py`, `n6_fwd_score_train2_v1.py`, parity
  PASS exact), with only its reserved-period guard opened for this read, by an explicit flag, once.
- **The sessions:** every SPY session from 20 Nov 2025 to 2 Dec 2026 (the whole reserved gap between the frozen fit's data and the
  forward record) that has 180 or more one-minute bars (the forward rule D-S3), from the stored SPY one-minute bars. Half days as the
  forward code treats them.
- **The rule, exactly the forward rule:** one SPY position at a time; call target or put target, whichever scores higher; entry when that
  score is above zero and at or above the 98th percentile of the scores of the previous 60 scored sessions of this stretch; the first 20
  sessions of the stretch are scored and not traded; 9 cents charged a trade; result in cents of SPY, as the gate.
- **Honest note on prior use:** a different model (scorecard S3, 2 Dec 2026) was read once on 2 Dec 2025 - 25 Nov 2026 and failed. N6 was
  designed, gated and frozen without any of this period; for N6 it is unseen. Calendar 2021 stays closed.

## Words (fixed now)
- **CONFIRMED** (the rule drafted on 3 Dec, plan section 18): the reserved stretch's mean after cost is above 0 AND the weekly bootstrap
  one-sided p on the after-cost result of all of N6's unseen trades pooled (the 907 gate trades of 2022 - 19 Nov 2025 plus this stretch's
  trades) is at most 0.025.
- **NOT CONFIRMED:** otherwise. **CONTRADICTED** (said as a stronger word): the stretch's whole 95% range of mean after cost is below 0.
- Shown, not gated: the stretch alone (mean after cost, se, weekly bootstrap p, t by day); by quarter; calm / normal / volatile days (the
  ledger's `u`); the S1 (u >= 1.3) and S2 (11:00-12:59) slices; the ten best and worst days and the total without the two best days;
  long-call vs put-target split; the same-minute random-day permutation (10,000 draws, after cost, as corrected by Antigravity).
- Shown, not gated: **the stretch's trades as real SPY options**, by the rules of `PREREG_2026-12-03_n6-gate-trades-as-real-options_v1.md`
  (contract, timing check, trade prices; bid / ask where the held quote files cover the day), if option data for the period is on train2;
  if not, said so.

## Power and expectation (written first)
- The gate gave +9.0 cents after cost, se 6.0 on 907 trades. A stretch of about 230 traded sessions has a se of roughly 12 cents, so the
  stretch alone cannot show +9 cents (power about 20%); the pooled rule can only pass if the stretch is at or above the gate's level.
  The builder computes the power of the CONFIRMED rule by resampling the gate's own trades (true mean +9.0 and true mean 0) before the read.
- My expectation: NOT CONFIRMED is the most likely word (about 70%); CONFIRMED about 20-25%; CONTRADICTED about 10%.

## Before the read
- The build path is checked on the parity sessions (10-19 Nov 2025) again with the flag in place: identical to the forward parity.
- Rehearsal on the gate's own trades: the scorer of this read, fed the gate trades as if they were the stretch, reproduces the gate's
  pooled numbers; with outcomes replaced by a coin it does not say CONFIRMED in 20 seeds more than once.
- Independent review (Claude reviewer, not the builder): GO needed. Then one read under nohup, a start marker, result read-only with the
  hashes of the frozen model and of every script.

## After the read, whatever it shows
- The forward record continues unchanged. A CONFIRMED word leads to a written plan for real-option paper trading of N6, not to money.
- Bug clause: a defect found after the read is written here with its effect; the read is redone only if the defect changes which
  sessions, scores or trades are used, and both results are shown.

## Build, power and rehearsal (10 Dec 2026, about 18:00 AEST; builder: Claude). The read itself has NOT been run
Script `n6_reserved_read_v1.py` (sha256 `7bcbd20c1aae01ff`, after Amendments 1 and 2; earlier builds `59fe3c2b0eafc18b`, `aac1b596747035da`), modes `prep | power | rehearse | read`, on train2 in `~/mm/ag_work/`.
Outputs in `~/mm/ag_work/n6_reserved/` only; the forward ledger `n6_fwd/`, the forward scripts and the cron line were not touched
(checked: file times unchanged). No stretch outcome, trade or P&L was computed or looked at.

**How the forward code is reused, not recoded.** The script applies exact text replacements (each must match exactly once) to the
audited forward scripts, as `n6_fwd_prep_train2_v1.py` itself does to the N1 builder. Build: the forward prep's bar path (moomoo to 25 Nov
2026, then the Yahoo store, the early-close and vendor-boundary fixes) is unchanged; only the window (start and end), the guards, the
output folder and the generated-file name change. Score: the forward scorer's head (frozen-model hash check, `predict_units`,
`spy_bars`, `inputs_from`) and its own `parity` and `forward` branches run from its text, with the folder, file names and date asserts
changed. Statistics: `cr1_t`, `week_of`, `stats` and `FOLDS` are taken from `n6_gate_train2_v1.py`; the weekly bootstrap is the gate's
line. The guard opens only with `N6_RESERVED_READ=1`, only in `prep` and `read`; `power` and `rehearse` refuse to run with it set.

**Sessions found (prep).** 259 SPY sessions of 180+ bars, 20 Nov 2025 - 2 Dec 2026, 18,612 decision rows:
- 255 from the moomoo monthly files `~/mm/in/moomoo/1m/SPY/2025-11 ... 2026-11.parquet` (used to 25 Nov 2026);
- 4 from the Yahoo store `~/mm/ag_work/a17_fwd/yahoo_SPY_1m.parquet`: 27 Nov 2026 (196 bars, a half day cut at 13:00, 36 decisions),
  30 Nov, 1 Dec and 2 Dec 2026.
- Every weekday without a session is an NYSE holiday (11); no day has bars but fewer than 180.
- The first 20 sessions (20 Nov - 18 Dec 2025) are warm-up; **239 counted sessions from 19 Dec 2025**.
- The moomoo half days 28 Nov 2025 and 24 Dec 2025 hold 390 bars (padded after 13:00), as every moomoo half day did in development.
  24 Dec 2025 is a counted session.
- `prep` wrote no outcome: the outcome simulation is cut out of the generated code (only the function's definition remains), and the
  inputs file holds only `X1m, X5m, Xctx, day_start_rth, dec_dt, dec_entm, dec_gk, dec_tm`. Two prep runs gave the same inputs file
  (sha256 `350542e8d5ac730a`). File: `n6_reserved_sessions_results_v1.json` (each session's date, bars, vendor and inputs hash).

**Parity: PASS, exact.** 10 - 19 Nov 2025 built through the reserved build path (with the flag set, and through the forward bar path
rather than the development loader the forward parity used): 576 rows on 8 days, largest difference 0 in the 20 inputs, the volatility
unit and the 8 outcomes; 0 exit minutes differing; 0 on the 360 reference predictions. Identical, key by key, to
`n6_fwd_parity_results_v1.json`. File: `n6_reserved_parity_results_v1.json`.

**Power of the CONFIRMED rule** (`n6_reserved_power_results_v1.json`). The gate's 890 counted sessions form 186 ISO weeks (weeks
without a trade included). Weeks are drawn with replacement until they cover the stretch's 239 counted sessions (259 - 20). The trades'
after-cost results are shifted to the true mean. The rule is then applied with the 907 real gate trades fixed in the pool. 2,000 draws
each, 10,000 bootstrap draws inside each.

| true mean after cost | P(CONFIRMED) | P(stretch mean > 0) | P(pooled p <= 0.025) | P(CONTRADICTED) | median pooled p | trades (5-95%) | sd of stretch mean |
|---|---|---|---|---|---|---|---|
| +9.0 cents | **21.3%** | 78.6% | 21.3% | 0.5% | 0.057 | 246 (215-278) | 12.3 |
| 0 | **6.0%** | 50.6% | 6.0% | 4.6% | 0.108 | 246 (217-276) | 12.6 |

As written above: the stretch alone has a se of about 12 cents, and power at +9 is about 21%. **With a true mean of 0, the pooled rule
says CONFIRMED 6.0% of the time, not 2.5%.** The gate's +9.0 (p 0.084) is fixed in the pool and lifts it. This is the double-counting
Antigravity warned of on 3 Dec. It does not change the rule, which is written above; a CONFIRMED word carries a false-positive rate of
about 6%, not 2.5%.

**Rehearsal of the primary (9-cent) word: PASS on all six checks** (`n6_reserved_rehearse_results_v1.json`, `n6_reserved_rehearse_v1.log`; no stretch data read). The rehearsal as a whole now FAILS on Amendment 1's coin check; see the note at the end.
1. The 907 gate trades fed as the stretch reproduce the gate's pooled numbers exactly: the gate's `stats` dict identical; weekly
   bootstrap p 0.0842 (stretch alone, and pooled with an empty stretch); +9.00 after cost, se 6.02, t 1.50 by day, 1.38 by week;
   +5,197.4 without the two best days; the ten best days 101.8% of the total.
2. The corrected day permutation (counted sessions only, no cost on the permuted side) on the gate trades: after-cost p 0.0228 against
   Antigravity's 0.0257 (10,000 draws each, different random numbers); before cost 0.0001.
3. Coin outcomes (the gate trades as the stretch, each after-cost result given a random sign, same size), 20 seeds: CONFIRMED once
   (seed 5016, stretch mean +10.5, pooled p 0.004), CONTRADICTED once, NOT CONFIRMED 18 times. Within the limit of one, but at it;
   consistent with the 6% above.
4. Start marker and read-only result, in a temporary folder: the first marker is created, a second is refused; the result is mode 444,
   writing to it is refused, a second result is refused, the content is unchanged.
5. The option code on a synthetic chain (made-up prices, no real price read): the timing check finds shift 0; the contract, entry and
   exit prices and both results equal the hand values; days without data are counted as not covered.
6. The read's own scoring code, run on seen days 1 Aug - 19 Nov 2025 in a temporary folder: 78 sessions scored, 58 counted, 62 trades,
   all on counted days, one position at a time, every entry at or above its day's bar and above 0, after cost = result - 9, words and
   all shown items computed, option inputs (entry and exit minute, SPY at entry) built. These days are in-sample for the frozen fit, so
   this checks the mechanics only; no result was kept.

**Option data on train2 for the shown re-pricing** (file lists, schemas and date ranges only; no price read):
- `~/mm/in/owner_spy_chain_20251103_20261030/options/`: OPRA cbbo-1m for every SPY strike and expiry, one row per contract per minute
  (bid / ask at the minute stamp, plus the last trade's time, price and size). 250 days, 3 Nov 2025 - 30 Oct 2026; 30 Oct ends at 09:26
  New York.
  - **It has a file for every stretch session from 20 Nov 2025 to 29 Oct 2026: 236 of 259, and 216 of the 239 counted.** 234 of these files run to 16:00. On the two half days (28 Nov and 24 Dec 2025) the file ends just after the 13:00 close. A trade counts as covered when its day's file runs past its exit minute (rule fixed in the script after the first count, before any price was read).
  - **Not covered: 30 Oct - 2 Dec 2026 (23 sessions), and any trade that exits after the last stamp of its day (the moomoo half days are padded with bars to 16:00).**
  - Its README warns that it is not a fresh sample: the old 0DTE bot was tested on these quotes, and SPY minute prices for Nov 2025 -
    Jul 2026 were opened on 24 Nov 2026 for playbooks B and E.
- `~/mm/in/hf_spy_options/hf_spy_options_2025.parquet`: one-minute option trade bars (no bid / ask), through 31 Dec 2025. It covers only
  20 Nov - 31 Dec 2025 of the stretch. Not used: the chain holds those days with both trades and quotes.
- `~/mm/in/opra_e_holdout/`: OPRA cbbo for a fixed list of overnight contracts (plan E) on 10 days, two of them in the stretch (21 Nov
  2025, 23 Mar 2026). Not usable for these trades.
- `~/mm/in/opra_0dte/` ends in 2023.

**[fill] choices made by the builder** (none was tried against any stretch outcome):
1. *Build window.* The forward prep's window was given an end (2 Dec 2026) as well as a start. Parity runs through the same forward
   bar path, not through the development loader.
2. *Vendor.* As the forward code treats it: moomoo to 25 Nov 2026, then Yahoo for the last 4 sessions. Antigravity's 3 Dec note had
   asked for moomoo only in a confirmation file; this PREREG names the audited forward path, so the forward path is used.
3. *Seeds.* 20261203 (the gate's) for the pooled bootstrap, the stretch-alone bootstrap and the permutation. The rehearsal reproduces
   the gate's p exactly with it.
4. *CONTRADICTED.* The 95% range is the mean after cost +- 1.96 x the day-clustered se. That is the convention of the gate's
   "+9.0 +- 6.0". The week-clustered se is shown beside it. The word needs at least 2 trades.
5. *Permutation.* As Antigravity corrected it: counted stretch sessions only, a random permutation of those days, the outcome of the
   same action at the same minute on the mapped day, a missing minute counted 0 and divided by all trades (as the gate did), no cost on
   the permuted side. p = share of draws with mean(permuted) >= mean(real) - 9.
6. *Shown bands.*
   - calm u < 0.8, normal 0.8 to 1.3, volatile u >= 1.3, as in the 3 Dec option re-pricing;
   - S1 u >= 1.3, and S2 decision hour 11 or 12, as in `n6_fwd_slices_train2_v1.py`;
   - quarters are calendar quarters.
7. *Options.*
   - Only the owner chain is used, for the days it covers in full (manifest's last stamp at or after 16:00 New York).
   - **A** (trade prices): the last trade in [m - 4, m) New York before the entry and before the exit minute (rule 3 of the 3 Dec
     prereg, read from the chain's last-trade fields).
   - **B**: buy at the ask and sell at the bid, the last quote stamped within the 3 minutes up to the minute. No **C**, since B covers
     every priced trade.
   - Contract: the expiry on the trade day if listed, else the nearest later one within a week. The strike nearest SPY at entry among
     strikes that traded in [entm - 4, entm).
   - Timing check on the first 40 trade days: the ATM call's mid against SPY. Shift 0 is expected, because the stamps mark the end of
     the minute like the SPY bars; any other shift stops the option part.
   - Trades on days not covered are counted and their SPY result is shown. Any error in the option part is recorded, and the word does
     not depend on it.
8. *Power resampling* as described above. Gate weeks of counted sessions are drawn whole until they reach 239 sessions, so a draw holds
   about 241 sessions.
9. *Coin.* The random sign is put on the after-cost result. This is the harder version: true mean 0 after cost, not -9.
10. *Before the read.*
    - The read refuses unless `n6_reserved/REVIEW_GO.txt` exists (the independent reviewer's GO).
    - Parity, prep, power and the rehearsal must have passed with the same script hash.
    - No stretch score may be stored yet.
    - The read rebuilds the stretch with outcomes and stops unless every input array equals prep's and every session's inputs hash
      equals the one in the session list.
    - Then the start marker (exclusive create), the forward scorer's own loop, the words, the shown items, the options, and the result
      `n6_reserved_read_result_v1.json`, mode 444, with the hashes of every script, the frozen model and every output. Outputs are made
      read-only.
    - The house guard `holdout_2021.refuse` is not called on this path (the forward prep had already replaced it by window asserts);
      the reserved guard is `N6_RESERVED_READ`.
11. *Command for the read, after the GO:*
    `cd ~/mm/ag_work && N6_RESERVED_READ=1 nohup ~/mm/venv/bin/python -W ignore n6_reserved_read_v1.py read > n6_reserved/read.log 2>&1 &`

## AMENDMENT 1 (10 Dec 2026, Claude; before the read, no stretch score exists): a secondary word at the cost of SPY shares
**Why.** N6's 9-cent cost was set as an option-like cost. `RESEARCH_2026-12-10_deep-research_small-edge-option-structure_v1.md`
(outside evidence, unverified figures) and our own `NOTE_2026-12-10_sc6-long-rows-mes-and-shares-look_v1.md` put a SPY share round trip
at about 1 cent of spread plus commission and fees, about 1.5-2 cents a share. The primary word stays exactly as written (9 cents).
**Added, secondary, declared now:** the same CONFIRMED / NOT CONFIRMED / CONTRADICTED words computed with a cost of **2 cents** a trade
instead of 9 (pooled gate trades re-costed at 2 cents as well), reported beside the primary word and named "SHARES-COST word".
It cannot change the primary word. Trading N6 as SPY shares is outside the workbench's v1 scope (SPY options only, CLAUDE.md) and would
be a separate owner decision; the secondary word only says whether that route is worth his decision.

### Amendment 1 as built (10 Dec 2026, about 18:10 AEST; builder: Claude). The read has NOT been run
Script sha256 `aac1b596747035da`. `read` now also computes the SHARES-COST word: the same `words()` function, stretch and gate trades
at 2 cents a trade, seed 20261203. It is printed and stored beside the primary word and cannot change it. Prep was re-run (inputs file
sha256 `350542e8d5ac730a` again, parity exact again); the 9-cent power and rehearsal numbers above are reproduced exactly.

**Power, both words** (`n6_reserved_power_results_v1.json`; 2,000 draws each, as above):

| word | true mean after cost | P(CONFIRMED) | P(stretch mean > 0) | P(pooled p <= 0.025) | P(CONTRADICTED) | median pooled p |
|---|---|---|---|---|---|---|
| primary, 9 cents | +9.0 | 21.3% | 78.6% | 21.3% | 0.5% | 0.057 |
| primary, 9 cents | 0 | 6.0% | 50.6% | 6.0% | 4.6% | 0.108 |
| SHARES-COST, 2 cents | +16.0 | **92.2%** | 92.2% | 96.3% | 0.0% | 0.002 |
| SHARES-COST, 2 cents | 0 | **49.3%** | 49.4% | 69.8% | 2.9% | 0.014 |

**Rehearsal of the SHARES-COST word:**
- **1b PASS.** The gate trades at 2 cents reproduce correctly: +16.00 after cost (+18.0 - 2), se 6.02 (unchanged), t 2.66 by day and
  2.45 by week, total +14,509.1. The weekly bootstrap p is 0.0053, the same by both routes: the stretch alone, and pooled with an
  empty stretch.
- **3b FAIL.** With coin outcomes the word says CONFIRMED in **7 of 20 seeds** (allowed: 1).

**What this means.** At 2 cents the 907 gate trades alone already have weekly p 0.0053. Pooled with them, any stretch whose mean is
above 0 almost always passes p <= 0.025. The SHARES-COST word therefore says CONFIRMED about half the time when the stretch's true
mean is 0: 49.3% by the power run, 7 of 20 by the coin. As written, it measures the gate trades, not the stretch. By this PREREG's own
rehearsal rule it fails, so `rehearse` reports FAIL. `read` refuses to start until the rehearsal passes, so **the read is blocked until
the owner decides**. Nothing was changed to make it pass. Two ways open to him, neither applied:
- (a) keep the SHARES-COST word, labelled as failing its rehearsal, and let the read go on the primary rehearsal alone;
- (b) judge the SHARES-COST word on the stretch alone (stretch mean at 2 cents above 0 AND the stretch's own weekly bootstrap p at most
  0.025). Its power and coin rate would be computed before the read.

## AMENDMENT 2 (10 Dec 2026, Claude; before the read, no stretch score exists)
1. **SHARES-COST word, redefined (the builder's option b).** Amendment 1 pooled the gate trades re-costed at 2 cents; those alone are
   already significant (p 0.0053), so the pooled word confirmed a coin stretch 7 times in 20 (rule allows 1). It measured the gate, not the
   stretch. Replaced by a word on the **stretch alone**: SHARES-COST CONFIRMED when the stretch's mean after 2 cents is above 0 AND its
   own one-sided weekly bootstrap p is at most 0.05; CONTRADICTED when its whole 95% range is below 0; NOT CONFIRMED otherwise. Its power
   (true mean +16 and 0) and coin rate (at most 1 CONFIRMED in 20) are computed and rehearsed before the read. Still secondary; the
   primary word is unchanged.
2. **Half days.** The moomoo files pad half days to 390 bars. On a half day of the stretch no decision is taken after 12:59 and no trade
   is held past 13:00 (a trade still open at 13:00 exits at the 12:59 bar's close), the same effect as the forward fix D-S1. Applies to
   28 Nov 2025 (warm-up) and 24 Dec 2025 (counted) and any other half day in the stretch; logged with the count of trades affected.
3. **Said plainly, not changed:** the primary word's false-CONFIRMED rate measured by the builder is 6%, not 2.5%, because the pooled rule
   counts the gate's own result (the double counting Antigravity warned of). The primary rule stays as drafted on 3 Dec and approved; the
   stretch-alone result is shown beside it and is the cleaner read.

### Amendment 2 as built (10 Dec 2026, about 18:20 AEST; builder: Claude). The read has NOT been run
Script sha256 `7bcbd20c1aae01ff`. Prep, rehearse and power were re-run with it; the outputs are in the committed json and log files.

**SHARES-COST word, stretch alone.** `shares_word()`: the stretch's results at 2 cents a trade; CONFIRMED when the mean is above 0
AND the stretch's own one-sided weekly bootstrap p (the gate's line, seed 20261203) is at most 0.05; CONTRADICTED when mean + 1.96 x
the day-clustered se is below 0. The gate trades take no part in it. `read` stores it as `words_shares_cost`, beside the primary word.

**Half days.** The forward code's D-S1 does NOT already cover the moomoo half days: it drops bars after 13:00 only on a fixed list of
Yahoo-era dates (27 Nov 2026, 24 Dec 2026, 26 Nov 2027). The moomoo files pad 28 Nov 2025 and 24 Dec 2025 to 390 bars, so before this
amendment those days had decisions to 15:40 and holds to 15:54 on bars after the close. The fix adds the two dates to D-S1's own list,
in the build (wrapper) and in the scorer's `spy_bars`, so it is D-S1's mechanism unchanged. On every half day no bar after the
13:00 close exists: the last decision is at 12:55 (decisions are on 5-minute marks and need two later bars), and a trade still open exits
at the close of the last bar, the minute 12:59-13:00 (moomoo stamp 13:00 = m 780, the "12:59 bar" in start-of-minute terms).
- Decisions: 28 Nov 2025 72 -> 39 (last 12:55); 24 Dec 2025 72 -> 39 (last 12:55); 27 Nov 2026 unchanged at 36 (already cut by D-S1,
  last 12:40). Total 18,612 -> 18,546 (66 decisions removed). Bars on the two moomoo half days: 210.
- Because the indicators' windows count bars, the inputs of 47 later sessions changed (the first is 28 Nov 2025 itself); every session
  before 28 Nov 2025 is unchanged. New inputs file sha256 `e1b54409fb2d29a8`. Parity (10 - 19 Nov 2025) is still exact (identical to
  the forward parity json).
- Trades affected: they cannot be counted before the read, because no outcome exists yet. `read` logs, for each half day, its decisions,
  its last decision minute, its trades, the trades exiting at the 13:00 close and the latest exit. It stops if a half-day decision falls
  after 12:59 or a hold runs past 13:00. 28 Nov 2025 is a warm-up session; 24 Dec 2025 and 27 Nov 2026 are counted.
- The half-day dates are NYSE's published 13:00 closes; `exchange_calendars` is not on train2 to cross-check them.

**Power, both words** (`n6_reserved_power_results_v1.json`; 2,000 draws each; the stretch's 239 counted sessions are unchanged):

| word | true mean after cost | P(CONFIRMED) | P(stretch mean > 0) | P(p at most its alpha) | P(CONTRADICTED) | median p |
|---|---|---|---|---|---|---|
| primary, 9 cents, pooled with the gate, alpha 0.025 | +9.0 | 21.3% | 78.6% | 21.3% | 0.5% | 0.057 |
| primary, 9 cents, pooled with the gate, alpha 0.025 | 0 | 6.0% | 50.6% | 6.0% | 4.6% | 0.108 |
| SHARES-COST, 2 cents, stretch alone, alpha 0.05 | +16.0 | **42.8%** | 92.2% | 42.8% | 0.0% | 0.081 |
| SHARES-COST, 2 cents, stretch alone, alpha 0.05 | 0 | **5.3%** | 49.4% | 5.3% | 2.9% | 0.509 |

**Rehearsal: PASS on every check** (`n6_reserved_rehearse_results_v1.json`):
- The six primary checks are unchanged (gate reproduced exactly, p 0.0842; coin 1 of 20).
- 1b: the gate trades at 2 cents through `shares_word` give +16.00, se 6.02, t 2.66 by day, total +14,509.1, and p 0.0053 by both
  routes. The word is CONFIRMED, identical between the function and `analyse`.
- 3b: coin outcomes (seeds 6001-6020, the same coin vectors as for Amendment 1), SHARES-COST word on the stretch alone: **CONFIRMED 0
  times in 20** (allowed 1).

Amendment 1's blocking note above is superseded: the rehearsal passes, so the read now waits only for the independent review GO
(`n6_reserved/REVIEW_GO.txt`).

## AMENDMENT 3 (10 Dec 2026, Claude; before the read, no stretch score exists): a NON-CALM word, computed from the read's own trade list
**Why.** `RESEARCH_2026-12-10_deep-research_n6-model-improvement_v1.md` (outside evidence; owner upload) ranks first an ex-ante volatility
gate: N6's score is in volatility units while its cost is fixed in cents, so calm sessions cannot clear the cost. On the already-seen gate
trades (descriptive only): calm (u < 0.8) 501 trades +7.1 cents before cost, normal 237 +19.6, volatile 169 +48.1; cents per unit of u
positive in all four years (2022 19.6, 2023 6.8, 2024 27.5, 2025 24.9). `u` = the decision row's volatility unit / the frozen training
median (`n6_fwd_score_train2_v1.py` line 113), an input known at the decision, so a u filter is ex-ante.
**Added, secondary, declared now (no change to the read harness, which stays as reviewed):** after the read, a short script reads
`n6_reserved` trades (with their `u`) and computes the **NON-CALM word**: the stretch's trades with u >= 0.8 (the builder's band, fixed in
the build section before this amendment), 9 cents a trade, stretch alone: CONFIRMED when the mean after cost is above 0 and the one-sided
weekly bootstrap p is at most 0.05; CONTRADICTED when the whole 95% range is below 0; NOT CONFIRMED otherwise. It treats the filter as a
slice of the frozen rule's trades (a calm-day trade is dropped, not replaced), which is what the rule would trade only if a calm entry
never blocks a later non-calm one within a session; the number of sessions where that happens is reported.
**Power (my estimate now, gate non-calm trades resampled by week to the stretch's expected size, about 184 trades, 400 draws):** 39% if
the true mean is the gate's +22.5 cents after cost; 5.5% false CONFIRMED at a true mean of 0.
**Three words are now read (primary, SHARES-COST, NON-CALM).** None changes another; the primary stays the decision word as approved.

## Before the read (10 Dec 2026): review GO (`REVIEW_2026-12-10_n6-reserved-read_v1.md`, 0c7d572, no blocking defect)
- N7 fixed: the NON-CALM word is `n6_reserved_noncalm_v1.py`, sha256 `ac303b1c5e2ea5f2923a098ece613696b402c157df099d81b2f6f409cb2cee16`;
  seed 20261203; boot_p / se_cluster / week_of copied verbatim from the read; u taken at full precision from `scores/<date>.npz`; it refuses
  to run before the read's result exists; self-test on made-up data passed (planted non-calm edge CONFIRMED, calm CONTRADICTED). u is a
  day-level input (constant within a session), so no calm trade can block a non-calm entry; the script checks and reports this.
- N1 done: sha256 of every reused script and the gate trades equals the rehearsal record (`n6_reserved_rehearse_results_v1.json["scripts"]`).
- N3 noted: on 27 Nov 2026 the Yahoo store lacks 12:46-13:00, so that day's last decision is 12:40 and an open trade exits at 12:46.
- N2 noted: the start marker is created before the rebuild; a build failure uses up the read (the stricter order). Then: REVIEW_GO.txt,
  one read under nohup with N6_RESERVED_READ=1, then the NON-CALM script.

## RESULT (10 Dec 2026, read 08:27-08:28 UTC on train2; `n6_reserved_read_result_v1.json` and `n6_reserved_noncalm_result_v1.json` read-only; copies in `n6_reserved_out/`)
**Primary word: NOT CONFIRMED.** Stretch (239 counted sessions, 19 Dec 2025 - 2 Dec 2026): 219 trades on 128 days, **-1.2 cents a trade
before cost, -10.2 after the 9-cent cost** (se 10.4 by day; 95% range -30.6 to +10.2; weekly bootstrap p 0.85). Pooled with the 907 gate
trades: 1,126 trades, +5.3 cents after cost, weekly bootstrap p 0.171 (needed 0.025). Not CONTRADICTED (range reaches +10.2).
**SHARES-COST word (2 cents, stretch alone): NOT CONFIRMED** (-3.2 cents a trade; p 0.85-level). **NON-CALM word (u >= 0.8, 9 cents,
stretch alone): NOT CONFIRMED** (93 trades, -10.1 cents, weekly bootstrap p 0.70). u was constant within all 259 sessions (no blocking).
Shown, not gated:
- Day permutation (same minutes on other stretch days, 10,000 draws): before cost p 0.48, after cost p 0.87. **The entries did no better than
  the same minutes on random days** (the gate had p < 0.001 before cost).
- By quarter after cost: 2025Q4 -43.5 (5), 2026Q1 -6.1 (61), Q2 -8.1 (59), Q3 +7.3 (50), Q4 -35.1 (44).
- Day types: calm 126 trades -10.4; normal 87 -4.9; volatile only 6 trades (-84.9). Median u traded 0.74: a calm year, unlike 2022 / 2025.
- S1 (u >= 1.3) 6 trades -84.9; S2 (entered 11:00-12:59) 54 trades +13.8 (se 25.6, t 0.54).
- Calls 182 trades -7.0, puts 37 -26.1. Ten best days +3,485, ten worst -4,441; total -2,243.6; without the two best days -3,612.
- As real same-day options (owner chain, 188 of 219 trades covered): at trade prices +0.12% of premium a trade (se 3.9), at bid / ask
  -1.13% (se 3.8): about break-even, no edge.
- Half days: 24 Dec 2025 two trades, none past 13:00; 28 Nov 2025 and 27 Nov 2026 none.
**Reading.** N6's timing skill did not carry into the reserved year: before cost it made about nothing, and its entries were no better than
the same minutes on random days. The gate's result came from the volatile years (2022, 2025); 2026 was mostly calm, and the edge per unit
of volatility that the gate trades showed (positive in all four years) is not there either (before-cost mean -1.2 cents). The pooled rule's
known 6% false-confirm rate did not matter.
**Next.** The frozen N6 forward record continues unchanged (owner's 3 Dec rule; nothing is refitted). The next tests use new information,
not more price-pattern models: the SPX dealer-gamma state from the Databento open-interest history (2016-2022), then forward with the
moomoo SPX recorder.
