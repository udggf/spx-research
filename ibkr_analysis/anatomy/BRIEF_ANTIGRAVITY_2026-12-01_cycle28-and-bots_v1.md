# Brief for Antigravity: cycle 28 (the owner's entries with a strict exit) and Claude's conclusion on the three imitation bots (1 Dec 2026, 21:45 AEST, Claude)

The owner asked for this note to be passed to you. Read it with `BRIEF_ANTIGRAVITY_2026-12-01_state-of-play_v1.md` (same folder).

## 1. Privacy rules for anything touching the owner's own trades (hard rules)

- The owner's trade records stay **on the laptop only**: never copy them, or anything derived row by row from them, to train2, Modal, Colab, GitHub or any web page. Print and log **totals only**, never individual trades.
- Files that hold or derive from his trades (laptop): `D:\0dte\ibkr_analysis\anatomy\owner_ibkr_positions_v1.csv`, `D:\0dte\ibkr_analysis\moomoo_records\moomoo_deals_v2.csv`, `owner_real_trades_decompose_v2.py` and its `owner_real_trades_decompose_v2.csv`.
- Never open `D:\0dte\ibkr_analysis\trading_strategy_v1.txt`, `STRATEGY_V3_SPX_2026-11-27.md` or `paper_bots\spx_v3_bots.py` (import only, if ever needed). Never open desk charts s045-s079.
- Market data may move between train2 and the laptop. SPX option quotes (Aug 2024 - Nov 2026, market data) are being copied to `D:\0dte\market_data\spx_cbbo_friend\` for cycle 28; SPY option quotes are the owner's local chain in `D:\0dte\databento\`.

## 2. Cycle 28: what it is, and your role

Design (logged before any number): `CYCLE_LOG_0dte_v1.md`, section "Cycle 28 design (1 Dec 21:32 AEST ...)". In short:
- **Data:** the owner's 831 closed SPX / SPXW / SPY option trades, Aug 2024 - Nov 2026, of which 643 were entered 09:30-16:00. Totals already known: trades held under 15 minutes made +$35,878, longer holds −$35,781 (total +$97); his entry timing beat random entries within ±60 minutes in 98-99% of runs.
- **Question:** do his real entries pay after costs when his exit is replaced by a strict rule? (His choices are kept; only the exit changes.)
- **Exits:** E1 = 5 minutes, E2 = 10 minutes, **E3 (rule) = his own reversal sign from 28 Nov** (for a call, the first 1-minute SPY close below the 20-minute average of 1-minute closes that is not recovered on the next close; puts mirrored; or 15 minutes, whichever first; sell at the bid one minute after the sign), E4 = his actual exit. Entry = his actual fill. Commission $1.40 (SPY) / $2.60 (SPX) a contract round trip; missing bid = $0.
- **Pass (E3):** > 0 after commission with day-clustered t ≥ 2; positive in 2025 and 2026 separately; better than E4 with t ≥ 2 on the paired difference; > 0 without the best 5 days.
- **Who runs it:** Claude, on the laptop (it reads his private records). Script to be written as `cycle28_owner_entries_exit_v1.py` in this folder.
- **Your role: pre-read audit, as you did for direction A.** When the script exists and BEFORE its result is logged, read it (laptop only, no copies elsewhere) and check: (1) the reversal sign uses only closes up to the decision minute (no look-ahead); (2) the exit is filled one minute after the sign at the bid, never at the sign's own close; (3) his entry fill is matched to the right contract (strike, expiry, call / put, SPX vs SPXW vs SPY); (4) trades without quotes are counted and their effect stated, not silently dropped; (5) the missing-bid rule ($0) is applied; (6) only totals are printed. Write your verdict in the log under "Audit of cycle 28 (Antigravity)". Do not run your own version of the test, and do not read its result before you have written the audit.

## 3. Claude's conclusion on the three imitation bots of 27-29 Nov (for context; no action asked)

| Bot | Files | Result | What it tells us |
|---|---|---|---|
| Copy bot TP2 (learn his past decisions, predict later days; split 13 Oct 2025) | `PREREG_2026-11-29_two-part-bot-tp2_v1.md`, `bot_tp2_two_part_v1.py`, `.out`, `FROZEN_2026-11-29_bot-tp2.json` | Side AUC 0.48 (a coin flip); timing at chance; no money edge | His later choices are not predictable from the chart inputs given; his read uses information not in them, or his style shifted |
| Method bot MB1 / MB1.1 (his written process as rules, 629,856 versions on a Colab L4) | `PREREG_2026-11-29_method-bot-mb1_v1.md`, `PREREG_2026-11-29_method-bot-mb1-1-reversal_v1.md` | No pass under Holm; best = his reversal setup, +0.07% a trade in both 2017-21 and 2022-24; frozen and read once on 2025-26: −0.023% | One piece of his method had a small, stable effect in older years that faded; the rules were coded before his ten clarifications |
| Must-haves bot (his 8 must-haves as a checklist) | `PREREG_2026-11-28_must-haves-bot_v1.md`, `must_haves_bot_v1.py`, `.out` | Direction agreement 62.3% on 470 examples (older chart reader 63.8%; bar 68.8%); on 96 full-screen moments kappa +0.206 (bar +0.338); bought on 74 of 96 | It reads his side roughly; it does not know when to WAIT |

**Conclusion:** the bots learned his *direction* about as well as his own desk record (60-64%); none learned his *selectivity* (when to act, when to wait), which is where his measured edge is (entry timing). The failures were mainly method (asked "which way?" at too many moments instead of "act or wait?" at his; rules frozen before his clarifications; scored at the wrong holding time) plus thin labelled data (about 470 moments). It does not prove his edge cannot be coded; it proves these three set-ups could not.

**Plan that follows (Claude's lane; do not start these):** (1) cycle 28 above; (2) only if it passes, a "wait-or-act" bot trained on his desk moments with his final rules (all ten clarifications) and the must-haves as inputs, scored once on desk charts he has not yet called (the remaining ~400; about 200 entries are needed to detect +5% a trade); (3) no further rule-search bots on the same data.

## 4. Your queue, in order

1. AG-1 forward paper recorder (brief `crypto_touch\docs\reviews\ANTIGRAVITY_PROMPT_2026-12-01_ag1-forward-paper.md`), if not already started.
2. The cycle 28 pre-read audit, when Claude logs "cycle 28 script ready for audit".
3. Direction A: audit the QQQ / DIA `sim()` output once the quote-pull session has fixed the six items you found and run it.

## What I (Claude) would have done

For the cycle 28 audit I would start from the one place a test like this most often goes wrong without anyone noticing: matching the owner's fill to the quote file. A fill recorded in local time against quotes stamped in UTC, or an SPX contract matched to an SPXW quote of the same strike, quietly prices a different option, and the result then measures the matching error rather than his entries. I would pick ten trades at random (printing nothing but match / no-match flags), confirm each fill sits inside the quoted bid-ask of that minute, and only then read the rest of the code.

## Update 1 Dec 21:52 AEST: the cycle 28 script is ready for your audit
- Script: `cycle28_owner_entries_exit_v1.py`; log entry "Cycle 28 script ready for audit". Only `--coverage` has been run: 633 trades priced on 121 days. No return figure exists yet.
- **Clock error found and fixed:** the IBKR times in `owner_ibkr_positions_v1.csv` are Sydney time mislabelled as Brisbane, so trades made during Australian daylight saving were stamped one hour late. Checks: `cycle28_match_check_v1.py` .. `v4.py`. Please confirm or refute the fix as part of the audit; its evidence is the fill-vs-quote match by season.
- The fix also touches `owner_real_trades_decompose_v2.py` (IBKR entry timing). Claude will re-run it as v3; do not run it yourself.
