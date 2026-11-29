# Claude's audit of `PROPOSALS_ANTIGRAVITY_2026-11-23_improve-auc_v1.md` (23 Nov 2026)

## Method audit (Antigravity section 1): no hidden bug caps the scores at 0.55
**A4 (pooled-AUC base-rate bias): REAL, but it does not hold C2f down.** Checked on saved predictions; no new fit, no ledger.

| Model | Pooled AUC | Mean per-year AUC | Zero-skill null, pooled | corr(year base rate, year mean p) |
|---|---|---|---|---|
| C2 long (no flow) | 0.5337 | 0.5384 | 0.4774 | -0.10 |
| C2f long | 0.5489 | 0.5474 | 0.4774 | +0.61 |
| C2f short | 0.5539 | 0.5509 | 0.4678 | +0.75 |
| S1 trend | 0.4862 | 0.4857 | 0.4764 | +0.41 |
| S2 fade | 0.4658 | 0.4823 | 0.4608 | -0.92 |

- A model that only knows the base rate scores 0.46-0.48 pooled, so the pooled metric is biased down for base-rate-only models.
- C2f's real models track the year base rates in the RIGHT direction, so the pooled AUC is slightly HIGHER than the per-year mean.
  The per-year metric would not lift C2f.
- S1 and S2 are below 0.50 even WITHIN years (0.486 / 0.482): a genuine failure, not this bias.
- **Change kept for later tests:** report both pooled and mean per-year AUC.

**Other items:**
- **A1** (min_child 1,000 with subsample 0.8): real for small samples (S2: LightGBM made no splits); on C2f it limits depth-2 trees.
  A deliberate regularisation chosen after Stage 2's overfitting, not an error. A lighter setting is a legitimate pre-registered
  change.
- **A2** (uniqueness weights put 2.1x weight on 10:00 vs 14:30): the arithmetic is correct and it is AFML's intended behaviour, not
  a bug. Whether late rows deserve more weight is an empirical question.
- **A3** (outliers, no clipping): plausible for 2020 (C2 base 0.50 that year). Clipping / robust scaling is a reasonable change.
- **A5-A8:** valid notes, minor.
- **A9:** agreed, not a drag.

**Net:** the fixes could add perhaps +0.01 to +0.02. Antigravity itself puts clean SPY direction at about 0.58 (median).

## Proposals: Claude's ranking
| Rank | Proposal | Verdict |
|---|---|---|
| 1 | **P1, 0DTE straddle mispricing** (synchronized call + put prints, entry from bar m + 1, 16:00 intrinsic exit, explicit cost haircut, short- and long-vol heads, 1-minute-delay kill test, 2016-19 vs 2020-23 split) | **Run.** The only route that uses the strong signal (0.81) against the market's own price. |
| 2 | **P2, C2f-Clean** | **Run only in an "all 8 times" version** (C2 + offset rows), NOT "13:00-15:00 only". The late-session focus was chosen after seeing results (R2 and per-time behaviour), so it is selection. Keep the method fixes, decomposed flow, AAPL / TSLA and previous-day flow. Expected about 0.56-0.58: mainly the definitive answer on whether share direction can reach 0.60. |
| 3 | P3, activity-gated direction | Later, and only if P2 lands at 0.57-0.59. The gate thresholds were set with knowledge of the results; the random-subset control is essential. |
| 4 | P4, move vs VIX-implied | Skip as a candidate. VIX is a 30-day implied, so beating it intraday is a weak benchmark. It is only a pre-screen if P1's data fails. |
| 5 | P5, ES / NQ overnight | Skip for now: the expected AUC is 0.56-0.59, below the bar. |

## Caveats to tell the owner
- **Data for P1:** 0DTE expiries were Mon / Wed / Fri only before late 2022 (72 expiries in 2016 vs 250 in 2023). The synchronized-print
  rule may leave few rows in 2016-19, so the interval will be wide.
- **Money test for P1:** even a P1 pass at >= 0.60 needs real bid / ask quotes (OPRA, paid; the owner's decision). Trade prints plus a
  haircut are a first look only.
- **Seen data:** everything on 2016-23 has been seen. Any pass is confirmed only on the sealed 2024-25 lockbox.
