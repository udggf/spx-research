# Stage 4 PBF: does options order flow confirm Playbooks B and E? (Claude, 23 Nov 2026, 17:37 AEST; owner: apply, and "the 0.6 rule
# also applies to the playbooks - the absolute bare minimum"). Fixed BEFORE any outcome is touched.

## Idea
- **The playbook picks the trade; one fixed flow score ranks it.** Nothing is fitted; it is too few trades for a model.
- **Under the owner's bar:** a playbook alone has no score (AUC 0.5 by construction). It passes only if a pre-registered score ranks
  its trades at AUC >= 0.60.
- **Why flow:** options order flow (L3f, found 23 Nov) is the only input that has added direction information. It did not exist when
  Stage 1 filtered B and E.

## Trades (base configurations, 2016-2023, from the existing blotters; no rerun)
- **B:** `playbook_B_blotter_unit_v1.csv`, config "BASE (L1 off, L2 off, L3 off, no stop, exit close>SMA5)". About 67 trades. Win =
  `raw_ret` > 0.
- **E:** `playbook_E_blotter_unit_v1.csv`, config "L1=OFF L2=OFF L3=OFF". About 238 trades. Win = `raw_ret` > 0.

## Scores (SPY options flow, `l3f_orderflow_v1.FlowState`, buckets complete by 15:55 on the entry day, decision row 954)
- **B (dip-buy):** score = `F_spy_np_sess`, the day's net aggressor premium ratio.
  - Hypothesis: a dip with bearish informed flow keeps falling, and a dip without it bounces. Higher score -> more likely to win.
- **E (late fade):** score = side x `F_spy_np_60m` (side +1 when the fade is long).
  - Hypothesis: if the last hour's flow agrees with the late move, the move is informed and fading it loses. Higher score = the flow
    disagrees with the move = a better fade.

## Pass rule (owner's bar), per playbook
- AUC >= 0.60;
- the 95% bootstrap interval's lower end > 0.50 (2,000 trade resamples; one trade per day);
- AUC > 0.50 in both 2016-19 and 2020-23.

**Known before running:** with about 67 B trades the interval is about +/- 0.14 wide. B passes only if its AUC is about 0.65 or more.

**Descriptive only:** mean net return of trades with the score above vs below its median.

## Ledger and prior
- **Ledger:** +2 -> strict N 428,632.
- **Prior:** 0.52-0.58 for each. Reaching the bar on these trade counts is unlikely.

**Caveat to check separately:** Playbook E's signal uses the 15:59 bar's close, which may be later than the NYSE Arca MOC entry
cut-off. This does not affect this ranking test.

## RESULT (23 Nov 2026, 17:39 AEST; local; `stage4_pbf_out_v1/`): FAIL for both. Options flow does not rank the playbooks' trades.
| Playbook | Trades | Win rate | AUC [95%] | 2016-19 / 2020-23 | Mean bp, score above / below median |
|---|---|---|---|---|---|
| B dip-buy | 67 | 71.6% | 0.515 [0.367, 0.673] | 0.440 / 0.600 | +34.3 / +40.7 |
| E late fade | 238 | 50.4% | 0.484 [0.409, 0.560] | 0.459 / 0.510 | +12.5 / +26.1 |

**Reading:**
- Neither score separates winners from losers. For E it points slightly the wrong way.
- Under the owner's bar (AUC >= 0.60 for playbooks too), neither playbook has a qualifying score. B and E stay parked.

**Ledger:** +2 -> strict N 428,632.
