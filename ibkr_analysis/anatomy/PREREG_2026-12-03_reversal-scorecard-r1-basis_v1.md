# PREREG: reversal scorecard R1 (basis), scored only at push extremes (written 17:50 AEST 3 Dec 2026, before any run)

**Owner:** "Why don't we do a scorecard for reversal as well" and, to "write the plan now and fill in the votes when the Gemini report arrives, or start with the signs we already have?", **"As a basis"**. **Author:** Claude (A-line). No model is fitted. No reserved period is read (calendar 2021; 2 Dec 2025 onward). The frozen N6 model and its forward record are not changed.

## 1. Why this is not a repeat of NB-D
NB-D (2 Dec) scored the owner's reversal signs at every moment of the day: nothing (4+ points against 0-1: +1.2 cents, t 0.46). Scorecard R1 asks a narrower question that the frozen N6 model handed us: **at a strong push at the band extreme, does the push continue or snap back?** The model's best and worst trades look the same at entry and its worst ones are snap-backs, so a reversal score only has to work at those moments. Its use would be a veto on the model's entries.

## 2. The moments (fixed)
SPY five-minute decisions, development dataset rows (`ag_n1_dataset.npz`, inputs from `ag_n6_inputs.npz`). A **push extreme** is a decision where, with s = the sign of the 5-minute band position:
- price is outside the 2-standard-deviation 100-minute band: |5-minute band position| >= 1.0;
- the 5-minute RSI is extreme the same way: s x (RSI - 50) / 25 >= 0.8 (RSI at least 70, or at most 30);
- the 5-minute candle body points the same way: s x body > 0.

**Outcome:** the result in cents of the target-style trade **in the push direction** (call target for an up push, put target for a down push), i.e. the trade the N6 model takes. "Snap-back" = that result below zero. The opposite target trade (the fade) is reported beside it.

## 3. The votes (fixed now; each is a sign that the push will NOT carry on; s = push direction)
| vote | definition | where it comes from |
|---|---|---|
| V1 volume trap | the last three bars wide (bar size >= 1.5 x the 20-bar average range) AND five-minute volume at or below the same minute's median of the previous 20 days | Wyckoff / Coulling "wide bar on low volume"; NB-E: reversed about 30 cents more than a loud bar (t -1.85, both periods) |
| V2 rejection tail | the tail against the push is the longer one: s x tail balance <= -0.2 | owner's notes; Nison long upper / lower shadow at an extreme |
| V3 stall | the push made no new extreme in the last five one-minute bars against the fifteen before them: progress <= 0 (highs for an up push, lows for a down push; the N6 inputs "new highs / new lows against the prior 15 minutes") | owner: "1m band stops making higher highs" |
| V4 deceleration | acceleration against the push: s x acceleration (3 bars against 10) < 0 | owner: momentum fading at the stretch |
| V5 larger frame against | the daily-and-4-hour side points the other way: s x larger-frame value < 0 | owner: daily and 4-hour give the side |
| V6 reversal candle | a reversal candle pattern against the push on the 1-minute or the 15-minute chart: pattern score >= 1 (the coded `candle_rev_score`: engulfing, hammer / shooting star and the others) | owner's engulfing read; Nison |
- The thresholds 1.5 (V1), -0.2 (V2) and 1 (V6) are chosen now without looking; 0 (V3, V4, V5) is the natural line. No other value is tried.
- **Score = number of votes (0 to 6). "High" = 3 or more; "low" = 0 or 1.**

## 4. Periods
- **Look:** 2019 - 2020 (Dec 2018 - Dec 2020). Reported in full, decides only the direction check below.
- **Check:** 10 Jan 2022 - 31 Dec 2024. This decides.
- **2025 to 19 Nov:** reported apart (opened row by row for N2 already).

## 5. Pass rule (all of)
1. On the check block, the push-direction result for **high** moments is below the result for **low** moments: D = mean(high) - mean(low) < 0, with a weekly sign-flip bootstrap (10,000 draws) one-sided p at most 0.05.
2. D is below zero in the look block too.
3. The result falls (does not rise) from score 0-1 to 2 to 3+ in the check block (monotone in the three groups).
4. At least 300 high moments in the check block.
If it passes: it becomes a candidate veto for the N6 model, to be tested as a new version on data that model has not seen (forward paper or the reserved year), with its own plan. If it fails: logged with the numbers; the Gemini features are the next votes to try, in a new plan.

## 6. Reported, deciding nothing
- The fade trade (opposite target action) after the 9-cent cost for high moments: is a snap-back tradeable by itself?
- Each vote alone (rate, push-direction result with and without it) and the correlation between votes.
- **The veto on the N6 gate trades (seen data):** the 907 trades split by their score: result after cost for score 3+ against the rest.
- The four ETFs pooled, beside SPY alone.

## RESULT (18:00 AEST 3 Dec 2026): NO PASS on all four conditions
- Push moments (SPY): look 424, check 698, 2025 178. Snap-back rate about 45-49% at every score.
- Check 2022-2024, push-direction trade: score 0-1 +16.6 +- 9.6 cents (495); score 2 +20.0 +- 16.5 (143); score 3+ +24.1 +- 21.9 (60). D = +7.5 (p 0.62): high scores continued slightly MORE, not less. Look block D +47.5; 2025 D +64.7: the same wrong way.
- The fade (opposite trade) lost after cost at every score in the check block: -13.4, -17.3, -27.7 cents.
- Votes alone: volume trap and stall fire on 0.3% and 1.9% of push moments (too rare to matter); rejection tail, deceleration and larger-frame-against go with BETTER continuation; reversal candle with slightly worse (+8.1 against +20.3).
- Veto on the 907 N6 gate trades (seen): score 3+ 53 trades at -37.5 cents after cost; score 2 129 at +52.5; score 0-1 725 at +4.7. Not monotone; deciding nothing.
- Reading: the owner's reversal signs, as coded from bars, do not tell a snap-back from a continuation at a push extreme. Next: votes from the Gemini research (order flow, volume against progress, VWAP, options, news timing) in a new, short plan.
