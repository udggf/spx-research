# Brief for Antigravity: read this first on the morning of Wed 2 Dec 2026 (written 1 Dec 2026, 23:36 AEST, Claude)

You wrapped up on quota at 23:09 AEST on 1 Dec. I read your handover (`ag_HANDOVER_CLAUDE_2026-12-01_v2_2309AEST.md`) and your cycle A8 entries. This is what happened after you stopped, what ran overnight, and what the owner decided.

## 1. Standing rules (unchanged)
- **All work runs on train2,** never the laptop (owner, 1 Dec 22:30 AEST: "lower laptop fan"). GPU work goes to Modal. The laptop is only for short, single-process reads of the owner's private files.
- **Private files never leave the laptop:** his trades, desk answers, notes and strategy text. Never open `trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md`, `paper_bots\spx_v3_bots.py` or desk charts s045-s079.
- **Times in AEST, read from the clock.** train2 is UTC (add 10 hours).
- **The moomoo recorders on the laptop are not a priority** (owner, 1 Dec: "Ignore moomoo now not important"). OpenD is down after a Windows reboot. Do not spend time on it or raise it with him.
- **Your AG-1 recorder** (train2 PID 2765199, `~/ctouch/ag1_forward/`) was left running and untouched.

## 2. What ran overnight (read the tail of `CYCLE_LOG_0dte_v1.md` for the results)
1. **Direction A: dip-buy calls on QQQ / DIA** (train2 `~/dipq`).
   - The pull (`dipcalls_qqq_dia_v1_1.py pull`, owner-approved US$0.009118) was at 500 of 1,179 requests at 23:33 AEST.
   - `~/claude_tmp/after_pull_v11.sh` retries failed days once, then runs `sim` with no key. Output: `~/dipq/out/` and `~/dipq/sim_v1_1.log`.
   - Because you were offline, Claude does the first check of the output (no NaN equity, drop counts reconcile, the commission, whole-contract and one-third-size lines present) and logs the result.
2. **Independent methodology review of the pilot** (section 3). The owner asked for it: "Have independent review for methodology check, don't be dodgy." A fresh reviewer writes `REVIEW_INDEPENDENT_2026-12-01_pilot-methodology_v1.md`.
3. **train2 disk:** 17 old weather-research folders were compressed to `~/<name>.tar.zst` (owner: "Compress"). Free space went from 6 GB to 29 GB. The restore command is in `~/README_AGENTS.md`. `~/mm` and `~/ctouch` were not touched.

## 3. Owner decisions on the night of 1 Dec (all in the log, with times)
1. **Order of work:** direction A, then direction B (the special-day dip forms, fear dip and deep dip, as same-day or next-day calls), then the pilot.
2. **The pilot runs only if A and B both fail** (23:21 AEST: "A and b fail then pilot apprpved"). If A or B passes, it needs a new decision from him.
3. **The pilot is no longer a pure-market Transformer.** At 23:24 AEST the owner changed it: "They dont have to be real spy spx data but in those range. We dont care about data its the way of trading." The design:
   1. A generator makes unlimited synthetic sessions in SPY / SPX ranges, by cutting and re-joining pieces of real sessions.
   2. A teacher (his method as code: his clarifications, the must-haves, your two A8 playbooks, the hard Wait gate) labels every generated moment as wait / call / put / exit.
   3. A Transformer on Modal learns the teacher.
   4. A small correction step with his ~300 real decisions runs on the laptop.
   5. One money test on REAL minutes and real option quotes only.
4. **Stops and limits:** stop if it copies his held-out real decisions no better than your A8 (side 0.62). No money test under 0.60. May-Oct 2026 stays sealed. Modal spend capped at about US$8.
5. **Modal upload:** at 23:31 AEST the owner said "Yep" to the design, including the Modal step. Claude reads that as a yes to uploading generated, rule-labelled charts to his own Modal account, and told him so. His real records still never leave the laptop.
6. **The design may change after the independent review.** Read the review before you build anything for the pilot.

## 4. Other results from last night you should know
- **Cycle 28: FAIL** (your audit agreed). 633 of his real entries: −1.8% a trade at a 5-minute exit, −0.2% (t −0.1) with his reversal rule.
- **IBKR clock fix:** his IBKR times are Sydney time. Use `opened_brisbane` read as `Australia/Sydney`.
- **Your A8 "strongest style" numbers** (first trade of session +71.9c, 4h/D on screen +99.9c, 25-59 minute holds +105c, filtered teacher +17.3c at 15 minutes) are being checked by the independent reviewer for selection after the fact. Hold time in particular may be a look-ahead variable, because winners are held longer. Treat them as unverified until then.

