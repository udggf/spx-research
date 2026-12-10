# PREREG: forward paper record of the dealer-gamma rules, v3 (replaces v2's option form; signals and reading as v2)

Written 10 Dec 2026 ~00:10 AEST, before the first v2-recorder snapshot (first slot 10:30 New York, 9 Dec session). No forward result
has been looked at. Why: `RESEARCH_2026-12-09_deep-research_small-edge-option-buyer_v1.md` (outside evidence, not our seen data): for a
one-hour hold the cheapest single-option form is a 1-3 day expiry closed the same day, about 0.70 delta, with patient limit fills;
same-day options carry the largest variance premium and spread. Owner, 9 Dec: "Go". Paper only.

## Data
`opt_snap_recorder_v2.py` on train2 (from the 9 Dec session): at 10:30, 11:30, 12:30, 13:30, 14:30, 15:30, 15:55 New York, SPY and
every option of today's expiry (6 strikes each side) and of the next three expiries (8 strikes each side), with bid, ask, delta, IV,
gamma, open interest; then the day's 1-minute and daily SPY bars. GEX from the owner's hand-downloaded DIX.csv (dated copies kept);
VIX from the Cboe public file. Ex-dividend fix as v2.

## Signals (unchanged from v2)
A FOLLOW (LOW gamma, |m| >= k, side of m), U FOLLOW UP ONLY (LOW gamma, m >= k, call), B BOUNCE (HIGH gamma, m <= -k, call); decisions at
the six hourly snapshots 10:30-15:30; exit at the next snapshot (15:30 exits at 15:55).

## Option form (judged)
**The next expiry after today (1 trading day out); the strike whose delta at entry is nearest 0.70 (calls) or -0.70 (puts).**
Entry at the ASK, exit at the BID of the same contract one snapshot later; P&L = (exit bid - entry ask - 0.013) / entry ask.
Baseline: the same form of CALL at the same snapshots on the same days.
Shown, not judged: the 2- and 3-day expiries at 0.70 delta; v2's same-day one-strike-in-the-money form; a "patient fill" line paying 45%
of the quoted spread each way (the research's 42-46% for mid-price limit orders) instead of the full spread; 10:30 and 11:30 only.

## Reading (as v2)
Each rule once at 400 trades (again at 800). Primary: mean P&L per trade after commission. PASS: above 0 with a one-sided day-clustered
p <= 0.05 / 3 and above its baseline. FAIL: the whole 95% range below +2% a trade. NOT RESOLVED otherwise. Before a reading only counts.
The scorer `fgr_score_v3.py` is written, committed and rehearsed on made-up data (planted edge must PASS, a coin must not) before its
first reading.

## Expectation, written first
A and U: NOT RESOLVED or FAIL (mean move about 0 on 2024-25). The research's model puts break-even near 52-53% right for this form;
the 2024-25 up-side hit rate was 60%, the down side 48%. B: open.

## Addition (10 Dec 2026 ~00:55 AEST, before any forward data is scored): own dealer-gamma inputs recorded
From `RESEARCH_2026-12-10_deep-research_dealer-gamma-from-free-data_v1.md` (methods A and B): `chain_oi_recorder_v1.py` on train2 stores,
each session at 09:40 New York, the whole SPY chain out to 60 days within 15% of the price (about 4,300 options, 17 expiries) with the
previous night's open interest, IV, delta and gamma (`rec/chainoi/`). SPX index options are not on moomoo, so the measure is SPY-only.
Purpose: build the research's own measures forward (net gamma from yesterday's open interest repriced at each decision, same-day and
1-60-day buckets, scaled by dollar volume; and the break-even-band gate x hedge-pressure term) and compare them with the SqueezeMetrics
daily GEX as the gamma state for rules A / U / B. Their exact formulas and the comparison test are written in a new rules file and
rehearsed BEFORE any recorded day is scored; nothing is defined after looking.

## Scorer and rehearsal (10 Dec 2026, before any reading; only counts looked at on recorded days)
**Built:** `fgr_score_v3.py` (runs on train2 from `~/mm/ag_work`). Modes: `count` (signals and priced trades per rule and day; no price
or P&L is printed or saved), `rehearse` (made-up data only), `read --rule X [--at 400|800]` (refuses below the threshold's priced-trade
count; writes a read-only once-only marker `fgr_v3/fgr_v3_read_<rule>_<at>.json`, and a second reading of the same rule and threshold is refused).
It covers six rules: A / U / B here (alpha 0.05/3) and A_own / U_own / B_own from `PREREG_2026-12-10_own-dealer-gamma-state_v1.md`
(alpha 0.05/6). Judged form, baselines, shown forms (2- and 3-day expiries, v2's same-day ITM1, the patient-fill line, 10:30 and 11:30 only),
hit rate and signed move against a 2,000-run day-shuffle (overall), by hour and by month: as written above.
Reading word: PASS = mean > 0, one-sided day-clustered p <= alpha, mean above baseline; FAIL = whole 95% range below +2%; else NOT RESOLVED.

**Signals against the historical code (`rb2` / `rb3 daystate, kthr` / `gmt signals`):** the formulas are ported line for line (ADV20$ from the
20 earlier rows, latest GEX row strictly before d, median of the 126 earlier finite GEX_norm values, RV20 with ddof 1, sigma_hyb, k).
Differences forced by the forward data: (1) dollar volume = daily close x volume from moomoo's daily bars (v1's text) instead of the sum of
1-minute close x volume; (2) the daily return for RV20 is close to close on moomoo's forward-adjusted daily bars instead of the last
regular-session minute against B_prev_close; (3) VIX(d-1) is the Cboe file's close for the latest date before d instead of `L4_vix_prev`;
(4) the move m uses the snapshot's SPY price (v1's text), not the close of the 1-minute bar ending at the decision minute as `rb2` / `gmt` did
(a few seconds apart); (5) strikes come from the snapshot's price, as m. The recorder stores only moomoo's default forward-adjusted daily bars,
not the unadjusted ones v2 names for the ex-dividend fix (see [fill] 2).

