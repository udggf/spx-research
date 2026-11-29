# PREREG: fifth batch of playbook candidates (written 24 Nov 2026, 16:31 AEST, before any was tested)

Owner, 24 Nov 2026: "Need more than 1 strategy keep trying". Batch four (I1 to I5) found nothing.

The 13 rules tried so far point one way: the two that work (B, G3) are held overnight or for several days and buy weakness or
hold strength in an uptrend; every intraday and calendar rule failed. This batch therefore stays in the family that works and tests
its best-documented remaining member. Definition of FOUND unchanged (`PREREG_2026-11-24_playbook-H-intraday-momentum_v1.md`,
section 0); N = 15 after this batch. Engine, periods and the test pass rule are Playbook F's.

## 1. Candidates

| | Situation | Rule | Reason |
|---|---|---|---|
| **J1 weak close in an uptrend** | SPY finishes the day near its low while above its 200-day average | At 15:50 ET compute IBS = (price - day's low) / (day's high - day's low) from the one-minute bars up to 15:49. If IBS < 0.20 AND the price (dividend-adjusted) is above SMA(200): buy in the closing auction; sell in the next day's closing auction. One-day hold; a new signal the next day is a new trade. | "The IBS Effect: Mean Reversion in Equity ETFs" (Pagonidis 2013): a close near the day's low has been followed by an above-average next day in index funds for decades. It is a one-day cousin of Playbook B (which needs a two-day RSI collapse and trades about nine times a year); it should trade about four times as often. 0.20 is the paper's threshold. |
| **J2 the day after a weak close** | The same signal, day session only | Same signal as J1; buy at the next day's 09:30 open, sell at that day's close. | J1 contains a night, which G3 (overnight in an uptrend) already owns. J2 is the part of J1 that G3 does not have, so that the two can be counted as separate strategies. It is also the form the owner prefers: enter in the morning, hold to the close. |

**Details.**
- Signal from the minute bars 09:30 .. 15:49 (the 15:49 bar's close as the price) on full sessions; on the few half-days the daily
  bar is used. SMA(200) is the average of the previous 199 adjusted closes and the adjusted 15:50 price.
- Fills: official close and, for J2, the 1-minute 09:30 open. Costs: J1 $0.009 a share (two auctions); J2 $0.019 a share ($0.009
  plus $0.01 slippage for the opening market order). Dividends added where held across an ex-dividend open. SPY shares, no leverage.
- Unit for the pass rule: the trade (one a day at most).

## 2. Reported beside the rules, not part of them

- The textbook version of J1 (IBS from the finished daily bar) to show what the 15:50 cut-off costs.
- The base rate: the same window on the other uptrend days.
- J1 split into its night and its day; how many entries fall while Playbook B is entering or holding, and the mean on the others.
- Robustness, not new rules: J1 and J2 on QQQ, IWM and DIA with their own bars and 200-day averages (no dividend adjustment, which
  counts against them), test 2016-23 and check 2024-01 .. 2025-10.

## 3. Disclosures

- This is the same idea as Playbook B with a different trigger, so a pass is a more frequent form of B, not an unrelated strategy.
  Overlap with B is reported so the owner can judge.
- The IBS effect is well known and has been tested by many people on these years; a pass here mostly confirms a known effect.
- Ledger: +2 rules (15 today).

## RESULT (24 Nov 2026, 16:31 AEST; `playbook_J_weak_close_v1.py`, output `playbook_J_out_v1\`, log `playbook_J_out_v1.log`)

Engine check first: Playbook B's trades reproduced in all three periods.

**Neither is FOUND. J1 is a near miss: it passes the plain test and holds on the check, but is not above zero at the stricter level.**

| Candidate | Period | Trades | Winners | Mean a trade | One-sided 95% bound | At 5% / 15 | Total | Years positive | Verdict |
|---|---|---|---|---|---|---|---|---|---|
| J1 weak close in an uptrend | Test 2016-23 | 251 | 60.6% | +0.112% | +0.016% | -0.050% | +28.0% | 6 of 8 | plain test **PASS**, stricter level **FAIL** |
| | Check 2024-26 | 88 | 61.4% | +0.279% | +0.142% | +0.047% | +24.6% | 3 of 3 | holds |
| J2 the day after a weak close | Test 2016-23 | 251 | 56.6% | +0.015% | -0.066% | -0.120% | +3.7% | 4 of 8 | **FAIL** |
| | Check 2024-26 | 88 | 59.1% | +0.100% | -0.009% | | +8.8% | 3 of 3 | positive, not clear of zero |

- **J1 is mostly the night G3 already holds.** Its +0.112% a trade splits into +0.094% for the night and +0.021% for the next day session (test); +0.178% and +0.103% (check). The same close-to-close window on the other uptrend days earned +0.036% (test) and +0.033% (check). So the useful reading is: G3's nights after a weak close earned about 2.5 times an ordinary uptrend night. That is an observation about G3, found after the fact, not a new rule.
- **It is fragile to the timing of the signal.** With IBS taken from the finished daily bar (the textbook form) the test-period mean is only +0.015% a trade (267 trades); the 15:50 form and the textbook form agree on 185 days. The check period is less sensitive (+0.215%).
- **Overlap with B:** 56 of 251 test entries (21 of 88 on the check) fall while B is entering or holding; on the others J1 averaged +0.119% (test) and +0.163% (check).
- **J2** (the day session alone) is not there in 2016-23.
- **Other funds (robustness, no dividend adjustment):** QQQ passes the plain test for both J1 (+0.150% a trade, 238 trades) and J2 (+0.125%), and is positive but not clear of zero on the check (+0.213%, +0.114%, 63 trades). IWM and DIA fail the test (IWM J1 +0.120% with the bound just below zero, check -0.017%; DIA +0.028%, check +0.081%).

**Ledger: 15 rules tried on 24 Nov, one FOUND (G3).** Positive in both periods but not proven: G2 (volatility-spike bounce), I3 (before the Fed), J1 (weak close in an uptrend). These three are observation lines for forward tracking; none is a playbook.
