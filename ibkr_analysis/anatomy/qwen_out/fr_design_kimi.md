I would **not freeze or code this yet**. The later owner amendments have not been fully propagated, and several confirmation/fill timestamps are ambiguous.

## 1) Where the plan does not match the trader’s read

1. **The swing threshold uses the wrong volatility unit.** Step 2 uses the running mean range of the timeframe being classified; the settled owner rule uses the **running mean 5m range of the day so far**, including for 1m and 15m. The start-of-day 1h/4h/daily calculation also cannot use an undefined “since today’s open” baseline; it needs a causal baseline from completed lookback data.

2. **The strict trend rule may contradict case 5.** Case 5 is explicitly “up” despite the later low being approximately 449.2 → 448.9. Strictly requiring the last two lows to rise can classify it sideways. The proposed “3 of the last 4 comparisons” is not owner-agreed and may not capture his “overall picture”; small violations should be scaled by the level/range tolerance and checked against case 5 before freezing.

3. **“No AND gate” conflicts with Steps 4, 6 and 7.** Step 6 still requires a level or an uptrend pullback, Step 4 still contains mandatory combinations such as close location/wick/follow-through, and Step 7 still uses clarity 0.6. The final document needs one operative specification: how a directional candidate arises, how the seven soft scores are calculated, and which cutoff applies to entries and exits.

4. **The decision rules are asymmetric.** A ceiling-break/continuation-up **call** is missing, although the owner explicitly gives “ceiling broken: call.” The floor-break put should also state whether the 5m trend turning down is required, as in case 7.

5. **Case 7 exposes an unresolved break definition.** Its floor is 582.85–582.96 and the cited close is 582.84: below the zone bottom, but not necessarily below **zone bottom minus tolerance**. Specify, for a 1m floor, whether the break requires a 1m or 5m close, which zone edge and tolerance apply, and how the 5m downturn enters.

6. **The imported third-test machinery is not fully the owner’s level concept.**
   - The related plan reduces the floor to \(F=\) lowest test low; the owner’s floor is the **whole zone**, lowest through highest test low.
   - Do not accidentally import “only the first third visit,” “one trade per floor,” or its entry-time limits into the full read. The owner values additional tests, trades later breaks, and allows re-entry; case 7 has four tests.
   - If later tests enlarge a zone, that enlargement may affect only subsequent decisions, not earlier ones.

7. **The timeframe comparison is mathematically biased.** If Bollinger, key-line and big-candle/volume are 1m-only and score zero on 5m, a perfect 5m story can score only \(4.5/7.5=0.60\). Thus 5m can almost never be “clearer,” and can never trade at cutoffs above 0.6. Use a common candidate feature vector, or define timeframe-specific scoring and a separate causal selection rule. Also, the 15m verdict is computed but never used; either give it a role or remove it. The read’s 5m 50 EMA is likewise omitted or should be explicitly scoped out.

8. **Several smaller fidelity gaps remain.**
   - Prior-day high/low/close and recent start-of-day swing levels are omitted; “two sessions or more” is not executable.
   - Decisions only at 09:35–15:30 conflict with “no exclusions”; if these are operational restrictions, mark them proposed.
   - Bar-close decisions cannot reproduce entries while the 1m bar is still moving; state that this version tests a delayed/bar-close approximation.
   - With no level gate, some trades have no defined stop. Specify the fallback or obtain owner sign-off.
   - “No third call after two losing calls” turns an observation about his record into an asymmetric trading rule he did not state. Prefer logging attempt number and analysing it, or mark the rule proposed.

## 2) Look-ahead and event-time risks

1. **Timestamp swings at confirmation, not at their extremes.** A swing becomes usable only when the reversal threshold has subsequently been reached. Start-of-day background trends may use only swings confirmed by the prior session’s close; all higher-timeframe bars must be complete.

2. **Timestamp floors/ceilings when their second test is confirmed.** A test requiring a rebound within the next two candles is not known at the test candle. The floor cannot be used until that rebound has occurred and the second-test spacing/holding conditions are satisfied. Departure, third/later visits, test count and zone updates must all be causal.

3. **Candle confirmations need explicit signal and decision candles.** “Next candle rises,” “next candle’s move,” solid follow-through and dark-cloud follow-through all use information after the initial pattern. At decision minute \(t\), identify exactly which completed candle is the pattern candle and which is the confirmation candle; otherwise these definitions directly look ahead.

4. **Use running, completed-bar statistics only.** This includes the day’s high/low, mean ranges, tolerances, VWAP, EMA/Bollinger inputs and 20-bar body/volume baselines. Do not use partial 5m/15m bars at intervening 1m decisions. Prefer the previous 20 completed bars, excluding the candle being measured, for body/volume comparison.

5. **Same-close fills are an execution-lookahead risk.** If a signal uses a bar’s final low/close/volume, entering at that same bar’s close is generally not an implementable fill. The same applies to stopping out at a 5m close only after observing that close. Use the next executable price with specified costs, or explicitly label close-to-close results as a non-executable event study.

6. **Strengthen the spoil test.** For every decision prefix—not merely minutes where the original run produced a signal—spoil subsequent **OHLCV**, recompute from scratch, and require identical swings, levels, indicators, candidates, scores and actions through that minute. Checking only existing signals cannot detect future-dependent signal creation or disappearance.

## 3) Remaining hard-coded numbers and better treatment

