# PREREG 2026-12-12 - 15m in-window STEP 3: the primary cell P at REAL asks on our own full-window recordings (fresh days), v1

Written after the step 2 judge (FAIL, -1.34c at the conservative print fill) and its post-judge bound (all Nov signals priced at last print + h: +3.38c at d2,
+2.08c at d5; `RESULT_2026-12-12_iw15-step2-judge_v1.md`). The print data cannot say where between -1.3c and +3.4c the executable truth is; only real asks can.
This is a NEW test on NEW data (recordings from 11 Dec 2026 14:00 UTC, never used for any choice); the cell is P exactly as frozen in step 2. Fable's review
(`reviews/fable_result_answer_v1.md`) puts the chance it clears +1c at d5 at 5-10%; my own estimate ~10%.

## Data
- ct-bookstream v3 15m tokens (BTC/ETH/SOL/XRP), parsed by `iw15_rec_parse_v1.py` (best bid/ask per token after every message, VPS arrival time).
  Hours with a corrupt gzip are skipped and listed. Days: every UTC day from 12 Dec 2026 with >= 20 h recorded, first 7 such days, judged ONCE.
- Model: step 1 residual, unchanged (`iw15/model_v1`), grid over the judged days (`iw15_build_v1.py grid`), Binance spot1s_full extended by
  `crypto_spot1s_full_fetch_v2.py BTC,ETH,SOL,XRP <from> <to>`.
- Outcome: official result from Gamma (`outcomePrices` of `<coin>-updown-15m-<t0>`, closed markets), fetched low-rate from train2 after the last judged day.
- E2 pre-open decision: the live bot's own decision rows if available read-only, else E2 walk-forward recomputed as in step 2 with the recorded pre-open ask.

## Simulation (`iw15_step3_v1.py`)
- Decision second n = t0 + s, s in [60, 600]. Ask seen a_X = recorded best ask of side X at n (last state with arrival <= n). Model q at s - d, d = 2 primary, 5 shown.
- Cell P: a_X in [0.55, 0.80], sign(D) = X, q_X >= a_X + fee(a_X) + 0.03, true at n and n - 5; markets E2 did not trade; one entry per market.
- Fill: the order is matched at n + 0.25 s (150 ms hold + 0.10 s assumed latency). Filled at a_X if the best ask at n + 0.25 s is <= a_X (else unfilled; no chasing);
  the market stays open for later signals. Displayed size is not modelled (price_change best levels carry no size) - stated limit.
- Also measured (no outcomes): proxy bias = (real fill decision) vs the step 2 print proxy on the same signals; quote survival rate through the 0.25 s.

