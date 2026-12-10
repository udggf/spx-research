# PREREG DRAFT: the owner's full read as one rule set (5 Dec 2026; DRAFT, not yet final: written before any code or result)

Owner, 5 Dec 2026: the read is written out in `research/OWNER_READ_2026-12-05_trend-levels-candle-story_v2.md` (his words, his drawings of cases 3-7, his answers). This file turns it into one testable rule set. Asked "So you doing those?" -> yes. Claude. Nothing is fitted: every number below is his or agreed with him, or marked [proposed] where he left it open. This draft becomes final once the owner has read it; then code, two outside code audits, one run.

## Data
- SPY 1-minute bars END-labelled (`lw_common`), regular hours, allowed dates: 2 Jan 2019 - 31 Dec 2020 and 10 Jan 2022 - 19 Nov 2025. 5-minute and 15-minute candles built from complete 1-minute bars (5m candle ending at e = bars e-4..e; 15m likewise). 1h / 4h / daily from the same bars (daily = regular session).
- Volume: SPY 1-minute volume (same file).
- Later, as a separate amendment: SPY 1-second data (Alpaca, downloading) for the first-sign timing inside the minute.

## The rule set (each step from the owner's read)

### Step 1. Background trend (start of day)
On 1h (last 2 sessions or more), 4h (same) and daily (last 5 sessions): trend type by the swing rule of step 2. Recorded for each day; used as context and in the splits, not as a gate [proposed].

### Step 2. Trend type per trading timeframe (1m, 5m, 15m), recomputed at every decision minute
- **Swings (agreed on case 4, "yep perfect"):** a zigzag with a minimum reversal: the threshold is the running average high-low range of that timeframe's candles since the open; a swing high is confirmed when price comes back from the running high by at least the threshold (mirror for lows). Only confirmed swings count.
- **Trend type:** up = last two confirmed swing lows rising and last swing high above the one before; down = mirror; sideways = anything else. One swing slightly out of line is tolerated [proposed: up/down also if 3 of the last 4 swing comparisons agree].

