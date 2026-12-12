# PREREG 2026-12-12 - 15m in-window, STEP 2 (entry rules on Polymarket trade history; develop Oct, judge ONCE on 1-15 Nov), v1

Written before any Polymarket outcome is joined to any model value (12 Dec 2026 ~09:30 AEST). Model = Step 1 (`PREREG_2026-12-12_iw15-step1-model_v1.md`;
its choice rule decides residual vs recalibrated P_fair). Design critique: Fable (`reviews/fable_design_answer_v1.md`) - adopted: Step 2 can only KILL or
LICENSE Step 3 (real asks); conservative fill; delay at the measured timestamp lag; one primary cell; small dev search; +3c bar.

## Facts measured before writing (no outcomes)
- **data-api trade timestamps** (`iw15_apilag_v1.py`, 16 recorded markets, 1,618 trades matched to our websocket trades): api_ts - match time median +0.30 s,
  p5 -0.62, p90 +0.99, p99 +1.27 s (integer-second stamps, not block time). Taker side field agrees 100% (1,357 BUY, 261 SELL). So a print stamped s was matched
  in about [s - 1.3, s + 0.8].
- **ask minus print** on our recordings (11 Dec 14:00-22:00 UTC, 121 markets, 28,802 side-seconds; `iw15_rec_gap_v1.py`): best ask at the end of a second minus
  the side price of that second's prints, p75 by coin: BTC 0.010, ETH 0.010 (0.020 at 0.45-0.70), SOL 0.0145, XRP 0.020. **h used: BTC 0.01, ETH / SOL / XRP 0.02.**
- Trade files are not capped (17,386 markets Oct - 15 Nov, 0 capped; median 120 prints a window).

## Data
- Markets: pm_ud 15m, TWAP wording, BTC / ETH / SOL / XRP. **DEV = t0 in October 2026 (UTC). JUDGE = t0 in [1 Nov, 16 Nov) (data ends ~15 Nov 08:00-09:30 UTC).**
  Outcome = official `up`. Prints: `iw15/pm_trades_v1.parquet`.
- Model chance q_Up at every second s in [30, 895] (`iw15_build_v1.py grid`), q_Down = 1 - q_Up.
- E2 pre-open decision (to split "E2 did not trade" / "add-on"): E2 walk-forward chance (`iw15_e2wf_v1.py`, models trained before each month) and the pre-open
  print p (crypto_pm15 rows, last second with prints in [t0-65, t0-5)); E2 traded side X if chance_X - 0.0175 - 0.03 >= p_X + h_pre and p_X + h_pre <= 0.60
  (h_pre 0.005 BTC, 0.010 ETH, 0.015 SOL / XRP as in the earlier history tests). Windows without p count as "E2 did not trade".

## Simulation (identical for every arm)
- Decision second n = t0 + s. Reference side price r_X = side price of the LAST print stamped <= n - 1 (Up-equivalent; Down = 1 - it), only if stamped >= n - 10.
  Estimated ask a_X = r_X + h(coin). Model value used = q at second s - d (delay d; it uses Binance bars <= t0 + s - d - 1). **Primary d = 2 s**; shown d = 5, 10, 20.
- Signal(n, X) = arm condition with (q, a_X). Must hold at n AND at n - 5 (each with its own reference price and model value).
- **Fill**: the FIRST taker BUY print of side X stamped in [n + 1, n + 10]; fill price = max(that print, a_X). None -> unfilled (reported with what it would have
  made at a_X). One entry per market per arm (the first filled signal); after an unfilled signal the market stays open for later signals.
- Fee = rate x fill x (1 - fill), rate 0.05 BTC / 0.01 others. P&L a share = won - fill - fee. $ at $3 = 3 x P&L / fill. Day = AEST (UTC + 10 h).
  Daily Sharpe = mean / sd of daily $ (0 on days without trades) x sqrt(365).

## Arms
- **P (primary, model)**: s in [60, 600] (tau 840-300 s), a_X in [0.55, 0.80], side ahead (sign(D) agrees with X), q_X >= a_X + fee(a_X) + m.
  Universe "E2 did not trade". m chosen on DEV from {0.02, 0.03, 0.05} by highest DEV daily Sharpe (owner's rule) with >= 30 DEV trades; else 0.03.
  Shown, not judged separately: add-on (markets E2 traded, X = E2's side only), all markets; avoid-variant G1 (skip s 540-660 with a_X 0.70-0.80).
- Owner's practitioner claims (Gemini; unverified), pre-registered as three secondary arms, NO dev tuning, all markets:
  - **G2 early breakout (model-free)**: first n with s in [60, 300] where r_X >= 0.80; buy X if a_X <= 0.85.
  - **G3 late "impossible candle" (model)**: s in [855, 888] (tau 12-45 s), q_X >= 0.96 and a_X <= 0.89.
  - **G4 favourite vs longshot (model-free)**: first n with s in [300, 840] where r_X in [0.75, 0.92] (other side <= 0.25).
  - G5 (fee r = 0.01 coins better): shown as the per-coin split of every arm.
- Informational (not an arm): label flip rate Binance-rebuilt vs official on DEV and JUDGE by coin.

## Bar on JUDGE (1-15 Nov), per arm, at d = 2 s - LICENSE for Step 3 only if ALL:
1. >= 30 filled trades; mean P&L >= **+3c a share** after fee;
2. day-block bootstrap (AEST days, 10,000 draws, seed 1212) 2.5th percentile of mean P&L > 0;
3. at d = 5 s the mean P&L is still > 0;
4. model arms (P, G3): information test b > 0 with day-clustered 95% lower bound > 0 in y_X ~ offset logit(fill) + b (logit q_X - logit fill) over the filled trades.
Shown: trades a day, won %, mean fill, c a share, $ at $3, daily Sharpe, fill rate, unfilled would-have, by coin and side; Sharpe of E2 + arm together is not
computable here (no E2 real asks in Oct/Nov) - deferred to Step 3.
Secondary arms (G2-G4) are three extra looks: a license from one of them is reported with that caveat. Any license leads ONLY to Step 3 (real asks, recordings).

## Expected, written first
- P: ~25% to license (Fable ~50% "for the wrong reasons"; the conservative fill removes most print bias). G2 ~15%, G3 ~10% (basis / Chainlink in the last 45 s),
  G4 ~10% (A1 / A20 found favourites fair).