## Bar (once, on the 7 days)
- PASS only if: >= 50 fills; mean P&L >= +2c a share after fee; information term b at the fill > 0 with lower 95% (day-clustered) > 0; d = 5 mean > 0.
- PASS -> the owner decides on a minimum-stake live pilot (his switch). FAIL -> the in-window taker line is closed for the 15m markets; effort goes to E2
  capacity (Fable's list; NOTE owner rule: no resting / maker bids on crypto, so only taker-side capacity items apply).

## ADDENDUM 1 (12 Dec 2026 ~09:00 AEST, before anything below is scored): FIRST LOOK, not the judge
- Owner asked for a first look now on every full-window 15m recording available (11 Dec ~14:00-23:00 UTC, about 9 h, ~36 windows per coin). This is a FIRST LOOK:
  it decides nothing; the 7-day judge above (12-18 Dec) stays the only judge and these hours are not part of it.
- Same frozen model (`iw15/model_v1`), same simulator `iw15_step3_v1.py` (cell P: s 60-600, ask 0.55-0.80, side ahead, chance >= ask + fee + 0.03, true at n and n-5,
  one entry per market; FAK at the seen ask matched at n + 0.25 s (0.10 s latency + 150 ms hold) against the recorded best ask; fee 0.05 BTC / 0.01 others; coins BTC, ETH,
  SOL, XRP - DOGE / BNB are not in our 15m recorder). E2 universe file not available -> all markets.
- **ARM B (owner, added before ANY arm was scored):** identical but ask <= 0.60 (the pre-open E2 cap), i.e. ask band 0.55-0.60.
- Binance 1 s for 11 Dec from the public API (data-api.binance.vision klines 1s, incl. taker-buy volume) into `iw15/spot1s_recent/` (daily file not yet published).
- Strike check first (no outcomes): Gamma priceToBeat of the recorded markets vs Binance mean log mid over [t0-60-k, t0-k), k = 0, 1, 2 s: sd of the difference by k.
- Reported: windows covered, trades, fill rate, won % vs mean price, c a share after fee, filled vs unfilled, per coin, both arms. Small sample stated.

## ADDENDUM 2 (12 Dec 2026, before either external dataset is scored): external order books (owner-approved downloads, data files only)
- **HF aliplayer1/polymarket-crypto-updown: SKIPPED.** markets.parquet 15m markets end 27 Dec 2025 - 21 Apr 2026; two sampled 15m order-book parts hold 26 Apr 2026
  data. Nothing on or after 7 Aug 2026 (pre-TWAP wording, pre-hold regimes) -> not used (owner's rule: post-7 Aug only). Only the probe files were read; deleted.
- **Zenodo 22084114 (v1.0.1, record 22084977) updown_15m.parquet** (md5 61b5d660... verified; README md5 94ace659... verified): 265 15m markets, 8 coins, 21-24 Aug 2026
  = the **50 ms taker-delay regime** (17 Aug - 4 Sep). Only BTC/ETH/SOL/XRP are scored (the model has no other coin). Labelled **COARSE, UPPER BOUND, not a judge**
  (owner): rows are written only when a book changes, with whole-second stamps; a 150 ms hold cannot be simulated honestly.
  - Simulation: a row stamped second u is treated as known at u + 0.999; seen ask = book state from rows stamped <= n - 1; fill if the best ask from rows stamped <= n
    is <= the seen ask (about a 1 s match delay); otherwise unfilled. Same cell / both arms (A ask 0.55-0.80; B ask 0.55-0.60), d = 2 and 5, fee 0.05 BTC / 0.01 others.
  - Model: **model_cut20260807** = same recipe and 560 rounds refit on training rows with t0 < 7 Aug 2026 (1,343,232 rows), so nothing from these dates was trained on.
  - Labels: dataset `winner` checked against our pm_ud official `up` for the same markets (reported), and strikes are Gamma's by construction of the official result.

## ADDENDUM 3 (12 Dec 2026, before any PMData download): PMData tick-by-tick L2 judge (150 ms regime), owner's request - judged ONCE
- Source: PMData Day Bundles `https://api.pmdata.dev/v1/polymarket/l2/YYYY/MM/DD/{coin}-15m.zip` (header api_key, key read only inside the program from
  train2 ~/.pmdata_key, never printed). Yes(=Up) token book only; Down ask = 1 - Up best bid (docs: book symmetric). Free quota 600 units, 24 per 15m bundle -> 24 bundles.
- **Days (fixed now, spread over the 150 ms regime from 5 Sep 14:00 UTC to the free-tier limit ~21 Nov): 8 Sep, 22 Sep, 6 Oct, 20 Oct, 3 Nov, 17 Nov 2026**
  x coins **BTC, ETH, SOL, XRP** = 24 bundles (576 units), all used once. DOGE / BNB are NOT scored: the model was trained on BTC/ETH/SOL/XRP only (coin input).
  Disclosed: 6 Oct, 20 Oct, 3 Nov were inside step 2's print dev / judge months (prints, not books; the cell was frozen before).
- **Model: model_cut20260905** = same recipe and 560 rounds, training rows with t0 < 5 Sep 2026 (the frozen model_v1 saw Binance windows to 30 Sep, so it would be
  in-sample on September days). One model for all six days.
- Book state = best bid / ask from `book` rows (index 0) and `price_change` rows (best_bid / best_ask), in file order, time = PMData `local_timestamp` (receive).
  Seen ask at decision n = state at receive time <= n; FAK matched at n + 0.25 s (0.10 s latency + 150 ms hold): filled at the seen ask if the best ask then is <= it.
- Arms A (ask 0.55-0.80) and B (0.55-0.60), d = 2 primary (d = 5 shown), cell otherwise as step 2's P, one entry per market, all markets (no E2 universe),
  fee 0.05 BTC / 0.01 others. Outcome: Gamma official (eventMetadata finalPrice >= priceToBeat / outcomePrices), checked against the PMData market_resolved rows.
- Reported per arm, coin, month: trades, fill rate, won % vs mean price, c a share after fee, Up share, filled vs unfilled; quota used.
- Bar (same as the step 3 judge): >= 50 fills, mean >= +2c a share, info b lower 95% (day-clustered) > 0, d = 5 mean > 0. With 6 days the day-clustered interval is wide;
  a pass here is evidence, a fail closes the in-window taker line unless the 7-day recording judge says otherwise.

## ADDENDUM 4 (12 Dec 2026, before the refit is trained): the SINGLE recording judge 12-18 Dec with a model refit to 30 Nov; monthly refit rule
- Model **model_cut20261201**: same recipe (features, mirror, depth 4, eta 0.05, mcw 500, 560 rounds), Binance-only rows = train_rows_v1 (1 Jan 2025 - 30 Sep 2026)
  + new rows 1 Oct - 30 Nov 2026 (same sampling, seed rule). No Polymarket data (prints, PMData books, recordings) in training. Frozen by sha256 in its meta.json.
- Judge data: our ct-bookstream recordings, UTC days **12, 13, 14, 15, 16, 17 Dec (150 ms hold: match at n + 0.25 s)** = the judge; **18 Dec scored SEPARATELY**
  (Polymarket switches to a 100 ms hold: match at n + 0.20 s). Days with < 20 h recorded are listed and dropped. 11 Dec (first look) is not part of it.
- Arm A (ask 0.55-0.80) PRIMARY; arm B (0.55-0.60) secondary. d = 2 primary, d = 5 shown. All markets (E2 universe file only if built from the live bot's rows).
  Fee 0.05 BTC / 0.01 others. Outcome Gamma official. Bar for A: >= 50 fills, >= +2c a share, info b lower 95% (day-clustered) > 0, d5 > 0.
- Run once on ~19 Dec (all 7 days are available by then; train2 shuts 22 Dec). Commands in HANDOVER_15m_inwindow_v1.md.
- **Monthly refit rule for any live use (fixed now):** on the 1st UTC day of each month, refit the same recipe on Binance rows through the last day of the previous month
  (no Polymarket data), record sha256, switch the live model only at the next 00:00 UTC; the previous month's model is never refit on the month it trades.
  Reason: on PMData the edge faded with distance from the training cut (Sep +6.9c, Oct +1.8c, Nov -3.0c).

## ADDENDUM 5 (12 Dec 2026 ~02:20 UTC, owner's decision, before 12 Dec is scored): 12 Dec leaves the judge
The owner chose to use the 12 Dec recordings now for the item-7 dip-rule check (PREREG_2026-12-12_iw15-imp7-dec12-check_v1.md). The single judge of addendum 4 therefore
becomes **13-17 Dec at 150 ms** (5 days) for every rule (primary and secondaries); 18 Dec stays the separate 100 ms read. Bar and multiplicity rules unchanged.

## ADDENDUM 6 (12 Dec 2026 ~02:45 UTC, owner's go, before ANY judge day 13-17 Dec is opened): item-3 band as a named secondary - DEVIATION DISCLOSED
The item-3 band (ask 0.70-0.90, s 60-300, otherwise cell A) FAILED its own pre-registered Nov check on fill count (122 < 150; RESULT_2026-12-12_iw15-imp3-entry-grid_v1.md).
On Fable's advice (reviews/fable_enh_review_answer_v1.md) it is NOT relabelled as passed; it is admitted to the 19 Dec judge as a named SECONDARY with this deviation stated.
- Judge secondaries now: (S1) item-7 dip rule (v1.3), (S2) item-3 band. k = 2 -> info b lower bound at 97.5% (Bonferroni), plus the addendum-4 / amendment-1 bar
  (>= 50 fills, >= +2c a share, day-block bootstrap lower 95% > 0, d5 > 0). Judge days 13-17 Dec at 150 ms (addendum 5); 18 Dec read separately at 100 ms.
- The primary (frozen model_cut20261201, cell A) is judged first and unchanged. A secondary replaces a passing primary only if the paired day-clustered
  difference (secondary - primary) has lower 95% > 0; if the primary fails and a secondary passes, it is a hypothesis needing a fresh week (19-25 Dec), judged once.
- No further days are taken from the 13-17 Dec judge for any purpose.
- Commands (19 Dec): band = `iw15_imp3_grid_v1.py <grid 13-17 Dec, model_cut20261201> 20261213,...,20261217 <out>` and read cell (0.70, 0.90, 60, 300) d2/d5;
  dip = `IW15_ORIGIN=market iw15_imp6_origin_v1.py <same grid> <same days> <primary trades> <out>`.

## ADDENDUM 7 (12 Dec 2026 ~04:15 UTC, before any judge day is opened): apply the live E2 guard in the judge (Fable: judge mismatch)
Live w15 never trades a coin for which E2 has ANY live ledger row in that window. The judge simulator must do the same: before the 19 Dec run, build
`iw15/rec/e2side_v1.parquet` (coin, t0, e2side = +1 Up / -1 Down / 2 any other live row) from a read-only copy of the VPS E2 ledger `data/newrule_live/intents.csv`
(`iw15_e2side_build_v1.py`). The simulator already skips markets with e2side != 0. Applies to the primary and every secondary. Reported both with and without the guard
(the guarded number is the judged one).

## ADDENDUM 8 (14 Dec 2026 ~06:25 UTC, before any judge day is opened or scored): Polymarket's exchange downtime on 14 Dec is left out

- Fact: status.polymarket.com lists "Scheduled Downtime: Defi Prediction Markets Exchange", in progress from 2026-12-14 06:00:03 UTC, planned 120 minutes. On our recordings the last change of any of the four coins' asks is 06:03:24 to 06:03:26 UTC and the last Polymarket trade is before 06:05 UTC; E2's four orders for the 06:15 window were refused with HTTP 403. Quotes after 06:03 are frozen leftovers: nothing could be bought at them.
- Rule: in the 13-17 Dec judge, every 15-minute window with t0 from 06:00 UTC on 14 Dec up to and including the window in which the exchange reopened is left out, for the primary and all secondaries. Reopened = the first Polymarket trade recorded after 06:05 UTC; if the status page gives a later end, the later of the two.
- Reported next to the judged number, not used for the verdict: the same result with those windows kept.

## ADDENDUM 9 (14 Dec 2026 ~19:15 Brisbane, before any judge day is parsed, opened or scored): exact windows, the run program, 18 Dec

- **Addendum 8 made exact.** The status page closed the maintenance at 08:13 UTC; the first recorded trade after it was 08:08:41 UTC. Left out: 14 Dec windows with t0 from 06:00 to 08:00 UTC inclusive (9 windows a coin). For this only trade times and message formats of 14 Dec were read, no prices against outcomes.
- **Program.** `iw15_judge_v1.py` runs the primary and both secondaries one coin and one day at a time, because the old programs need about 15 GB a day. Entry and fill logic is copied unchanged; it must reproduce the old programs row for row on 11 and 12 Dec (used data) before 19 Dec. S2's information term uses the model chance at the entry second, which the old band program did not save.
- **E2 guard** (addendum 7) applies to the primary and both secondaries. The old dip and band programs had no guard.
- **Bars restated, unchanged.** Primary: >= 50 fills, >= +2c a share, info b lower 95% > 0, d5 > 0. S1, S2: the same with info b at 97.5%, plus the day-block bootstrap lower 95% > 0. A secondary replaces a passing primary only if its paired day-block difference has a lower 95% > 0.
- **18 Dec.** Polymarket now says the hold drops to 100 ms during its 15:00-16:00 UTC maintenance that day, not for the whole day. So windows before 15:00 UTC are read at 0.25 s, windows after the one in which it reopens at 0.20 s, and those between are left out. Still a separate, descriptive read.
- **Reported, not judged:** every result without the E2 guard and with the 14 Dec windows kept; the live bot's version (BTC and ETH, dip rule, no entry at 0.65 or more after second 300); coins, Up / Down, early / late.
- The run writes a start marker and refuses a second run.

## ADDENDUM 10 (14 Dec 2026, before any 13-18 Dec price is read): the judge grid ends with 17 Dec
The grid for the test covers 13-17 Dec only (`grid 2026-12-13 2026-12-18`, end not included); 18 Dec gets its own grid. With one grid for 13-18 Dec, the 18 Dec 00:00 UTC market of each coin would be scored on quotes that stop at midnight. Found by the migration session on moved 12 Dec data; no rule changes.
