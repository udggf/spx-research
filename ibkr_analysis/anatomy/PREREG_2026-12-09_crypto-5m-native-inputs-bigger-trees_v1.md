# PREREG: a 5-minute model with inputs made for 5 minutes and a bigger tree model (9 Dec 2026, 08:35 AEST, Claude) - before any number

**Owner, 9 Dec:** "We need more input and tree for the 5m even o think moving 15m data across dont make sense."

Current best: M3-5m (M3 v2's inputs, mirror training; check Mar - Oct 2026 AUC 0.5916, log loss 0.67992; at the real asks ~+10.4% a trade on 241).
Its inputs were built for the 15-minute market (they include 15-minute and 60-minute candles and the other coin's 15-minute structure).

## Already tried (crypto session ledger, side-session-notes/crypto_failed_ideas_2026-12-09.md) and how this differs
- E3 purpose-built BTC 5m model (old single-price rule): 58.6% right, -1.8% per $ at 0.582. E13 raw-candle learner, E14 in-window learner: fail.
  B20 bigger / other training recipes on the 15m model: worse. A28 head start on the ETH 5m TWAP series: -7.95% per $.
- Different here: the label is the new TWAP-60 rule; the inputs read the last 10 minutes second by second, including how far the price already sits from
  the part of the start average that is known 5 s before the open; tree size is chosen on a held-back part of 2025, never on the check months.
  Expect the same lesson (the market prices this) to be the main risk.

## Native inputs (all from Binance 1-second mids and volume up to 6 s before the open; `crypto_5m_native_v1.py`, train2)
- Head start: price at t0-6 s against the mean of t0-60 .. t0-6 s (55 of the start average's 60 s), in bp and over 1-second volatility.
- Returns over the last 10 / 20 / 30 / 60 s over volatility; 60-s slope; up seconds minus down seconds in the last 60 s; place in the 60-s and 300-s
  range (centred); the in-progress previous window (known start average against the one before).
- Six 10-second candles and four 30-second candles: body over volatility and wick balance (lower wick minus upper wick over range).
- Volume: last 60 s against the last 10 minutes, last 10 s against the last 60 s, volume-signed direction of the last 60 s; 1-second volatility over
  the last 300 s and the 60-s / 300-s volatility ratio.
- Other coin (ETH for BTC, BTC for the others): its head start, 30-s return and 60-s slope.
- Mirror training as in M3 (signed inputs flipped, unsigned kept, label flipped).

## Models
- N1 = native inputs only. N2 = native + v2-5m inputs + M3's 1-minute and 5-minute inputs (no 15-minute, no 60-minute, no other-coin 15-minute).
- Tree size, fixed method: XGBoost, learning rate 0.03, subsample 0.8, columns 0.8, min child weight 20; depth 4 / 6 / 8, each with up to 3,000 trees
  and early stopping (100) on held-back Oct - Dec 2025 after fitting Jan - Sep 2025; the depth with the lowest held-back log loss is kept with its tree
  count, then refit on all 2025. The check months are never used to choose.
- Fit BTC + ETH 2025; judged on Mar - Oct 2026 BTC + ETH against M3-5m.

## Bar (same form as before, now against the current best)
- **HELPS** only if: log loss below M3-5m's (0.67992) AND AUC at least 0.003 above M3-5m's (0.5916) AND Up share within 2 points of the settled share.
- Shown at the real asks (not pass / fail): BTC hs5m books 20 Nov - 6 Dec and last night's four coins, same rule (side chance >= ask + fee + 0.03,
  ask <= 0.60, fee 0.05 BTC / 0.01 others).
- Each that HELPS joins the 15 Dec read beside the others, on windows from 9 Dec 08:00 AEST on; the bar there is unchanged and must be cleared on its
  own; among those that clear, highest Sharpe.

## Expected, written first
- N1 AUC 0.58 - 0.60 (the head start carries most of it); N2 0.59 - 0.60. Chance either HELPS ~30%. Chance that a helper also does better at the
  asks than M3-5m ~20% (the market sees the same seconds).

## RESULT (9 Dec 2026, 08:37 AEST): N2 HELPS on the unseen months, N1 just misses; bigger trees did not help; at the real asks both do WORSE than M3-5m
`crypto_5m_native_v1.py` (train2; early5m/native_v1.out; models m5_native_N1_v1.json, m5_native_N2_v1.json, frozen now).
- Tree size on held-back Oct - Dec 2025: depth 4 won for both (N1 229 trees, N2 396); depth 6 and 8 were worse. Bigger trees do not help here.
- Check Mar - Oct 2026 (141,120 windows): M3-5m log loss 0.67992, AUC 0.5916 | N1 native 0.67895, AUC 0.5942 (+0.0026, under +0.003): **no** |
  **N2 native + v2 + M3 1m/5m 0.67789, AUC 0.5972 (+0.0056), right 60.7% where >= 0.55: HELPS.** Up share 50.3 - 50.4% (settled 49.7%).
- Strongest inputs: the head start (hs_z, hs_bp), the last 30-s candle body and the 30-s return, in both.
- At the real asks (shown): BTC hs5m 20 Nov - 6 Dec M3-5m 117, +12.1% | N1 125, +6.3% | N2 143, +5.6%. Last night four coins M3-5m 124, +8.7% |
  N1 90, won 44.4%, -10.3% | N2 89, won 44.9%, -9.5%.
- Reading: the second-by-second inputs read direction best, and they read it mostly through the head start, which is exactly what the market prices;
  so the trades that still clear the ask are the ones where the market knows better. M3-5m, which reads candle structure and not the head start, is the
  only model positive at the asks on both sets. Same lesson as the crypto ledger (A28, E14).
- Against what was written first: N1 0.5942 and N2 0.5972 inside the 0.58 - 0.60 expected; the risk written (the market prices it) is what happened.
- Per the rule, N2 joins the 15 Dec read (five models on the same days now: v2, v3, M3-5m, BLEND, N2); a pilot candidate must clear the bar on its own.

## INDEPENDENT REVIEW (9 Dec 2026, 08:52 AEST; Fable reviewer, read-only) - what it changes
Owner asked whether tonight used the interaction-test design of SPEC_2026-12-03_non-hardcoded-interaction-map_v1.md (N6: additive control vs mapped
surfaces vs randomized trees). It did NOT. Findings checked by Claude where marked:
1. CHECKED: the BTC hs5m set is mostly the OLD single-price rule and only windows the old recorder picked. M3-5m's 117 BTC trades: 110 old rule
   (+13.6%), 7 TWAP rule (-10.9%). So tonight's real-ask evidence on the CURRENT rule is one night (8 Dec): M3-5m 124 trades +8.7%, t 0.95.
   "Positive on both sets" and "M3-5m is the front-runner" are withdrawn: it is one of five unproven candidates.
2. The claim "M3-5m reads candle shape, not the head start" is wrong: the last 1-minute candle (t0-65..t0-5) is a coarse reading of the head start.
   Tonight's gaps at the ask between models (about +-9 to 10% a trade on ~100 trades) are within noise.
3. No interaction is shown either way: no additive control, greedy trees, whole-sample AUC only. The AUC order between input sets is real (gaps
   0.006-0.014 against ~0.0015 noise), but the check months have now been read six times.
4. CHECKED: contraction_break (a v2 vote) was dead on 8 Dec in tonight's scripts (built from 8 Dec only: 0 fires; built from 7 Dec: 15). It hit v2,
   v3, BLEND and N2, not M3-5m. Small, but the 15 Dec build must start at least one day before the first scored window.
5. Every t tonight treated trades as independent; four coins in one window move together, so t is overstated.
Proposed for the 15 Dec read (owner to decide, before any forward book is opened): clustered t (per-window sum, hour-block bootstrap); one primary
model named now, others need t >= 2.0; an information test on all book windows (result on market price as offset + model log-odds); forward windows
from the last freeze (08:37 AEST); stake covered by recorded size at the best ask; per-coin report; a pass = a second forward week, not a pilot figure.
Proposed next test: the three-arm interaction design at 5 minutes, cheap first step = M3-5m inputs at depth 1 / 2 / 3 inside 2025 and its AUC inside
head-start tenths.
