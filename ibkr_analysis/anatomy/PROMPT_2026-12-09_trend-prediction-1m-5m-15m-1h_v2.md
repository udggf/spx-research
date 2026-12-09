# Prompt: a broad factor search for what comes next in each type of SPY trend, on 1m / 5m / 15m / 1h (v2, 9 Dec 2026)

Paste everything below into a fresh session or an outside assistant. v2 replaces v1 (owner, 9 Dec: many factors, not one predictor;
trends split into types; factors that work on several timeframes preferred).

---

## The idea
No single predictor will do it (tested to death, see the end). Instead: gather many factors, test each one against a lower bound,
throw out the ones luck explains, score the survivors, add them into one scorecard with a threshold, and judge it once on years it
never saw. There is a floor for a factor to count; there is no ceiling, more and stronger is better.
Factors are judged separately for each TYPE of trend, because what predicts "the uptrend resumes after a pullback" need not be what
predicts "the dead-cat bounce fails". A factor that works on several timeframes (1m, 5m, 15m, 1h) is worth more than one that works on
one: it is less likely to be luck.

## Step 1: the trend types (computed by rule, never by hand)
Everything is counted in bars of the timeframe, so the same rule runs on 1m, 5m, 15m and 1h.
Lookback L = 20 bars. Horizon H: 1m = 10 bars, 5m = 6, 15m = 4, 1h = 4 (same day only, ends at 15:55 at the latest; a decision needs
its full horizon inside the day). A = the average true range of the last 20 bars at the decision.

**Context at the decision (past only):** net move over the last L bars, in units of A, and efficiency (net move / sum of bar moves).
- UPTREND: net move in the top third and efficiency in the top half (cut points from the train years, per timeframe).
- DOWNTREND: net move in the bottom third and efficiency in the top half.
- SIDEWAYS: everything else.

**What came next (the H bars after the decision; used only as the answer, never as an input):**
In an uptrend:
1. UP-CONTINUE: never retraces more than 0.5 A below the decision close, ends at least 0.5 A higher.
2. UP-PULLBACK-RESUME: retraces more than 0.5 A at some point, still ends at least 0.5 A higher.
3. UP-STALL: ends within 0.5 A of the decision close.
4. UP-REVERSAL: ends at least 0.5 A lower.
In a downtrend (mirror):
5. DOWN-CONTINUE: never bounces more than 0.5 A, ends at least 0.5 A lower.
6. DOWN-BOUNCE-FAILS (dead-cat bounce or temporary support that breaks): bounces more than 0.5 A, still ends at least 0.5 A lower.
7. DOWN-STALL (support holds for now): ends within 0.5 A.
8. DOWN-REVERSAL: ends at least 0.5 A higher.
In sideways:
9. RANGE-HOLDS: ends within 0.5 A. 10. BREAKS-UP: ends 0.5 A+ higher. 11. BREAKS-DOWN: ends 0.5 A+ lower.
Report the share of each type by timeframe and year first. If a type is under 5% of its context, merge it with its neighbour and say so.
The money question in every context is the END (owner: "only the end counts"): continue (1+2, 5+6) vs not. The finer types say how
the path looks, which matters for where a stop or target sits.

## Step 2: the factor pool (free data already on hand)
SPY minute bars 2016-2025 and the layer build on train2 (`~/mm/in/lockbox_build` base / L1 / L2 / L3b / L3c / L4, about 800 inputs:
trend states by timeframe, TA, candles, levels, regime, VIX); QQQ / IWM / ES where present; option quotes, fear and excess fear,
put-call parity level; the bought put/call volume at down-turns (`~/mm/in/wtp_spy`); the scorecard votes. Every factor is turned
into the same simple form: its top fifth vs its bottom fifth (cut points from the train years), read at the decision bar, past only.
Write each factor family down before the first run. No paid data without the owner's yes to a dollar figure.

## Step 3: the screen (the lower bound) and the luck check
Train years 2016, 2018, 2020, 2023. For each context, timeframe and factor: the share that CONTINUES in its top fifth vs its bottom
fifth. A factor passes the floor if the gap is 3+ points, the same way round in each of the 4 train years, with 100+ cases a side.
Universal factor: passes in the same direction on 3 or 4 of the 4 timeframes.
Luck check: run the same screen 200 times with the answers shuffled by whole days (keeps each day's moves together). Report how many
factors pass on real data vs the shuffled runs (median and 95th). If real is not clearly above the 95th, the pool is mostly luck:
say so, and stop that context there.

## Step 4: the scorecard
For each context: every surviving factor gets an equal vote (+1 toward continue, -1 against), universal factors 2 votes. No fitted
weights (fitted models memorised the train years every time: train 85-98% right, judged 50%). Score = sum of votes. Threshold = the
score band set on the train years only (write the rule first, e.g. the top fifth of scores).

## Step 5: judge once
Judged years 2017, 2019, 2022. Never 2021 or anything from 20 Nov 2025 on (`holdout_2021.keep` / `refuse` on every load).
2024-25 read once, only after a PASS.
**PASS** per context: rows above the threshold continue 55%+, at least 5 points above that context's rows below it, the same way round
in each judged year, day-clustered 95% lower bound above the base rate. Show it per timeframe too. **LEAN**: +3 points, 2 of 3 years.
Also show the finer types above vs below the threshold (does it pick pullback-resumes, or bounces that fail).

## What has already failed (do not repeat; build on why)
- Trend state gated by its recent record and a straight day (G4): next hour 54.4% right vs always-up 53.0% on the same bars; to 15:55
  51.6% vs always-up 56.8%. Best-recent-record reader 52.5%. LightGBM on 24 trend inputs judged AUC 0.509; on 779 inputs at down-turns 0.527.
- Each trend reader alone 49-51.5%. 5m / 15m / 1h trend alone or all agreeing: nothing.
- 648 indicators x gates: 19 cells at 58%, about as many as luck gives. This is why Step 3 has the shuffle.
- Option fear and excess fear at the turn: no split. Put share of volume at down-turns: +2.5 points (z 1.14), fading to +0.4 by 2022-23.
- Copying the owner's read from candle shapes: 51%. Owner's read as rules: the clearer the trend, the worse the next move.
**Why.** Seeing the trend is easy; whether it continues is close to a coin; much of what looks "right" is the market's upward drift;
small samples and fitted weights find luck. So: compare against the context's own base rate, require the same sign every year, and
check against shuffled answers.

## House rules
- Rules written and committed before results; one run per test; result file read-only; append the result and the reason to the rules
  file; one line to the cycle log; never change a rule after seeing a number.
- Free moomoo OpenD first for SPY data; paid Databento only on the friend2 key, within its credit, with the owner's yes to the figure.
- No trading actions; paper only.
- Replies short and plain: percent first, no tables, say what failed and why, always name the next concrete test.
- Never suggest giving up the 0DTE / 1DTE search.