### Step 3. Levels (floors and ceilings the day built)
- Exactly the third-test rules of `PREREG_2026-12-05_third-test-floor-ceiling_v1.md` (with its Amendments): a test = a 5m candle that comes within tolerance of a previous low, does not close beyond it, rebounds within 2 candles; 2 tests make a floor (zone from the lowest to the highest test low); tolerance = half the day's mean 5m range so far; ceiling mirrored.
- Also on 1m over the last 60-120 minutes (case 7's 1m floor) [proposed: same rules on 1m candles, tolerance = half the mean 1m range over the last 60 minutes].

### Step 4. The candle story (checked shortest timeframe first: 1m, then 5m, then 15m)
For each timeframe, at each decision minute, a verdict and a clarity score:
- **Recovery** (call): the last candle or two show sellers failing at a floor zone or above the previous swing low: low inside or above the zone, close in the upper half of the candle, lower wick at least 1.5x the body or the next candle rising; or a bullish engulfing (body covers the previous body, colours opposite).
- **Rejection** (put): mirror at a ceiling zone or under the day's high / last swing high: upper wick at least 1.5x the body, close in the lower half, then a solid candle down; or a bearish engulfing; or a dark-cloud-type pair (opens at or above the previous close, closes into the lower part of the previous green body, then a red follow-through), near misses allowed ("as long as the story is the same"; one candle slightly off is fine).
- **Continuation:** a solid candle in the trend's direction that breaks the previous swing low (down) or high (up), or a 5m close through a floor / ceiling zone.
- **Undetermined:** none of the above.
- **Clarity score (0 to 1) [proposed weights, equal]:** the share of these that hold: level present (tested floor / ceiling or previous swing point); wick at least 1.5x body (2x counts fully); follow-through candle; engulfing covers more than one candle; and on 1m the clear-sign markers of step 5.

### Step 5. A clear 1m sign (his words: "2 or more consecutive candles that attempt reversal by claiming the mid band (Bollinger); reaching a key EMA that was lost; or significant candle size compared to surrounding candles with big volumes")
- Bollinger 20 / 2 on 1m: 2 or more consecutive 1m closes back across the middle band in the new direction.
- Key lines (agreed): 9 EMA, 20 EMA, VWAP: a close back above (below) one that price had lost.
- Big candle: body at least 2x the average body of the last 20 1m candles; volume scored 0 at 1.5x and 1 at 2x the 20-bar average (linear between).
- Each marker present adds to the 1m clarity score.

### Step 6. Decision (at the close of each 1m bar, 09:35-15:30)
- Take the clearer of the 1m and 5m stories ("look which one is clearer"); a clear 1m reversal may go against the 5m story ("1m reversal happens before appearing as 1 green bar on 5m"). If 1m and 5m point opposite ways with neither clear, in a sideways 5m trend: wait.
- **Call:** recovery verdict with clarity >= 0.6 [proposed], at a floor zone / previous swing low, or in an up trend after a pullback that held above the previous low (case 5).
- **Put:** rejection or continuation-down verdict with clarity >= 0.6, at a ceiling / under the day's high or last swing high (cases 3, 6), or a floor broken (case 7).
- One position at a time.

### Step 7. Managing the trade
- **Stop:** a 5m close beyond the level the trade was based on (floor zone for a call, ceiling zone for a put; for an up-trend pullback, the previous swing low).
- **Exit:** at 15 minutes; earlier when the same read gives the opposite verdict with clarity >= 0.6; for a call at a ceiling zone, one 5m candle to break it, out if it closes back below (put mirrored).
- **Re-entry:** allowed after an exit when the read gives the same direction again (the level holds or breaks his way); no third call after two losing calls on the same day (his record).

## Measures
1. **SPY stage (judged):** mean SPY move in the trade's direction (bp) from entry to exit; day-clustered 5% bound; by period (2019-2020, 2022-2025), by year, by verdict type, by hour (09:35-10:30, 10:30-11:30, 11:30-14:00, after 14:00), calls vs puts. Pass bar [proposed, as the third-test check]: at least +4 bp a trade, bound above 0, same sign in both periods, at least 3 bp better than random entries at the same minutes of the same days with the same exits, at least 100 trades.
2. **Option stage:** only after a SPY pass, as an amendment: same-day ATM option, fair and pessimistic fills.
3. **Agreement with his own best months (shown, not judged):** on 23 Jun - 12 Oct 2025 (before the reserved year), how often a coded signal fires within 5 minutes of one of his moomoo SPX / SPY entries, same side, against random minutes; and the coded read's results on his trading days by hour. His trade record stays on the laptop; only the coded signals (market-derived) are copied there for the comparison.

## Checks before the run
- Look-ahead: every signal recomputed with all prices after the decision minute spoiled.
- A planted price path after real signals (+0.3 sd over the hold) must be found through the whole chain.
- His seven drawn cases: the code's trend type, levels and verdict at each case's decision minute are printed beside his drawing for him to compare before the run (a description, not a test).
- Qwen and Kimi read the code before the result is opened.

## Settled with the owner (5 Dec): "sounds good"
1. Clarity threshold 0.6 with equal weights, as a start.
2. Background trend (1h / 4h / daily): context and splits only, not a gate.

## If it fails: what will be analysed (owner: "if it does fail, analyse what failed, whether it is because hard coded"; written before any result)
1. **Fidelity to his read:** at each of his seven drawn cases, does the code give the same trend type, the same levels (zones) and the same verdict he gave? Every mismatch is listed with the rule that caused it. If the code reads his own cases differently, the failure is the coding, not the read.
2. **Agreement with his real entries (23 Jun - 12 Oct 2025):** the share of his moomoo SPX / SPY entries that have a coded signal within 5 minutes on the same side, against random minutes. Low agreement = the code is not what he does.
3. **Hard-coded numbers (shown only, never used to pick a winner):** the same run with each proposed number moved across a range, one at a time: clarity 0.4 / 0.5 / 0.6 / 0.7 / 0.8; wick 1.5x / 2x; level tolerance 0.3 / 0.5 / 0.7 of the mean range; swing threshold 0.5 / 1 / 1.5 of the mean range; exit 10 / 15 / 20 minutes. If the result swings from clearly positive to clearly negative across these, the fixed numbers are the problem; if it stays near zero everywhere, the read in this form does not carry a SPY edge.
4. **Which step loses:** entries compared with random entries at the same levels and minutes (does the read pick the right moments?); the same entries with the ideal exit inside the hold, with his exit rules, and with a fixed 15 minutes (is the money lost in the exit?); by verdict type, timeframe that decided, hour (his best period was 09:30-11:30), calm vs volatile days.
5. **Next step if the numbers are the problem:** replace the fixed cut-offs with a scorer that learns them from the same inputs, as a new numbered test, only with the owner's go (no model is fitted without it).

## Owner's changes (5 Dec, after "what is clarity 0.6", "is clarity maybe too high", "if you are doing it as an AND gate", "sounds good, don't hard code where possible")
1. **No AND gate.** The level is not required: "at a level" (tested floor / ceiling zone, or the previous swing low / high) counts as one sign like the others. Each sign is a score from 0 to 1, not on / off:
   - level: 1 inside the zone, falling to 0 at one tolerance away;
   - wick: 0 at a wick equal to the body, 1 at twice the body;
   - follow-through: the next candle's move in the new direction, 0 at none, 1 at one average candle range;
   - engulfing: 0 if the body covers less than the previous body, 1 if it covers two or more previous bodies;
   - Bollinger: 0 / 0.5 / 1 for 0 / 1 / 2+ consecutive closes back across the middle band;
   - key line (9 EMA, 20 EMA, VWAP): 1 for a close back across one that was lost, else 0;
   - big candle / volume: body vs the 20-candle average body (0 at 1x, 1 at 2x) times volume vs the 20-candle average (0 at 1.5x, 1 at 2x).
   Clarity = the average of the seven. The cut-off is not fixed in advance as one number: results are reported at 0.3, 0.4, 0.5, 0.6 and 0.7, and the judged run uses the cut-off at which the code best matches his own calls on his seven drawn cases (his reads, not market results), fixed before the run.
2. **Arm B (needs the owner's explicit go: it fits a model):** the same seven sign scores, plus trend type per timeframe and hour, given to a small model that learns how to weigh them (instead of equal weights and a cut-off), trained on 2019-2020 only and judged once on 2022 - Nov 2025 with the same measures. Arm A (the rule with soft scores) runs either way.
3. **Weights set by the owner (5 Dec):** "technically we can rearrange weights right, I would [put] floor or hold level [at] 1.5". So clarity = weighted average of the seven scores, level weight 1.5, every other sign 1 (total weight 7.5). Arm A uses these weights; any other weight he gives later is a new numbered version.
4. **Arm B approved (owner, 5 Dec): "model learn weight".** A small model learns the weights of the seven sign scores (plus trend type per timeframe and hour) on 2019-2020 only; judged once on 2022 - Nov 2025 beside arm A (his weights, level 1.5). Exact model, label and trade rule to be fixed in the final version of this file before any code runs.