1. **Do not “learn” every owner-agreed number.** Bollinger 20/2, EMA 9/20/VWAP, the agreed zigzag construction, two tests, and Arm A’s level weight 1.5 are fidelity choices. Changing them freely would stop testing his read. Proposed additions—especially 3-of-4 trend agreement, the new 1m tolerance and the two-loss re-entry ban—need separate owner approval.

2. **Prefer continuous measurements where the owner is describing strength:**
   - Trend: fraction of swing comparisons agreeing plus swing slopes/separations normalized by current range, rather than only a hard 3-of-4 rule.
   - Levels: distance to zone divided by running 5m range, test count, recency and rebound size/range, rather than relying entirely on binary tolerance and spacing gates.
   - Candles: continuous close-location value and safely normalized wick size; avoid an unstable wick/body ratio when the body is nearly zero.
   - Volume: a robust trailing or same-time-of-day baseline can reduce the open/close volume U-shape problem.

3. **Relative does not mean parameter-free.** The 0.5 tolerance multiplier, 20-bar baseline, 1×/2× body knots, 1.5×/2× volume knots and 1×/2× wick knots remain fixed. Keep them fixed in Arm A; any learned variants belong in Arm B and must be selected using 2019–2020 only.

4. **Replace cutoffs where possible, but keep a fixed evaluation horizon.** Arm B can trade on predicted edge minus costs rather than a clarity cutoff. The 15-minute horizon should remain the primary frozen horizon for comparability; 10/20-minute results are sensitivity analyses, not choices made after seeing the test. The +4 bp/+3 bp/100-trade gates should not be learned, but **+4 bp is not a universal 0DTE ATM option break-even**; that must be calculated from actual option quotes and costs in the option amendment.

## 4) Recommended Arm B design

1. **Use a common, pre-cutoff candidate stream for both arms.** At each decision time, generate every causal directional story candidate before applying Arm A clarity or Arm B weights. A row should be keyed by time, deciding timeframe and side. This lets Arm B learn that, for example, a low-level/high-candle candidate is good; training only on Arm A-passing trades would prevent that. Arm B reranks candidates—it does not discover new setup types.

2. **Label: realized, side-adjusted net SPY bp.** For candidate side \(s\in\{+1,-1\}\), simulate one hypothetical trade from the executable entry to the **same frozen, model-independent management rule** used by both arms:
   \[
   y=s\,10^4(P_{\text{exit}}/P_{\text{entry}}-1)-\text{cost}_{bp}.
   \]
   Include the causal stop and other common exits. Do not use maximum favourable excursion, an ideal future exit, or an arbitrary “win” threshold. A continuous label matches the primary mean-bp endpoint better than logistic classification.

3. **Model: small ridge linear regression.** Use the seven direction-oriented scores, trend alignment on each timeframe coded as aligned/sideways/opposed, a compact hour encoding, and pre-specified side/timeframe indicators. Constrain the seven score coefficients to be non-negative if interpretable “weights” are desired; keep trend/hour coefficients regularized and free. Avoid trees, interactions and learned exits in this test.

4. **Trade rule:** at each eligible minute, score all candidates; select the highest predicted edge and enter only if predicted **net** bp is positive. Use the same one-position, exit and re-entry rules as Arm A. Any additional safety margin or target trade frequency must be fixed inside training-only validation, never on 2022–2025.

5. **Overfitting controls:** use forward-chaining, whole-day validation folds within 2019–2020; purge candidates whose outcome windows cross fold boundaries; fit all preprocessing and select the single ridge penalty using training data only. Weight days equally so signal-heavy days do not dominate. Then fit once on all 2019–2020, freeze coefficients/scaling/threshold, and apply once to 2022–November 2025 without refitting.

## 5) Missing for a fair test

1. **The seven cases cannot sensibly select the Arm A cutoff by themselves.** They are all owner actions, with no owner-labelled “wait” minutes; matching only those calls can favour the lowest cutoff and ignores extra false trades. Add owner-labelled non-entry/wait examples, define the allowed timing error and false-alarm penalty, and pre-specify ties.

2. **The holdout is out-of-sample for Arm B’s coefficients, not entirely untouched for strategy design.** Several owner cases used to design the rules occur inside 2022–2025. Disclose this and report a sensitivity excluding all development-case dates. Keep the 23 June–12 October 2025 owner-entry comparison completely unviewed until after the judged run; “shown, not judged” does not prevent human-in-the-loop leakage.

3. **Specify one primary confirmatory comparison.** Define whether Arm A, Arm B, or both are primary and handle multiplicity accordingly. Arm B’s 2019–2020 fit is in-sample and should not satisfy a “same sign in both periods” validation gate. Report test results by day as well as by trade: trade count, exposure, turnover, net/gross daily P&amp;L and paired Arm A–Arm B differences.

4. **Define the controls operationally.** Match day, time-of-day, side and candidate eligibility, and use many fixed-seed randomizations with uncertainty around the uplift. A random trade cannot simply inherit “the same exits” if those exits depend on the real trade’s level or future signals; either use a matched fixed horizon or recompute a causal control-specific manager.

5. **Finish the execution/data specification.** Cover entry latency, spread/slippage, stop fills, 16:00/early-close handling, missing bars, indicator warm-up, frozen stop level/tolerance, and candidate tie-breaking. Log all candidates and rejected waits so the two arms’ denominators can be audited.

6. **A failed judged run cannot be retuned and rejudged on the same period.** Subsequent failure analysis and parameter sweeps are exploratory; a new numbered version needs fresh unseen data for another confirmatory claim. Also firewall the related third-test amendment’s accidental hint about its real mean: it weakens that study’s strict blindness and must not influence this plan.