# PREREG 2026-11-27: an independent agent reads the owner's process and trades his 60 later Replay Desk moments blind (v1)

Filed 2026-11-27 23:41 AEST (Python zoneinfo clock), while the agent works and before any of its calls are seen. Owner: "start another
agent ... give it all the notes ... and what you understood ... ask it to trade the ones I did, see if it arrives at the same conclusion".

## Set-up
- Sealed folder `agent_blind_trade\`: a cleaned process write-up (no test moments, no results), his 60 calls + notes on Desk moments
  m000-m059, his 30 teach-back grades + notes, chart PNGs (6 timeframes). Test = Desk moments m060-m119 renamed X01-X60 in random order
  (mapping `agent_blind_trade_MAPPING_do_not_share.json`, outside the folder). The agent was told to read nothing outside the folder.
- The agent returns buy / hold / sell, a holding time (5 / 15 / 30 / 60), confidence and a reason for each test moment.

## Scoring (fixed now)
1. **Same conclusion?** Agreement with his call on the 60 moments (buy / hold / sell exact; and direction agreement where both trade),
   against chance agreement given both sets of call frequencies.
2. **SPY direction:** % right and mean move at each one's own holding time (his saved moves m5 / m15 / m30 / m60 from the last close before t).
3. **Real options:** each Buy / Sell priced as in `PREREG_2026-11-27_owner-calls-real-options_v1` (ATM same-day option, ask at t+1, bid at
   t+1+hold; quotes `owner_calls_options\extract_quotes_v1.parquet`; moments with no same-day option left out for both), mean % of premium,
   win rate, and random-direction placebo on the same moments and holding times.
Read as a comparison of two readers on the same 60 moments, not as a strategy pass / fail.

## AMENDMENT 1 (2026-11-27, before any agent call was read)
Owner: "don't test all, just sufficient sample size; it can use the math / text". The agent was told to call X01-X30 only (already in random
order) and to open teaching charts only for examples with notes; it may lean on the panel-title numbers. Scoring unchanged, on 30 moments.

## RESULT (2026-11-27 ~23:50 AEST; `blind_agent_score_v1.py` -> `.out`, `agent_blind_trade_scored_v1.csv`)
30 moments. Agent: 5 buy / 4 sell / 21 hold (holds 5-30 min, none 60); owner: 14 buy / 11 sell / 5 hold.
1. Same call 30% vs 24% by chance (kappa +0.07): **no real agreement.** It matched all 5 of his holds but held on 16 of his 25 trades;
   where both traded (9), same direction 4 of 9.
2. SPY direction: owner 52% right, -0.008%; agent 3 of 9 right, -0.030%.
3. Options: owner 19 priced, win 26%, -6.8% (random >= it 36%); agent 6 priced, -14.2%.
Reading: a second reader given his notes and process does not arrive at his calls; his written notes / corrections push to "hold" far more
often than he actually holds. On these 30 moments his own calls also lost on options, which weakens the post-hoc "+12% with 4h / D" lead.