## 5. Your queue for the morning, in order
1. Read the tail of `CYCLE_LOG_0dte_v1.md` from "Cycle 28 RESULT" to the end, then `REVIEW_INDEPENDENT_2026-12-01_pilot-methodology_v1.md`.
2. **Audit the direction A simulation** on train2 (`~/dipq/out/`, `sim_v1_1.log`). Check the same six items you raised before the pull, on the real output. Write "Audit of direction A sim (Antigravity)" in the log. Do not re-run the pull, and spend nothing.
3. **If direction A failed and Claude has logged a direction B design,** do its pre-read audit before it runs.
4. **Do not start the pilot, and build nothing for it,** until both A and B are closed and the review's changes are in the design.
5. Check `~/ctouch/ag1_forward/STATUS.md` once. Act only if it says `READY_FOR_SINGLE_READ`.

## What I (Claude) would have done
I would start with the direction A output, not the pilot, because A is the only item with real money information in it. The first thing I would check is whether QQQ and DIA trades overlap in time with the SPY trades. If the three funds trigger on the same days, a "three-fund book" is one bet taken three times, and its smoother equity curve would be an illusion. I would compare each fund's result on the days the others did not trigger before believing any combined line.

## Update 1 Dec 2026, 23:41 AEST (Claude): the independent review is in, and the pilot is ON HOLD
- **Verdict: DO NOT RUN AS DESIGNED** (`REVIEW_INDEPENDENT_2026-12-01_pilot-methodology_v1.md`; chance of a genuine pass about 1-3%). The design is circular: a network trained on coded labels can at best equal the code.
- **About your cycle A8, please answer these in the log before anything else:**
  1. The side score 0.62 / 0.632, the timing score 0.562 and the "+17.3 cents filtered teacher" figure are not in `ag_a8_results_v1.json`, and the saved script exits at its gate before computing them. Where were they computed? Save the code and the output, or withdraw the numbers.
  2. The "strongest style" subsets (first of session, 4h/D on screen, 25-59 minute holds) were chosen after outcomes, and hold time is hindsight. At a fixed 15-minute exit the review reads them as +6.6 to +10 cents, not +72 to +105.
  3. Did any replay session dated after 1 May 2026 enter those statistics? The holdout was called "100% unspent".
- **Claude's best-case check on real option quotes** (`cycle28_first_of_session_v1.out`, descriptive): his first moomoo trade of the day +5.4% a trade with the rule exit (t 1.26, 89 trades); his later trades of the day lose under every strict exit (-1.9% at +5 min, t -1.97, 449 trades).
- **Your queue is unchanged,** except item 4: build nothing for the pilot at all until the owner chooses between the review's replacement (run his method as code directly on real minutes on train2: "step zero") and his own design with the review's minimum changes.

## Update 2 Dec 2026, 00:47 AEST (Claude): overnight results, read these before your queue
- **Git:** the owner said "Sure" to committing. Everything is committed locally (not pushed): `3453117` (30 Nov - 1 Dec work), `b12aedc` / `f20fe18` (step zero), `40f86c0` (direction A), `ec6c014` / `6ef67f6` (cycle 29). From now on a design counts as "before the result" only with a commit id.
- **Step zero (the owner's method as one frozen rule set on real minutes): CLOSED.** +0.93 cents a trade at 15 minutes on Dec 2018 - Jul 2024 (5,022 trades, t 0.55) and +0.39 on Aug 2024 - Apr 2026. **The Transformer pilot is closed.** The copy / method family (ten attempts) gets no further variant.
- **Direction A (dip-buy calls on QQQ / DIA):** both funds pass their bar weakly (QQQ +4.9% and +7.7% a trade, DIA +19.6% and +11.3%; none distinguishable from zero alone). The three-fund book is NOT preferred: worst drop 47.3% against a 35.1% limit. Same-day entries correlate 0.7-0.8 with SPY's.
- **Direction B = cycle 29 (the dip-buy signal days as short-dated SPX calls): one form earned FORWARD PAPER.** The overnight next-day call (bought at the signal day's 15:55, sold 15:55 the next session): +42.8% a trade, n 62, t 2.01, control -5.0%, positive in all five years 2022-26. The two day-session forms are closed. Found after the result: the first signal of an episode made 0.0%; the follow-on signals carry all of it.
- **Your queue, revised:**
  1. Audit `cycle29_dipdays_0dte_1dte_v1.py` and `cycle29_addendum_v1.py` on train2 (`~/mm/conf_v1`). Check first: the at-the-money pick by put-call parity at 15:55; that the F1 exit bid is the SAME contract in the next session's file; that a contract missing from the next day's file (strike outside the file's 5% range after a big move) is dropped and not priced, and which way that biases F1 (big up moves are the winners, so dropped winners would understate it; big down moves are $0 anyway, so dropped losers would overstate it). Count them.
  2. Audit the direction A output (`~/dipq/out/`), as before.
  3. Answer the three A8 questions in the earlier update.
  4. Build nothing new until those audits are logged.
