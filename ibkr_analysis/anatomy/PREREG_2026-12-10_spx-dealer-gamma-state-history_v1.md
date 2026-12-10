# PREREG sgx1: our own SPX dealer-gamma state from daily SPX open interest, in place of the SqueezeMetrics state, in the rb2 follow rule (v1)

Written 10 Dec 2026 (Brisbane), before the open-interest files are built and before any outcome of this test is computed. Owner: "Sure as
long as have momey" (the Databento SPX open-interest pull, about US$14.5 on friend2) and the standing "All approved" (10 Dec).
**Why.** `RESEARCH_2026-12-10_deep-research_gamma-formulas-plain-text_v1.md` (outside evidence, unverified figures): SPX is about 94% of
S&P option open interest and SPY alone can show the opposite dealer sign; the rb2 low-gamma follow rule (SqueezeMetrics GEX / dollar
volume, at or below its 126-day median) called direction right on 2024-25 (g25, 55.5% vs 51.1%) but made no money (gmt). This asks
whether a state built from the full SPX chain does better than SqueezeMetrics' state in the same rule. The N6 reserved read
(`PREREG_2026-12-10_n6-reserved-year-read_v1.md`) has just failed; this is new information, not another price pattern.

## Data (US$0 beyond the approved pull)
- **SPX / SPXW open interest:** `~/mm/in/spx_oi_stats/oi_<year>.parquet` (Databento OPRA statistics, stat_type 9), one row per contract
  per session, published 09:31 New York of the session = OCC open interest after the previous session. Years 2016-2020, 2022, and 2023 to
  27 Mar. Never 2021; `holdout_2021` guard on every load.
- **Spot S:** the SPX index close of the previous session, from held data if any (the builder searches and names the file); otherwise SPY's
  previous close x the ratio SPX / SPY measured on the most recent prior day where both are held; the source used is reported.
- **Volatility:** one flat implied volatility for every contract, VIX(d-1) / 100 (no per-contract IV history is held; the common public
  approximation, said plainly). Rate and dividend 0.
- **Expiry time:** SPXW and other PM-settled series 16:00 New York on the expiry date; AM-settled SPX monthlies 09:30 on the expiry date.
  Contracts with T <= 0 at 09:31 are dropped. Expiry, strike and type parsed from the OSI symbol.

## The state (known before the session's first decision)
- M1 = sum over calls of OI x gamma(S) x 100 x S^2 x 0.01 minus the same over puts (the SqueezeMetrics-style convention).
- Flip S*: the spot on a grid 0.90 S to 1.10 S (0.1% steps) where M1 recomputed at the grid spot changes sign, nearest to S; none if no
  sign change. **NEG** if S < S*, or no flip and M1 < 0; **POS** otherwise.

## Rules and outcome (exactly the rb2 rule of `gmt_train2_v1.py` `signals()`, only the state replaced)
- Decisions at 10:30, 11:30, ... 15:30 (to 12:30 on half days, as gmt). Move m = SPY close at T / previous close - 1;
  k = 0.75 x sqrt(0.5 + 0.5 x (T - 570) / 390) x sigma_hyb, sigma_hyb = min(VIX/100, 1.15 x RV20) / sqrt(252).
- **A_spx:** on NEG days, when |m| >= k, call the sign of m. **(Compared with) A_sqz:** the same rule on SqueezeMetrics LOW days (gmt's own
  state), on the same years.
- **Outcome:** signed SPY return from T to T + 60 minutes (capped at 15:55), basis points; edge 3.4 bp (the audit's 1-hour figure).
- **Train** 2016, 2018, 2020 (+ 2023 Q1 shown); **judged** 2017, 2019, 2022.

## Words (primary: A_spx on judged years)
- **PASS:** mean signed bp > 0 with one-sided day-clustered p <= 0.025 AND 95% range reaching 3.4 bp AND mean above A_sqz's on the same
  judged years. **FAIL:** whole 95% range below 3.4 bp. **NOT RESOLVED:** otherwise.
- **Shown:** A_spx with the sign convention reversed (calls -1, puts +1: dealer short calls / long puts), i.e. calls on POS days; hit rates
  and always-up on the same bars; by year; up-calls vs down-calls; agreement of NEG / POS with SqueezeMetrics LOW / HIGH; the state's share
  of NEG days by year; M1 scaled by SPX dollar volume proxy (SPY dollar volume x 10) by year.

## Before the run
- Build check: total OI per day against a public figure on a few days (already: 2016 median 12.7 million contracts); gamma and flip on a
  hand-worked three-contract example (as `own_gamma_v1.py` check a and b); a check that no outcome is read while building the state.
- Power line: train-year rows, outcomes shuffled by whole days, a planted mean of 3.4 bp on A_spx calls: share of 1,000 draws that PASS
  (the "above A_sqz" clause left out of the power line).
- One run; result read-only with a start marker.
