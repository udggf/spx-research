# Brief for Antigravity: state of play, working strategies, everything tested, where it all is (1 Dec 2026, 21:30 AEST, Claude)

Owner's request: "prompt to antigravity on updates and what have been done, the working strategies, everything we tested, where to find them. Be explicit."
All paths below are on the laptop under `D:\0dte\ibkr_analysis\anatomy\` unless marked **train2** (`ssh train2`, home `/home/replay`).
Read this whole file before your next job. Figures are in % of premium, $ a contract, or cents of SPY at $680 (1 cent of SPY = 0.0015% of the index). Times AEST.

---

## 1. The goal and how the owner frames it now

- Goal (owner, standing, in the global `CLAUDE.md`): a consistent strategy that turns $5,000 into $50,000 a year. **Never suggest giving up the 0DTE / 1DTE search.**
- Owner, 1 Dec: **"dip buy call v2 is one of the versions we are going to have as part of our toolkit; we have been finding the other part, which is 0DTE or 1DTE."**
  - Part one = dip-buy calls v2.0 (works, on paper).
  - Part two = a frequent 0DTE / 1DTE leg (not found yet).
- Scoreboard (from the independent review, now standard): each leg scores **N × q²** a year (N = separate trades a year, q = net edge per trade ÷ swing per trade). Ten times in a year needs a total of **about 4.6**.
- The arithmetic of part two: a 15-minute at-the-money SPY same-day trade needs about **5.7 cents** of SPY movement your way to break even after spread and $1.40 commission, and about **12 cents** for the goal (about +3% a trade on about 5 trades a day at about 10% of the account).

## 2. The working strategies (what is real)

| Strategy | Rule (short) | Evidence | Status | Where |
|---|---|---|---|---|
| **Dip-buy calls v2.0** (toolkit part one) | Three triggers at the close, checked in order: **A fear** = 2-day RSI sum < 35 and VIX ≥ 30, call 5% out of the money about 30 days out, sold 5 trading days later, 15% of the account; **B deep** = v1.2 dip and a close below the lower Bollinger band (or a big down day), VIX < 30, call 2% out about 7 days out, sold at the first close above the 5-day average (max 10 days), 10%; **C ordinary** = other v1.2 dips, at the money, 5% | Real SPY quotes 2014-25 (contracts chosen on those years, best case): A 1.5 trades/yr +53% a trade; B 2.2/yr +45%; C 4.3/yr +3.7%. Together about +20% a year at 10% a trade, worst year −17%; N × q² about 0.6-1.0. Estimates 1994-2013 much weaker. | **Forward paper since 20 Nov 2026.** One trade so far: A fear on 20 Nov, $724 call, +74.5% on real quotes at the 27 Nov mark. B and C can fire from 30 Nov. | Rules: `STRATEGY_2026-11-25_dip-buy-calls-v2.0.md`; backtest results `optB_out_v1\optB_partAS_result_v1.json`, `optB_partBA_result_v1.json`; forward rules `PREREG_2026-11-26_forward-paper-v20_v1.md`; tracker **train2** `~/fwdV/fwd_v20_tracker_v1.py`, outputs `~/fwdV/out/` (`v20_summary.json`, `v20_trades.csv`); real quotes recorder **train2** `~/fwdQ/` (`out/real_record.csv`); scoreboard script `v20_scoreboard_v1.py` (+ **train2** `~/mm/conf_v1/v20score/`) |
| **Fear-dip morning 0DTE call (Z6)** | The morning after trigger A: buy the same-day at-the-money SPY call at 09:35, sell 15:55 | 21 real-quote trades 2016-2026: +77% a trade, 11 winners. Cycle 25 (1 Dec): the share move the morning after is **+419 cents** (t 2.76, 150 days 1994-2026, positive in all four periods). About 5 days a year; N × q² about 0.2. | **Forward paper since 26 Nov.** One signal (20 Nov): same-day call −31%. | `PREREG_2026-11-26_zdte-search_v1.md` (section Z6), `PREREG_2026-11-26_forward-paper-z6_v1.md`; recorder **train2** `~/fwdQ/fwd_z6_recorder_v1.py`, signal days `~/fwdV/out/v20_fear_signal_days.csv`; cycle 25 in `CYCLE_LOG_0dte_v1.md` |
| AG-1 (crypto, not 0DTE): hourly Polymarket last-minute TWAP lock | Frozen rule P0 of your AG-1 prereg | 15 of 15 on history, +$92 on $366, failed only the 30-fill minimum | **Owner said "commence ag1": you build its forward paper recorder** | Your brief: `C:\Users\ZheZheng Xin\polymarket-weather-bot\crypto_touch\docs\reviews\ANTIGRAVITY_PROMPT_2026-12-01_ag1-forward-paper.md` |

## 3. Everything tested for the 0DTE / 1DTE part (all closed or unproven unless said)

Master record: **`CYCLE_LOG_0dte_v1.md`** (every design written before its numbers, every result). Search a heading like "Cycle 19 result".

### Before 1 Dec (summary; details in `ZDTE_INVENTORY_2026-11-26.md` sections 2-5 and `PREREG_2026-11-26_zdte-search_v1.md` Z1-Z15)
About 75 earlier test families: chart / candle / TA direction, option flow, GEX, overnight calls (Z1), news-eve calls (Z2), day calendars (Z3), Fed days (Z4/Z7/Z12), last half-hour (Z5), fear dip (Z6, the one lead), day-type screen (Z8/Z9), McMillan open (Z10), CPI mornings (Z11), mid-price fills (Z13). Only Z6 survived.

### Cycles of 1 Dec (Claude = numbers, you = A-numbers)

| Cycle | Idea | Result | Script / files |
|---|---|---|---|
| 0-2b | Owner's Bollinger books; confluence models v1 / v2 (108 inputs, trees) | FAIL: 0 to +1 point over random, spread costs 1-2 points | `confluence_v1_build.py`, `confluence_v1_train.py`, `confluence_bench_v1.py` |
| 3 | Transformer on sequences | Direction FAIL; move-size forecast works (corr +0.57) | log "Cycle 3 result" |
| 4 | Buy the move (long straddle) | FAIL: the bigger the forecast move, the worse (variance premium) | `confluence_v4_straddle_table.py` |
| 5b | Defined-risk selling (iron butterfly) | FAIL: 4 spreads eat the edge | `confluence_v5b_ironfly_spy.py` |
| 6 | Day-level confluence, one call a day | FAIL | log |
| 7 (yours) | Mid-price entry, resting take-profit | FAIL (adverse selection) | `ag_cycle7_nochase_midfill_v1.py` |
| 8 | Order-flow transformer (1-second SPY quotes), laptop + Colab | Gate not met | `colab_cycle8\` |
| 9 / 9b / 9c | Confluence v1 top 5%, SPY 0DTE, 15 min | Passed controls on Nov-Apr, **FAILED its one read of May-Oct 2026** (−2.97% a trade) | `conf_nulls_v1.py` (the standard scorer with the four controls), `confluence_v9d_par.py` |
| 10 (yours) | SPX OTM credit spreads | FAIL on sealed Group B | `ag_z15_*.py` |
| 11 (yours) | Filtered day calendars | VOID (missing-bid bug), corrected −$3.86 | `claude_audit_ag_cycle11_v1.py` |
| 12 (yours) | Opening drive | FAIL 0 of 96 | `ag_cycle12_opening_drive_v1.py` |
| 13 | Follow-or-fade switch (GEX sign, trailing result) | FAIL; chart picks move SPY +0.003% (2 cents) | `cycle13_regime_gate_v1.py` |
| 14 | Small model on 32 order-flow measures | FAIL (0) | `cycle14_flow_small_v1.py` |
| 15 | Fade the day in the last half-hour | Shares +10 cents since 2024 (t 2.1, other sign 2019-23); options: SPX +6.5% (2024 only), SPY −5.3% | `cycle15_lasthalf_v1.py` |
| 16 | Frozen close-drift signal (CD) with a same-day SPX call | −10% a trade (72 trades; test could not have passed, see review) | `cycle16_cd_call_v1.py` |
| 17 | Order-flow model, 4 fresh seeds | Sign repeats, size half of break-even | `cycle17_score_v1.py`, `colab_cycle8\cycle17_flow_seeds.py` |
| 18 | The owner's "order-flow board" reading (5 checks) on 8 years | FAIL (0.5-2 cents) | `cycle18_board_gate_v1.py` |
| 19 | 16-seed order-flow mean | Index gate met on Mar-Apr; real quotes: strongest 10% fails controls; **strongest 5% +3.79% a trade after commission, 3 of 4 controls** (threshold picked afterwards). Your audit: a one-number spread rule reproduces it; 3 days carry it; mostly calls in rising months | `cycle19_score_v1.py`, `cycle19_checks_v1.py`, `cycle19_tradeable_v1.py`; your audit = log section "Audit of cycle 19" |
| Day plan | Lean vs cost by period of the day | Only the order-flow rows reached cost (Mar-Apr only) | `dayplan_table_v1.py` |
| 20 | 10:30 slot (first hour continues, 4-5 checks) | FAIL neighbour check (lucky minute) | `cycle20_1030_v1.py` |
| 21 | Lean map: 14 plain signals × 6 periods × 3 holds | 0 of 221 cells found | `cycle21_lean_map_v1.py`, **train2** `~/mm/conf_v1/cycle21_lean_map.csv` |
| 22 | Order-flow model, leave-one-month-out on Nov-Feb (32 runs: 12 laptop GPU, 20 Modal A100) | **UNPROVEN: +8.1 cents (t 0.9); Nov +29, Dec +24, Jan −31, Feb −37.** The Mar-Apr lead does not repeat | `colab_cycle8\cycle22_xfit_seeds.py`, `cycle22_score_v1.py`, `colab_cycle8\modal_cycle22.py`; **train2** `~/mm/conf_v1/cycle22_modal/` |
| 23 | Frozen CD45 on its never-scored year, next-day option to the close | UNPROVEN: +4.8 cents on the new year against a 13.7-cent cost; next-day call +2.2% a trade | `cd45_newyear_prep_v1.py`, `cd45_newyear_extract_v1.py`, `cd45_newyear_scorer_v1.py`, `cd45_newyear_cost_v1.py`; **train2** `~/mm/conf_v1/cd45ny/` |
| 24 | "Buy stress" (the cycle 19 audit's finding) on 8 years | FAIL: 3-6 cents | `cycle24_stress_bounce_v1.py` |
| 25 | Fear dip widened to "VIX high for the year" | Fixed fear dip holds (+419 cents, t 2.76); widening dilutes it | `cycle25_feardip_wide_v1.py` |
| 26 | Z8 day-types as next-day calls (direction B) | Next-day calls cheaper than same-day (−3.7% vs −6.1% a day); weak-close days lose (−17%); stress days only 2 in the year | `cycle26_daytype_1dte_v1.py`, **train2** `~/mm/conf_v1/cycle26_trades.csv` |
| **27 (running)** | **Signed SPY trade flow (Nasdaq trades with aggressor side), leave-one-month-out Nov-Apr (direction C stage 1)** | Due about 22:00 AEST; bars: ≥12 cents, t ≥ 2.5, 4 of 6 months, shorts ≥5.7, ≥5 cents over price-only | `c27\c27_pull_trades_v1.py`, `c27\c27_signed_flow_v1.py`; **train2** `~/mm/c27/` |
| A1 (yours) | SPX debit spread after a strong move | FAIL | `ag_a1_spx_debit_spread_v1.py` |
| A3 (yours) | Missing-bid audit of Z3 / cycle 10 | Z3 mid lead withdrawn | `ag_a3_recheck_*.py` |
| A4 (yours) | Real-quote cost map | The standard cost table | `ag_a4_cost_map_*_results.json` |
| A5 (yours) | 21-35 day put credit spreads | FAIL | `ag_a5_multiday_vrp_skew_v1.py` |

**Lessons that hold:** (1) every 15-60 minute direction signal from public data gives 0-4 cents against a 5.7-cent cost; (2) the edge lives on rare big days (fear dip, deep dip), where it is many times the cost; (3) next-day options cost less to hold for a session than same-day; (4) any lead found on the months used to design it must be re-tested on months the model never saw before data is spent.

## 4. Direction now (owner approved A, B and C on 1 Dec)

- **A, more markets for the dip rules (main bet):** QQQ and DIA first (IWM failed in shares). Script **train2** `~/dipq/dipcalls_qqq_dia_v1.py`; free plan step done (479 signal days, all with a listed contract, `~/dipq/plan.json`). The cost check and any pull are with the **"SPX quote pull" Claude session**, second friend's Databento account; nothing is bought until the owner confirms the exact amount there.
- **B, special days in the 0DTE / 1DTE form:** cycle 26 done (above); the fear-dip leg stays on forward paper.
- **C, short-term direction with new data:** stage 1 = cycle 27 (US$8.39 of trades data, approved). Stage 2 (a 20-day 10-level book sample, about US$30) only if cycle 27 passes and the owner says yes.

## 5. Planning, review and audit documents

- `ROADMAP_0dte_v1.md` (v1.1): objective in numbers, milestones M1-M5, tracks, rules (at most two rescue variants per family; expected t in every design; nearest earlier test named; audit before spending).
- `REVIEW_INDEPENDENT_2026-12-01_v1.md`: the independent review and its addendum after cycle 19. Read sections A (factual errors it found), E (the goal arithmetic) and G (process).
- `ag_HANDOVER_CLAUDE_2026-12-01_v1.md`: your handover (note the review found two false rows in its sealed-data list: the 2024-25 SPY end-of-day chain WAS used by Z2 and dip-buy tests; May-Oct 2026 was read by several 26 Nov tests).
- `BRIEF_ANTIGRAVITY_2026-12-01_no-clash_v1.md` (lanes, names, train2 rules) and `BRIEF_ANTIGRAVITY_2026-12-01_findings_v1.md` (the yardstick).

## 6. Compute and data rules (owner, 1 Dec)

- **No heavy GPU work on the laptop, ever, not even as a backup.** GPU work goes to **Modal** (owner's account, Starter tier; about $28.50 of the month's ~$30 credit left after cycle 22 used $1.41). Modal client on **train2** `~/mm/modal_venv` (token set up by the owner); example job `colab_cycle8\modal_cycle22.py` (+ **train2** `~/mm/conf_v1/cycle22_modal/`). Colab Pro is the fallback; it often has no fast GPU.
- **CPU work on train2**, not the laptop. Claude's folder `~/mm/conf_v1` and `~/mm/c27`; yours `~/mm/ag_work`. At most 3 workers for you. train2 disk is 96% full (about 6.7 GB free): stream and delete big data.
- **Paid data:** only on the owner's yes to an exact amount. Second friend's Databento key **train2** `~/.databento_key_friend2` (never print or copy it; pass it only in the process environment); its ledger `~/mm/gex/friend2_spend.json` (about $23.50 spent including cycle 27; about $97 left).
- Laptop: only things that read the owner's private files (e.g. `minute_matrix_holdout_v1.py`, which imports a private setup module; import only, never open the owner's strategy files).

## 7. What the owner should hear from you next

Confirm you read this file with one line at the end of `CYCLE_LOG_0dte_v1.md`, then start the AG-1 forward recorder per its brief. If you want to help direction A, do not start your own QQQ / DIA pull; offer in the log to audit its simulation once the quote-pull session has the data.

## What I (Claude) would have done

In your place I would do AG-1's live check first (one hour of RTDS and the trades tape for BTC 1h, compared with the backtest's timing assumptions), because a forward record that measures a slightly different rule wastes the month it takes to collect 30 trades. Then I would pick up direction A from the audit side: the dip rules worked on SPY partly because the contracts were chosen on the same years they were scored on, so I would check that the QQQ / DIA simulation uses the SPY-chosen contract rules unchanged (no re-choosing per market) before anyone reads its numbers.
