# Prompt: predict whether SPY's trend continues, on 1-minute, 5-minute, 15-minute and 1-hour bars (v1, 9 Dec 2026)

Paste everything below into a fresh session or an outside assistant.

---

## The goal
Find a read that says whether SPY's current move will CONTINUE, on four timeframes: 1-minute, 5-minute, 15-minute and 1-hour bars.
Not "what is the trend now" (that is easy and already solved), but "will it keep going". The end use is buying SPY same-day or
next-day options, so a read only matters if it is right clearly more often than simply calling "up" every time.

## What "right" means (fixed before any test)
- Decision at the close of a bar on the chosen timeframe, using only data at or before that close.
- Two horizons per timeframe: the next 1 bar and the next 4 bars (1m: 1 and 4 minutes; 5m: 5 and 20; 15m: 15 and 60; 1h: 60 and 240,
  capped at the 15:55 close the same day). Outcome = SPY close at the horizon vs close at the decision.
- A read may stand aside. Score only the bars where it calls.
- **PASS**: right 55%+ when it calls; at least 2 points above "always up" on the same bars; day-clustered 95% lower bound above 52%;
  53%+ in each judged year; calls on at least 10% of bars.

## Data and split
- SPY minute bars 2016-2025 and the layer build (`~/mm/in/lockbox_build` base / L1 / L2 / L3b / L3c / L4 on train2; L1 holds trend
  states for 1m / 15m / 1h / 4h / daily). Option quotes and volume where already downloaded.
- **Train**: 2016, 2018, 2020, 2023. **Judged**: 2017, 2019, 2022. 2024-25 read once only after a PASS.
- **Closed**: 2021 and anything from 20 Nov 2025 on. Every load goes through `holdout_2021.keep` / `refuse`.

## What has already failed (do not repeat; build on why)
- 15-minute trend state used only when its last 20 calls were good and the day is running straight ("G4"): next hour 54.4% right on
  the judged half; always-up on the same bars 53.0%. To 15:55: 51.6% vs always-up 56.8%.
- Following whichever of 9 trend readers had the best recent record: 52.5% (next hour), 52.0% (to 15:55).
- LightGBM on 24 trend inputs: 54.8% next hour, judged AUC 0.509, train 85% right (memorised). To 15:55: AUC 0.500.
- Each reader alone (1m / 15m / 1h / 4h / daily state, VWAP side, day so far, last 60 / 15 minutes): 49-51.5%.
- 5-minute, 15-minute, 1-hour trends alone or all agreeing against the next hour: nothing. Short dip against a rising hour: score 2.18, under the bar.
- Fast EWMAC and 1-hour breakouts: 54-59% at *identifying* a trend, no continuation edge shown.
- Direction models with option order flow: AUC 0.53-0.55. Copying the owner's hand read from candle shapes: 51%.
- A down-turn "keeps falling to the end of the hour" model on 779 inputs: judged AUC 0.527. Option fear and excess fear at the turn: no split.
**Why they failed.** Over these horizons SPY is close to a coin; most of what a trend read gets "right" is the market's upward drift;
a 20-call record is mostly luck; models memorise the training years. Seeing the trend is not the problem; continuation is.

## What to do
1. For each timeframe, propose at most 3 reads that are NEW against the list above. For each, say in two lines why it should carry
   information about continuation, not identification (for example: who is trading, as in volume, put/call mix or aggressor side;
   how the move was made, as in the share of the move from a few large bars vs steady bars, or pullback depth; where it is,
   as in distance to the day's or week's levels; or what the market around SPY is doing, as in QQQ / IWM / futures / VIX leading).
2. Rank them by how likely they are to beat always-up by 2+ points, and say what would kill each one.
3. For the top one per timeframe, write the test rules in full BEFORE any number: inputs, causal timing, the call, the horizon,
   the split, the PASS bar above. Commit the rules, run once, write the result read-only, append the result and the reason it worked
   or failed, and name the next test.

## House rules
- Rules written and committed before results; one run per test; never change a rule after seeing a number.
- No paid data without the owner's yes to a dollar figure. Try the free moomoo OpenD first for SPY data. Paid Databento only on the
  friend2 key, within its remaining credit.
- No trading actions. Paper only.
- Replies short and plain: percent first, no tables, say what failed and why, and always name the next concrete test.
- Never suggest giving up the 0DTE / 1DTE search.
