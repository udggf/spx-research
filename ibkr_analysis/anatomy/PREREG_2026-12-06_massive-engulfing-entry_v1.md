# PREREG 6 Dec 2026: the owner's massive engulfing as a direct entry, no entry when stretched (screen, 2019-2020)

Written before any number below is computed. Owner, 6 Dec: "massive bullish engulfing direct enter i said"; "almost 4 times the previous
one"; "i dont open entries when it already high"; "i tried to only open entries when reversal is predicted or trend same, no oversold
overbought"; "i am not as good at put". The 21 Nov test of ordinary engulfings (any size) found no edge on 1m; the massive form alone was
never tested.

## Entry (1-minute bars, 2019-01-01 to 2020-12-31, decisions 09:36 to 15:44 New York)
- Massive bullish engulfing at bar j: bar j green, bar j-1 red, bar j's body covers bar j-1's body, and bar j's body >= 3 x bar j-1's body
  (primary; 2 x and 4 x shown). Bearish mirror for puts.
- Not stretched (primary condition, the owner's "no oversold overbought"): at bar j's close, side x z <= 1 on the 1m, 5m and 15m Bollinger
  bands (20, 2; z = (close - mid) / (2 sd); 5m and 15m from completed candles).
- Entry at the open of bar j+1. One entry per day and side per 10 minutes.
- No score, no follow-through, no level requirement in the primary.

## Outcome (exit-free)
First-touch at +- 1 U (U = the engine's causal average 5-minute range), the rule and 1-second tie resolution of
`PREREG_2026-12-06_first-touch-direction_v1.md`. Also shown: SPY move 5 and 15 minutes after entry (bp).
Control: 20 random minutes per entry, same day and side, 09:36 to 15:44.

## Reading (decided now)
- Primary (calls and puts pooled): first-touch share above 50% with a day-clustered 2.5% bound above 50%, above 50% in 2019 and in 2020,
  and above the random control on the paired per-day difference (bound above 0). Count first: fewer than 200 entries means the screen
  cannot see 5 points; say so.
- Shown: calls and puts apart (he trades mainly calls); 2 x / 4 x; with the stretch condition removed; at a floor (engine level score >= 0.5)
  or not; with the 15m trend (engine label equal to the side, or 15m close on the side's side of its mid band) or against; with a volume
  spike (bar j volume >= 2 x the median of the 20 bars before) or not.
- A screen on 2019-2020; a pass leads to a written plan for forward paper days and the reserved 2021; never 2022-2025.
- Expected, written first: about 50-52%, not significant; fail about 3 in 4.

## Amendment 1 (before any run; owner and Qwen audit)
- Owner: "well no ... i think along the line of 2x and upper massive, shd give a good weight". The primary threshold becomes body >= 2 x the
  previous body; 3 x and 4 x are shown.
- Qwen fixes adopted: "not stretched" requires all three z values known and <= 1 (unknown is excluded and counted); every candidate is kept
  and the 10-minute de-clustering is applied per variant at analysis time; the variant "no stretch filter" (all >= 2 x) is shown; unresolved
  first touches are reported by reason; empty groups are guarded. The control is drawn for every candidate (20 random minutes, same day and
  side) and compared, per day, for the de-clustered primary entries only.
- Not adopted: Qwen's point that a 15m candle before 09:45 should be unknown. As in the earlier screens, Bollinger bands run across days on
  completed candles, so before 09:45 the last completed 15m candle is the previous day's last.
Re-check (Qwen): "stretched only" now excludes unknown-z candidates. Qwen's point (a) does not apply: prices are integer ticks (1/10,000 $),
so the 1.0 floor on the previous body is one tick, and the previous candle is required to be red (or green), so its body is never zero.
