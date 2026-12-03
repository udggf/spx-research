# Gemini Deep Research, second run of the same prompt (3 Dec 2026 night): candle wicks in context. Condensed with claim status

Owner paste (same prompt as `GEMINI_2026-12-03_candle-wick-context_SUMMARY.md`; the full text is in the chat transcript of 3 Dec). Numbers are Gemini's report of its sources: UNVERIFIED.

## What this run adds to run 1
1. **Perdomo 2026 in detail** (1-minute NASDAQ-100 futures, Sep - Dec 2025): breakout of the 20-bar high / low that closes back inside the prior range, small body (below the training 33rd percentile), dominant breakout-side wick. 5-minute continuation 56.5% vs 80.3% (up), 59.9% vs 76.3% (down); logistic odds ratio about 0.40 with controls for range, volatility, volume, time of day (p < 0.001). The drop went almost entirely to REVERSALS, not sideways (their "sideways" = near-zero net move, 0.47%; a volatility-band stall was not tested). Continuation still beat reversal even after the wick. No costs. Three months, one contract.
2. **Bodies beat shadows for volatility forecasting** (Su, GARCH-X); range estimators 5 - 14x more efficient than close-to-close. Wicks = volatility information first.
3. **Close location in the bar (IBS = (C - L) / (H - L)), daily ETFs** (Pagonidis 2014): low IBS -> +0.35% next day vs -0.13% after high IBS; worked on high-volume days; DECAYED after 2013, vanished open-to-open and beyond 1 day (arXiv 2306.12434; Kinlay 2019; 2026 CFD replication failed). Practitioner.
4. **Sharp pushes**: drift bursts mostly revert, strongest for down bursts with large volume (Christensen-Oomen-Reno 2022), needs sub-second data (our 1-minute test did not reproduce it; audit 3 Dec). Small liquidity jumps predict, large news jumps do not.
5. **Learning design specifics**: FiLM on a temporal-conv (TCN) candle encoder gave more stable out-of-sample signals than concatenation in a daily A-share panel (2026); another ablation found group-FiLM added nothing. Tree monotone constraints do not work reliably for 3-class targets: split into two binary models (stall vs not; continue vs reverse). Meta-labeling (event first, then a second model judges it).
6. **Evaluation**: coverage-adjusted reporting for filters (share of opportunities taken, value per opportunity, value per accepted trade); an FX barrier system audit fell 2.6 points below break-even after costs because labels did not match fills. Goal-aware AI prompts inflate in-sample predictability (Cao et al., NBER w35142, 2026), relevant to AI-assisted research like ours.
7. **Economics**: crossing the spread on routine 5-minute moves needs about a 58% win rate on a 1.5-sigma barrier; wick context pays only if rare (3 - 5% of bars), large-move events, longer holds (15 - 60 min), or used as a filter / veto.

## Status against our work
| item | status |
|---|---|
| Re-entry breakout wick (Perdomo LDC) | not in the wick map; candidate own preregistered test; note it predicts REVERSAL more than stall |
| Close location (IBS) | in our class A definition only as body share; daily IBS decayed after 2013 - low priority |
| Two binary models instead of 3-class with constraints | adopt in the learning design |
| Coverage-adjusted filter reporting | adopt for any N6 skip filter |
| Goal-blind prompting for AI researchers | our Gemini prompts already hide the project; keep it |
