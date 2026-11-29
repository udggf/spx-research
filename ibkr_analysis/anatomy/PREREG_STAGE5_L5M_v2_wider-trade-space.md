# Stage 5 L5-M v2: the model chooses from a wider trade space (Claude, 23 Nov 2026, 17:52 AEST; owner "Need more variation")
Fixed BEFORE any v2 outcome is touched. Identical to `PREREG_STAGE5_L5M_model-chooses-strategy_v1.md` (same decision points, 57
inputs, P2 model, CPCV, EV policy) except for the trade space and the interval level.

## Trade space (78 heads = 2 sides x 39)
- **Intraday holding times (5):** H15 / H30 / H60 / H120 / to the close, each capped at the flat bar 958 (778 on early closes).
- **Exit styles (7, for each intraday holding time):**
  - T, time exit only;
  - S05 / S1 / S2, a stop at 0.5 / 1 / 2 H;
  - B11 / B12, a stop at 1 H with a target at 1 H / 2 H (the target is checked on the bar close and filled at the next bar's open;
    the stop is checked first);
  - TR1, a trailing stop 1 H below the highest high (above the lowest low for shorts) of the bars before the current one, starting
    at entry - 1 H.
- **Multi-day, time exit only (4):**
  - HN: the next 09:30 open;
  - H1D: the next day's flat bar;
  - H3D: three sessions later, at the flat bar;
  - H5D: five sessions later, at the flat bar.
- **Unchanged from v1:** H = the previous day's ATR(14) x sqrt(60 / 390); the stop fills at the stop or a bar's open beyond it;
  $0.029 a share; dividends credited to longs and charged to shorts on multi-day holds.

## Pass rule (owner's bar), per head
- AUC >= 0.60;
- **99.936%** interval lower end > 0.50 (Bonferroni over 78);
- >= 7 / 8 years > 0.50;
- gap <= 0.05.

## Policy
- At each decision point, take the head with the highest out-of-sample EV if EV > 0. This is reported descriptively, as in v1, with
  a random-trade control.

## Ledger and prior
- **Ledger:** +78 -> strict N 428,646 -> 428,724.
- **Prior:** heads cluster at 0.52-0.55, with the to-the-close heads best. More choices raise the chance of a lucky head, which the
  Bonferroni level offsets. 0.60 is unlikely.

## AMENDMENT 1 (23 Nov 2026, before any v2 outcome is seen; owner "It can change mind and sell now"): the change-of-mind policy
- **What changes:** the v2 run itself is unchanged. A second policy, CM, is evaluated on v2's saved out-of-sample EVs
  (`L5M_v2_oos_v1.parquet`). It needs no refit.
- **Re-deciding:** at every decision point (every 30 minutes) the model decides again. The desired side = the side of the
  highest-EV head if that EV > 0; otherwise flat. All 78 heads count.
- **Changing position:**
  - If the position differs from the desired side, close it at the open of bar m + 1 and open the desired side at the same price.
  - Costs are $0.0145 a share per side, so $0.029 a round trip, as everywhere.
  - If the position is the same, keep holding (no cost).
- **The model's exits are not separate rules.** Selling is the model changing its mind; there is also the end of day below.
- **End of day:**
  - At the flat bar (958; 778 on early closes), the position is closed unless the last decision's best head was a multi-day head
    (HN / H1D / H3D / H5D) with the same side. Then it is carried, and the next morning's first decision (10:00) re-decides.
  - Carried longs receive and shorts pay dividends.
- **Reported (descriptive, not a money pass):**
  - trades (position opens) and the mean holding time;
  - mean net bp a trade and win rate;
  - net bp a year (unit size, summed trade returns), by year;
  - against the fixed-exit EV policy;
  - against a random control: the desired side drawn at random at each decision point with the same long / short / flat shares,
    200 draws.
- **Ledger:** +1 -> strict N 428,725.
- **Detail fixed before running:** a position is carried overnight only into a day on which the model also has decision points.
  Otherwise it is closed at the flat bar (a few half-days / data gaps).

## AMENDMENT 2 (23 Nov 2026, before any v2 outcome is seen): calibrated EV for both policies (a correctness fix)
- **The flaw (found from v1's policy output):**
  - The model is trained with class-balanced weights, so its p is centred near 0.5, not at the head's base rate.
  - EV = p x gain - (1 - p) x loss is therefore biased toward rare-win, big-win heads.
  - v1's policy traded at 100% of decision points, picked "short 3 days" 50% of the time (base rate 40%), and lost 16 bp a trade.
  - AUCs are unaffected (rank only).
- **Fix (standard prior correction, Elkan 2001):** odds_cal = odds(p) x pi / (1 - pi), with pi = the head's training base rate.
- **Training statistics** for each row in year Y:
  - pi, the mean winning net and the mean losing |net| are averaged over its 7 splits (Y, Z);
  - each split's training rows are the years other than Y and Z (the purge is ignored; it changes few rows);
  - EV_cal = p_cal x gain - (1 - p_cal) x loss.
- **Applied to:** the fixed-exit policy and the change-of-mind policy (Amendment 1).
- **Also reported:** the uncalibrated policy (as written), labelled invalid.
- **v1's policy** is re-reported with the same correction, labelled as a fix made after seeing it.

## RESULT (23 Nov 2026, 18:15 AEST; train2, 1,045 s + policies; `stage5_L5M_out_v1/`): FAIL. 0 of 78 heads reach 0.60.
**Heads:**
- **Best:** to the close, short with a wide stop 0.552, short time exit 0.552, long time exit 0.549 (v1's shared heads reproduce
  exactly).
- **Exit styles** (stops, targets, trailing) change the AUC by at most +/- 0.02 and never help the best heads.
- **Shorter holds are worse:** 15-30 min 0.517-0.537; 1-2 h 0.514-0.535.
- **Multi-day heads are worse than random and overfit:**
  - next day 0.497 / 0.504; 3 days 0.480 / 0.482; 5 days 0.474 / 0.475;
  - in-sample 0.60-0.63 (gap 0.10-0.16).

**Policies (calibrated, Amendment 2):**
- **Fixed exits:** picks "long 5 days" 76% of the time.
  - +12.5 bp a trade, 57.6% winners.
  - Negative in 2018 (-13.6) and 2022 (-34.3).
  - Always long 5 days averages +26.5 bp, so the model's choices are worse than always being long.
- **Change of mind (Amendment 1):** 933 trades held about 14 hours on average, 43% carried overnight, +7.3 bp a trade, about
  +854 bp a year.
  - Random switching with the same mix: +618 a year (95th percentile 1,198), so the model is inside the random range.
  - SPY buy-and-hold is about +1,444 bp a year.

**The uncalibrated policies (as first written):** invalid; they traded every point and lost (-21 bp a trade fixed).

**Reading:**
- Given free choice of side, holding time and exit, the model's strategy collapses to "own SPY for days". That is the market's
  upward drift, captured worse than buy-and-hold and no better than random switching.
- No trade type carries direction information near the owner's 0.60 bar. The best is again "to the close" at 0.55, where the
  options-flow inputs help.

**Ledger:** +78 heads +1 change-of-mind -> strict N 428,726 (with v1's +14 +1).
