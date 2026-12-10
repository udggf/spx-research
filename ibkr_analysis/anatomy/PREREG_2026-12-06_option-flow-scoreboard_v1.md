# PREREG 6 Dec 2026: daily scoreboard with SPY option-flow conditions (fear / complacency in what option traders did that day): new information

Owner, 6 Dec 2026 overnight: "keep working on improving, all approved"; "if those fail keep trying, if they hold freeze them". Written and committed before any rate.
Same machinery, bars and luck check as the cross-asset scoreboard (`rssx_train2_v1.py` pattern, reviewed).

## New conditions (6; SPY option flow, `~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet`, summed over the regular session of day t, 5-minute rows with
mod <= 960; each ranked against the 60 sessions before t)
- O1 put / call volume ratio >= its 80th percentile (heavy puts); O2 <= 20th (light puts).
- O3 net aggressive put buying (put ask-side minus bid-side volume, over put volume) >= 80th percentile; O4 <= 20th (put selling).
- O5 net aggressive call buying (same for calls) >= 80th percentile; O6 <= 20th.
- Contradictory: O1/O2, O3/O4, O5/O6. The SPY flow is a market-wide input for every fund (as VIX). Days without flow are left out.

## Search
- Combinations of the daily scoreboard's 32 conditions plus these 6 holding at least one O, no contradictory pair; UP and DOWN.
- Discovery SPY Jun 2015 - Dec 2017 (halves to / after 31 Dec 2016); confirmation 2018 - 2023 (flow ends Dec 2023; reserved gap removed) on the eight funds; the daily
  scoreboard's bars; 20 shifted runs; FOUND only above the largest. Survivors frozen and checked against Model V1.

## Expected, written first
- Heavy aggressive put buying on a dip day may mark fear (bounce); a short discovery window (about 2.5 years) makes 40-case triples rare. FOUND about one in six.

## Amendment 1 (dry run, before any rate)
- The flow data ends in Dec 2023, so the 2022-23 confirmation piece is about 300 sessions after its warm-up: too short for the luck check's shifts of >= 250
  sessions. Confirmation is 2018 - 22 Dec 2020 on the eight funds (one segment); a survivor's 2022-23 record is reported as information.
## Amendment 2 (dry run, before any rate)
- Discovery came out under the 600 sessions the luck check needs (flow starts Jun 2015 and the ranks needed 60 sessions before). The ranks now use the 20 to 60
  sessions before the day (all available up to 60, at least 20), so discovery starts about July 2015.
## Amendment 3 (review, before any rate)
- The flow file's 5-minute rows are START-labelled (570 = 09:30-09:35; rows run to 970 = 16:10-16:15, after the stock close). Day sums now use 570-955 (09:30-16:00),
  and 570-775 on NYSE 13:00 closes. Flow covers 2,162 SPY days.

## RESULT (6 Dec 2026, after Amendments 1-3; train2 `rss/rsso_result_v1.json`): NOT FOUND
- 3,506 combinations with at least one SPY option-flow condition. Discovery (SPY Jun 2015 - Dec 2017, 631 days): 0 passes; shifted runs 0. Option traders' heavy
  put buying or put selling on the day adds no strong setup on this menu (short discovery window: about 2.5 years).
