# Proposal: three more setups for the menu, and their numbers (3 November 2026)

**Status: approved by the owner on 3 November 2026 ("approved").** The suggested numbers below are now in
`agent/rule.yaml`, and the three setups are on its menu. Nothing trades with them: the release's rule stays
`stand_aside`, and the menu is used only by an agent profile with `decides: menu` or a bench candidate.

## Why

The bot can trade unattended; what it lacks is a way of trading that makes money after costs. On the 170
development nights the breakout lost before costs (profit factor 0.84) and momentum made only 7 trades. More setups,
each tested for free on the bench with no AI, are the cheapest way to look for one. The AI, if used at all, comes
later, as a filter on setups that already work.

## The three setups (built: `core/decision/rule.py`, tested: `tests/test_setups.py`)

All three trade like the breakout once they fire: the nearest strike past SPY, bought, and the next one out, sold (a
debit spread); paid at the far side; stop and target as shares of the price; out by a time. One attempt a night.

1. **range_fade: a failed break, traded the other way.** After the opening range is set, if a bar trades above its
   high and SPY then comes back inside the range, buy puts (and calls after a failed break down). The idea ends
   (invalidation) at the failed break's extreme. A range broken both ways is no signal. Why: most of the breakout's
   loss came on quiet days, where breaks often fail.
2. **midday_range: the range break, later in the day.** The same rule as the breakout, on a midday window instead of
   the opening half hour.
3. **trend_pullback: buy the dip in a trend.** Measure the morning move as momentum does. If it is big enough, wait
   for SPY to give back part of it, then buy in the move's direction. The idea ends where the morning move would be
   erased.

## Suggested numbers (yours to approve or change)

| setup | numbers |
|---|---|
| range_fade | range 09:30–10:00 (as the breakout), fade only before 12:00, debit spread, stop 0.5, target 2, out by 15:00 |
| midday_range | range 11:30–13:30, debit spread, stop 0.5, target 2, out by 15:30 |
| trend_pullback | measure 09:30–10:30, a move of at least 0.3%, buy after half of it is given back (0.5), entries only before 13:00, debit spread, stop 0.5, target 2, out by 15:30 |

- Stop 0.5 and target 2 are the breakout's, so the setups differ only in when and which way they trade.
- Every "out by" time must be before your flatten time in `config\preview.yaml`; the file refuses it otherwise.
- Your cost limit (`max_friction_fraction`) still refuses the cheap spreads, as it did most of momentum's signals.
  That limit is unchanged.

## How to test them, after you approve (free, no AI)

Add these candidates to your `config\bench.yaml`, then run
`.venv\Scripts\python bench.py --spec config\bench.yaml --set development --only fade,midday,pullback,take-every`.

```yaml
  - name: fade
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: range_fade
      range_fade: {range_start: '09:30', range_end: '10:00', fade_until: '12:00', structure: debit_spread,
                   stop_fraction: 0.5, target_multiple: 2, time_exit: '15:00'}
  - name: midday
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: midday_range
      midday_range: {range_start: '11:30', range_end: '13:30', structure: debit_spread, stop_fraction: 0.5,
                     target_multiple: 2, time_exit: '15:30'}
  - name: pullback
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: trend_pullback
      trend_pullback: {measure_start: '09:30', measure_end: '10:30', min_move_fraction: 0.003,
                       pullback_fraction: 0.5, entry_until: '13:00', structure: debit_spread, stop_fraction: 0.5,
                       target_multiple: 2, time_exit: '15:30'}
  - name: take-every          # all five setups, each taken when offered
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: menu
      menu: {setups: [opening_range, intraday_momentum, range_fade, midday_range, trend_pullback]}
      opening_range: {range_start: '09:30', range_end: '10:00', structure: debit_spread, stop_fraction: 0.5,
                      target_multiple: 2, time_exit: '15:00'}
      intraday_momentum: {measure_start: '09:30', measure_end: '10:00', entry_after: '15:30',
                          min_move_fraction: 0.002, structure: debit_spread, stop_fraction: 0.5, target_multiple: 2,
                          time_exit: '15:50'}
      range_fade: {range_start: '09:30', range_end: '10:00', fade_until: '12:00', structure: debit_spread,
                   stop_fraction: 0.5, target_multiple: 2, time_exit: '15:00'}
      midday_range: {range_start: '11:30', range_end: '13:30', structure: debit_spread, stop_fraction: 0.5,
                     target_multiple: 2, time_exit: '15:30'}
      trend_pullback: {measure_start: '09:30', measure_end: '10:30', min_move_fraction: 0.003,
                       pullback_fraction: 0.5, entry_until: '13:00', structure: debit_spread, stop_fraction: 0.5,
                       target_multiple: 2, time_exit: '15:30'}
```

Use your own `bars_lookback` if it differs (yours is 30 in `agent\profile.yaml`). The run measures about 25 minutes
a candidate, like breakout and momentum.

## Reading the results honestly

- Trying five setups on the same 170 nights, one may look good by luck. A setup counts only if it makes money
  **before** costs by a clear margin, over many trades (dozens, not 7), and then again on the 79 sealed nights,
  which only you may open.
- If none passes, the bot keeps standing aside. That protects your fund while you are away.

## What is not possible yet

A gap setup needs the previous day's close, which the bot's snapshot does not carry yet; a VWAP setup needs SPY's
volume, which the data does not have.

## Undo

Nothing to undo: the blocks are blank and on no menu. Leave them blank, or remove them.
