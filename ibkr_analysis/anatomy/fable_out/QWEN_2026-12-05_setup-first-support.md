# Supporting review — settling A vs B, and what both missed

Labels: (a) measured in data we hold, (b) convention, (c) inference. Anything I say "measure" about is measurable from SPY 1-min bars + option TRADE bars + the IBKR log — nothing else.

## 1. Scorecard S4 — verdict: B (drop the gate), keep only a count tally
Reasoning: the harmful part is the gate ("mean must rise with vote count") plus the vote sum itself — `WM` is built from `N`,`L`,`M`, so one event gets three votes (c), and vote `A` doesn't exist before 2023 (c). A's shrunk version still picks the confluence count by returns on 2018–2020, where SPY was ~$270–370 and there was no daily 0DTE (b), so the chosen count transfers badly.
Do instead: fix confluence at **≥1 of {trend+EMA pullback, HTF wick > trailing 70th pct, EMA reject}** as primary (B's trend-vs-level collision is real (c)); declare ≥2 as a secondary cell. Use 2018–2020 SPY bars for a **count-only** tally by confluence, no P&L, no gate.

## 2. Strike — verdict: B (ATM primary), but defined by moneyness, not delta
Reasoning: with no quotes we cannot compute delta or IV (a — the file is trade OHLC only). So declare "nearest strike, 0–0.3% ITM", skip premium < $0.60. Arithmetic at SPY ~$600 (not $500 — both used stale spot (c)): 1% ITM = $6 strike ITM, premium ≈ $6.1–6.4, delta ≈ 0.87 → +5% needs ≈ **36c of SPY** per trade; ATM premium ≈ $1.5–2.5 morning, delta ≈ 0.5 → +5% needs ≈ **20c** (c). Prior gross edge was 12c (a). Keep 1% ITM as a declared secondary result (A's point stands).

## 3. Time stop — verdict: both, 20 min primary / 60 min secondary
Reasoning: don't argue theta, measure it. From the option bars, take same-contract minutes where |SPY move| < 0.05% and compute median option return over 20 vs 60 minutes, by time-of-day (a, available). That table decides the primary before the run and replaces B's asserted "11% overpriced" (unverifiable with trade-only data (c)).

## 4. Pass bar — verdict: B's +5%, with ATM, plus an "inconclusive" outcome
Reasoning: A's +3% buys nothing, because the day-cluster 5% lower bound already binds harder. ATM per-trade SD ≈ 30% of premium (c, measure on placebo); at n=200 with 5-session clustering, SE ≈ 2.4%, so LB>0 needs ≈ +4% and 80% power needs ≈ +6% (c). A's SE of 1.4% at 150 trades is i.i.d. and ignores clustering (c). Pre-write: **n<200 or power<50% ⇒ inconclusive, not fail, not pass.**

## 5. Prices — verdict: neither; a measured bracket from trade bars
Reasoning: A's ask-in/bid-out 5 seconds after signal is unimplementable — we hold no quotes (a). B's flat 6c/3c is a guess we can replace with measurement. Honest fill rule: entry minute = t+1; **optimistic = open of t+1; pessimistic = high of t+1 for buys / low of t+1 for sells**; primary result = pessimistic. Add fees (below). Skip and count minutes with no print. Publish the within-minute (high−low) cost table by time-of-day and moneyness (a) instead of 3c/6c.

## 6. Split — verdict: B's split, with two repairs
Reasoning: 2022–2023 design / 2024–2025 validation is right, but (i) the readings were chosen on 2022–2025 (a), so 2024–2025 is a *holdout-lite*, not clean; (ii) B's step 9 evaluates pass rules on the **full 2022–2025** after selecting a variant on 2022–2023 — that re-leaks (c). Pass rules must be computed on **2024–2025 only**; 4-year figures are descriptive.

## 7. What BOTH missed
- **Fees.** Neither added commissions. Round trip ≈ $1.30–2.00/contract ≈ **1.3–2.0c per share-equivalent**: 0.7–1.0% of a $2 ATM premium, 2–3% of a $0.60 option (b). This is separate from spread.
- **2021 cannot be an option reserve.** Option bars start 2022 (a). B's "report 2021 separately" and A's reserve discussion both miss that 2021 has zero option prices. The only clean test is data after the file end / a forward log.
- **A's 300-moment blind replay is forbidden** — owner does no chart replays. Substitute: his IBKR timestamps *are* the recorded decisions. Score his actual entries vs detector triggers vs matched random moments, same plan, same costs (c).
- **B's vertical-spread fallback breaks the mandate** (sell leg = margin, buy-only account) (b). Drop it.
- **Coverage and ordering.** Trade bars exist only when trades happened; no volume field, no intra-minute sequence (a). Report skip rate and score skipped signals separately — otherwise the fill filter silently selects winners (c).
- **Expiry calendar is measurable, not a memory contest.** A says Apr–May 2022, B says mid-Nov 2022 for Tue/Thu. Settle by first appearance of each expiry in the option file (a). Skip pre-listing days; don't invent 1DTE substitutes.
- **Scale drift.** $5 grid = 1.8% of SPY in 2018 vs ~0.8% in 2025 (c). Fake-level shifts of $1.70/$2.30 are not comparable across years — shift by **0.4 × trailing 20-day ATR** (c).
- **Effective sample = days, not trades.** ~150–400 trades over ~970 sessions ⇒ ~0.2–0.4/day; n_eff is days-with-trades (c). Neither computed it.
- **Multiplicity.** Open/day × 2 strikes × 2 time stops × confluence 1/2 × trigger-only/fake/placebo/fixed holds ≈ 15–20 cells (c). Declare **one primary cell**; everything else descriptive.
- **SPY R ≠ option R.** Gamma makes a 1.5R SPY target ≠ 1.5R in premium (c); report both, and cap the 2-per-day count *including* the re-entry.

## 8. Regimes (owner's question)
With 150–400 setups: **two splits, descriptive only, no gates, no reweighting.** Known at decision: SPY above/below its trailing 200-day mean, and 20-day realized-vol tercile (trailing) (b). We hold **no VIX or term-structure data** (a) — drop that suggestion. Calls vs puts reported separately. Year (2022 fall, 2023 recovery, 2024 rise, 2025 April drop) is already the practical regime proxy. Per-cell n will be 20–80, so a per-regime pass rule is noise (c). One pre-written guard: if >70% of net P&L sits in one cell with n<40, label the result **"regime-specific, unconfirmed."** Primary weighting = equal per trade; equal-per-day as robustness.

## Final 12-step plan (only data we hold)
1. Owner writes the setup in his words; metadata-only audit of his IBKR log (entry clock, moneyness, hold minutes, re-entry gap, **all** entries incl. losers). No replays, no P&L used for design.
2. Data audit from option bars: 0DTE expiry calendar by first appearance; print coverage per minute; within-minute high−low cost table by time/moneyness; flat-SPY theta table for 20 vs 60 min.
3. Code exact bars: t−1 touch + ≥40% wick, t ≥50% body. 1-min module 09:31–09:40; 5-min module 09:40–14:30. Levels: $5 grid + prior-day/2-day/week H/L + opening range. All percentiles trailing 252 sessions.
4. Freeze plan: ATM nearest strike (0–0.3% ITM), premium ≥$0.60, same-day expiry only (no next-day switch); stop = SPY trades 3c past wick tip, risk clamped $0.25–$1.50; target 1.5×risk; **time stop 20 min primary, 60 min secondary**, flat by 15:50; one re-entry on a 1-min close back inside the level within 10 min; ≤2 positions/day counting re-entry.
5. Fills: minute t+1, optimistic open / pessimistic high-buy & low-sell, **primary = pessimistic**, +1.5c round-trip fees; skip if no print or cost proxy >8% of premium; log skips.
6. Rehearsals: price-spoiler after a random minute, shuffled days, planted +5% (must detect ≥80%), fill-timestamp ordering, no full-sample statistics.
7. Count-only dry run 2022–2023 (+2018–2020 SPY tally). One pre-written fallback: if pace <300 setups/4 years, drop confluence to trigger-only. Freeze code.
8. Publish power statement: measured SD, n_eff from day clustering, detectable mean = 2.5·SD/√n_eff. No validation P&L yet.
9. Design run 2022–2023 once: primary cell + controls (trigger-only, fake levels shifted 0.4×ATR, **1,000** placebos matched on time/side/stop distance, fixed 5/20/60 holds, 60-min variant, 1% ITM secondary). Nothing selected here except the step-7 fallback.
10. Validation run 2024–2025 once, frozen. Pass = pessimistic mean ≥ **+5%** of premium; day-cluster 5% LB>0 (5-session blocks, 20,000 draws); ≥95th pct of 1,000 placebos; ≥ fake-level mean +2 points; n≥200; positive in both years. Otherwise fail, or **inconclusive** if n<200/power<50%.
11. Owner-record natural test + sizing: his timestamps vs triggers vs matched random, same costs, day-cluster CIs; fixed-risk sim ($100/stop, ≤2/day) and 1-contract dollar P&L (expect $10–30/trade, not 10x).
12. One reserved forward test, rule pre-registered today (mean>0 at pessimistic fills and ≥half the validation mean, n≥50) on data after file end; start a timestamped forward log, 1 contract. No 2021 option run — no data. A 2–3 weight filter only after a pass and ≥300 events.