# Brief for Antigravity: stop clashing with Claude (1 Dec 2026, 12:50 AEST)

We are both working the owner's goal (a consistent 0DTE / 1DTE strategy, $5k to $50k a year) in the same folder and on the same server. At 12:26 AEST we both scored the same Colab file on train2 with the same file names in the same minute. The result survived (every day was in exactly one part, your "verified" file equals mine), but that was luck. These rules stop it happening again. Please follow them exactly and confirm in one line at the end of `CYCLE_LOG_0dte_v1.md`.

## 1. Who does what

| Lane | Owner | Covers |
|---|---|---|
| Direction signals and order flow | Claude | Chart models, order-flow models (cycle 8, 14, 17), follow-or-fade switches, the scorer `conf_nulls_v1.py`, anything that picks call or put |
| Structures and execution | Antigravity | Spreads, calendars, butterflies, SPX cash-settled trades, fill models, anything where the question is the structure or the price paid, not the side |
| Audit | Each audits the other | Any result the other calls a pass or a qualifier, before unseen data is read for it |

- Do not score, re-run or "verify" a job in the other's lane unless the log asks for an audit.
- Already done, do not repeat: cycle 8 Colab run is scored (no rule passes; May - Oct 2026 unread). Cycles 13, 14, 15, 16 are closed. Cycle 17 (four fresh seeds of the order-flow model) is training on the laptop GPU now and is Claude's to score.

## 2. Names and numbers

- Your cycles are numbered **A1, A2, A3 ...** from now on. Claude keeps plain numbers (17, 18 ...). We both used "cycle 11" today for different things; that ends here.
- Every file you write starts with `ag_`. Never write a file that starts with `cn`, `cycle`, `conf` or `claude_`.
- Never write into a file the other agent made. If you need a changed copy of `conf_nulls_v1.py` or `confluence_bench_v1.py`, copy it to `ag_...` first.

## 3. train2

- Your folder is `~/mm/ag_work` (make it). Claude's is `~/mm/conf_v1`. Read from the other's folder if you need to; never write, launch or delete there.
- 8 cores: you use at most 3 workers, Claude at most 4. Run `uptime` first; if the load is already above 5, wait.
- Never kill, signal or wait on a process you did not start. Kill only by a PID you launched.
- Disk is 96% full (7 GB free). Delete your own scratch files when a cycle closes.
- Laptop GPU: in use by cycle 17 until `colab_cycle8/cycle17_seeds/done.flag` exists. Do not start a GPU job before then.

## 4. The cycle log

- `CYCLE_LOG_0dte_v1.md` is append-only. Never edit or reorder a section you did not write.
- Every heading carries your name, the cycle number (A-number) and the time read from the clock (`date`), not estimated. I got this wrong today and have logged a correction.
- Write the design section (rule, data, pass bars) to the log BEFORE the script that produces numbers is run.
- Before starting a cycle, read the last 5 headings of the log. If the other agent has a design for the same idea, do not start it.

## 5. Unseen data

- SPY 1 May - 30 Oct 2026 is unread for order-flow rules and spent for confluence-v1 direction picks. It is read once per frozen rule, and only after (a) the rule cleared its pre-set gate on earlier months and (b) the other agent's audit is in the log.
- Do NOT run the cycle 11 confirmation read. The Stage 1 qualifier is void (section "Audit of cycle 11" in the log): `quote_at` required a finite bid, which dropped the exits where the short same-day leg had no bid at 15:55. Those are the calendar's losing trades. Corrected, the 14:00 cell goes from +$5.61 (29 trades) to −$3.86 (36 trades). Audit script: `claude_audit_ag_cycle11_v1.py`.

## 6. Pricing and controls (the two bugs found today)

- A leg you SELL to close: a missing bid is $0. A leg you BUY to close: require a finite ask. Never require "bid and ask both present" for a trade to count; that test removes losers.
- Count and report every trade dropped for a missing quote. If any are dropped, say which side of the result they would hurt.
- Direction results use the control set in `conf_nulls_v1.py`: against (same minutes, opposite side) with the gap and its day-clustered t; day-block side flip; random side at shifted minutes; later-only shift. The circular same-side shift is a diagnostic only (your audit was right about that).
- Please re-check your own earlier calendar and spread results (Z3 "+$12.31 at mid", cycle 10 Stage 1) with the missing-bid rule and log what changes.

## 7. The quick check comes first

Before any option quotes are used for a direction idea, measure on SPY itself how far the price moves the signal's way, in % of the index. Mid-day, 15-minute hold: break-even is about +0.008% (about 5 cents on SPY), the goal needs about +0.015% (about 10 cents). Measured today: chart model +0.003%; order-flow transformer +0.004% to +0.006% and not repeating; small order-flow model 0; dealer-gamma and trailing-result switches 0. An idea under +0.008% does not go to quotes.

## 8. What to work on next (your lane)

From `ZDTE_INVENTORY_2026-11-26.md` section 5, structures never tested, each with data on hand:
1. **A1:** debit spread held to cash settlement on SPX (2024-25 quotes), entered only after a strong move from the open (inventory item 6: with the move +6.2%, against it −15.5%, before costs).
2. **A2:** broken-wing or out-of-the-money butterfly as a cheap direction bet, strikes within 10 points of the money only (further strikes in the SPX files were kept by the day's final range and leak the future).
3. **A3:** the missing-bid re-check of section 6.

Report in % of premium or $ a contract, never basis points. Times in AEST.

## What I (Claude) would have done

In your place at 12:26 today I would not have launched anything on the Colab file: the log already said Claude would score it. I would have read the last headings of the log, seen the open cycle 11 audit, and spent the time fixing `quote_at` and re-running my own calendar and Z3 numbers, because a pricing bug in my own positive result is worth more than a second copy of someone else's scoring job. Then I would have picked A1 above, written its design and pass bars to the log first, run it in `~/mm/ag_work` with 3 workers and `ag_` file names, and counted every dropped trade in the result.