**[fill] choices (not fixed by v1-v3):**
1. SPY_daily.csv is rewritten each day with a 400-day window; `count` keeps dated copies in `fgr_v3/`, and day d takes its state from the
   earliest copy that holds it. `count` must run at least every ~6 months (monthly as planned) or early days lose their 146-day history.
2. Previous close = `last_close` of the day's first stored 1-minute bar (moomoo's previous close as of that evening's file, so later
   adjustments never reach it). It carries the dividend cut on an ex-date only if moomoo's adjustment includes cash dividends; the first
   ex-date in the record (about 18 Dec 2026) shows whether it does.
3. A day is scored only if the GEX row and the VIX close it uses are dated the previous trading day (else it waits, counted). The own-state
   rules need only the VIX close and their own state row.
4. |delta| nearest 0.70 among contracts with a finite non-zero vendor delta; a tie goes to the strike nearer the money. The strike is chosen
   first, then a positive ask is required (else not priced, as `gmt`).
5. Exit when the contract has left the exit snapshot's +-8 strike window (a big move in its favour): the deepest quoted strike's bid plus the
   extra moneyness times the bid slope of the two deepest strikes, never below intrinsic value (a lower bound by convexity). Quoted with no
   bid: intrinsic value. Both flagged and counted ("exits not at bid"). A first version used intrinsic value only; the fair-coin rehearsal
   showed it pulls the mean down by about 1 point, so it was replaced before any reading.
6. Baseline: A (and A_own) = the 0.70-delta next-expiry call at the same snapshots (as written). For U and B the signal option IS that call,
   so the literal baseline compares a rule with itself; their baseline is the same call at every decision snapshot of all scored days up to
   the reading day. Not "every snapshot of the days the rule fired": the rehearsal showed signals cluster within a day, so that set is
   mostly the rule's own trades (planted +12.9% U edge, +12.9% fire-day baseline, NOT RESOLVED). All three baselines are shown.
7. Day-clustered standard error as `gmt` cellstat; p and the 95% range from Student t with (days - 1) degrees of freedom.
8. A reading at N uses all trades on days up to and including the day the rule's priced count first reaches N (whole days).
9. Patient fill: each leg executes at mid +- 45% of the half spread (the research's "42-46% of the quoted spread" read as the effective /
   quoted spread ratio), full price when a side is missing.
10. If both the PASS and the FAIL test are met (edge above 0 but the whole range below +2%), the word says so and the owner decides.
11. Half day = the recorder's list or a 12:55 snapshot present; a missing entry snapshot = no decision at that slot (counted); a missing exit
    snapshot = signal counted, not priced.

**Rehearsal (made-up data only; `fgr_rehearsal_v3.json`, `fgr_rehearsal_v3.log`).** Synthetic records in the recorder's exact file formats
(snapshots, 1-minute and daily bars, DIX.csv, Cboe VIX file, own-state rows), Black-Scholes options at the true variance (mids are
martingales with no drift), $1 strikes in the recorder's +-6 / +-8 windows, one half day, one missing snapshot, one missing own-state row.
Each record runs until every rule has 430+ signals (600-880 days). Parity: on all 50 records the scorer's gamma state, sigma and every
signal matched the generator's independent computation (0 mismatches).
- (a) Planted edge (log drift 0.15% an hour in the signal direction after each firing decision), 5 seeds each: planted on A / U / B ->
  A, U, B PASS 15/15 (judged mean +7.7% to +13.7%); planted on the own state -> A_own, U_own, B_own PASS 15/15 (+6.8% to +12.1%).
- (b) Coin (no drift), 20 seeds x 2: with realistic spreads 0 PASS in any rule; fair coin with zero spread (cost = commission only)
  0 PASS except B once (seed 203, p 0.0164, mean +3.2%). At most one per rule: met.
- (c) Guard: a second reading of U at 400 refused (marker present); B at 800 refused (430 priced); a threshold of 500 refused; A at 400 on
  a 120-day record refused (128 priced) and left no marker; six read-only markers written; `count` output holds no price or P&L field.
- Exits not at the bid in the rehearsal: 3-6% of trades on the coins, 8-28% with a planted edge (big moves leave the strike window).

**Counts so far (first `count`, 10 Dec 2026, train2):** days recorded 1 (9 Dec), scored 1, no slot missing. Signals / priced:
A 1 / 1, U 0 / 0, B 0 / 0, A_own 1 / 1, U_own 0 / 0, B_own 0 / 0. No P&L computed.

## Erratum (10 Dec 2026, Brisbane; adds a line, changes no rule)
- The statement in "Addition" that "SPX index options are not on moomoo" was wrong: moomoo serves SPX, SPXW (and SPXO) options under the code `US..SPX` (only the index quote itself is refused). They are recorded daily from 10 Dec 2026 by `spx_chain_oi_recorder_v1.py` (`NOTE_2026-12-10_spx-chain-recorder_v1.md`). The measures and rules in this file stay SPY-only as written.
