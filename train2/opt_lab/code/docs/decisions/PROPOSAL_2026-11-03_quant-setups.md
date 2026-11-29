# Proposal: setups quant traders use, and GEX (3 November 2026)

**Status: the owner approved building them ("all approved"); the code is built and tested.** Every number is blank
in `agent/rule.yaml`; the suggested numbers below go in the owner's own bench file and are the owner's to change.
Nothing trades with them.

## 1. noise_breakout: intraday momentum out of the "noise area" (built)

From Zarattini, Aziz & Barbon, "Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)"
(2024), the best-known published SPY intraday result (its numbers are not checked here; the bench measures ours):

- σ at each time of day = the average, over the last N sessions, of SPY's absolute move from that session's open to
  the same time of day.
- Bounds: max(today's open, the previous close) × (1 + σ), and min(...) × (1 − σ).
- At each check (every 30 minutes in the paper), above the upper bound buys calls, below the lower bound buys puts.
- The paper exits when SPY re-enters the noise area or crosses VWAP. Built: the crossed bound as the invalidation;
  the VWAP part waits for volume data.
- Needs N earlier sessions: carried in by `core/history.py`.

## 2. gap: the opening gap (built)

Today's open against the previous close (carried in). Between the owner's two gap sizes, at one moment a night:
`fade` buys against an unfilled gap (invalidation at the day's extreme so far); `follow` buys with a gap that SPY is
holding (invalidation at the previous close). Practitioner data: SPY gaps on most days and small gaps fill often, but
a high fill rate alone is arithmetic, not an edge; the bench decides.

## 3. Premium selling (built earlier, bench only)

`premium_selling` sells an iron condor or a credit spread at one time a night. The gate refuses it on paper and live
(`DECISION_2026-10-31_bench-premium-selling.md`). Practitioner findings: entry time changes results a lot; tight
stops often exit trades that would have recovered. **Your cost limit matters here:** a condor has four legs, so a
round trip pays about US$5.60 of commission a contract; at your 15% `max_friction_fraction` the credit must be at
least about US$0.40 for the gate to accept it, which means short strikes near SPY.

## Suggested numbers (paste into `config\bench.yaml`; run with your US$1,000 measuring balance)

```yaml
  - name: noise
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: noise_breakout
      noise_breakout: {lookback_sessions: 14, check_every_minutes: 30, entry_from: '10:00', entry_until: '15:00',
                       max_attempts: 2, structure: debit_spread, stop_fraction: 0.5, target_multiple: 2,
                       time_exit: '15:30'}
  - name: gap-fade
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: gap
      gap: {mode: fade, min_gap_fraction: 0.002, max_gap_fraction: 0.006, entry_at: '09:45',
            structure: debit_spread, stop_fraction: 0.5, target_multiple: 2, time_exit: '15:00'}
  - name: gap-follow
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: gap
      gap: {mode: follow, min_gap_fraction: 0.005, max_gap_fraction: 0.02, entry_at: '09:45',
            structure: debit_spread, stop_fraction: 0.5, target_multiple: 2, time_exit: '15:00'}
  - name: condor-1100          # bench only
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: premium_selling
      premium_selling: {entry_at: '11:00', structure: iron_condor, short_distance: 1, wing_width: 2,
                        min_credit: 0.40, stop_multiple: 2, target_fraction: 0.5, time_exit: '15:30'}
    bench_structures: [iron_condor]
  - name: condor-1400          # bench only: the same, later in the day
    bar_seconds: 60
    bars_lookback: 30
    rule:
      name: premium_selling
      premium_selling: {entry_at: '14:00', structure: iron_condor, short_distance: 1, wing_width: 2,
                        min_credit: 0.40, stop_multiple: 2, target_fraction: 0.5, time_exit: '15:30'}
    bench_structures: [iron_condor]
```

A condor's worst case here is the wing less the credit, about US$160 a contract: it fits the US$1,000 measuring
balance's 20% (US$200), not the US$65 fund's (US$13), where the gate refuses it.

## 4. GEX (dealer gamma exposure): not built, a plan

**Does it happen?** The mechanism is real: market makers who are short options hedge by trading SPY or futures, which
can damp moves (dealers long gamma) or push them further (short gamma), and is said to pin prices near big strikes
into the close. How big it is, is disputed: Cboe estimates the 0DTE hedging flow at about 1.3–1.9% of S&P futures
volume; IBKR argues it is mostly netted; academic studies point both ways. Plausible, probably small: a filter to
test, not a strategy on its own.

**Can we compute it?** Yes, for the bench:

- open interest per option: Databento OPRA `statistics` schema, start-of-day open interest, published before 09:30
  (the owner downloads it like the definitions);
- gamma per option: worked out by code from the option quotes the bot already has (implied volatility from the mid,
  then Black-Scholes gamma), at each moment, causally;
- GEX = Σ gamma × open interest × 100 × SPY² × 1%, calls counted as dealers long and puts as dealers short (the
  common convention, and its weakest assumption); plus the strike where it changes sign ("zero gamma") and the
  biggest strikes ("walls").

Limits: start-of-day open interest misses the 0DTE contracts opened during the day; the dealer-side assumption may be
wrong. Live: IBKR offers an open-interest feed for options, not yet confirmed per contract; tested on paper first.

**Use, once built:** a filter on the setups, for example breakouts only on negative-gamma days and fades or premium
selling only on positive-gamma days, benched against the same setups unfiltered.
