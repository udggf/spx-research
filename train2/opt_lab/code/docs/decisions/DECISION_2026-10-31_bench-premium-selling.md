# Decision note: premium selling on the bench only

**Status: approved by the owner on 31 October 2026 ("testing option selling on recorded nights only: yes"; trading
any of these on paper or live needs its own decision later) and built the same day.** Proposed 31 October 2026
(strategy review, recommendation 6). Nothing here can reach a broker.

## As built

- `core/gate.py`: `BENCH_SHAPES` (call and put credit spreads, iron condor), priced as the credit received; the worst
  case is the widest wing less the credit (`risk_per_share`); a 22nd check, `bench_only`, refuses them whenever the
  book can send orders, and `allowed_structure` only when the bench candidate turned them on; their stop is the cost
  to buy them back rising to it, their target that cost falling to it; their exit plan cannot be adjusted.
- `core/sizing.py`, `core/book.py`: the limit is the least credit accepted; the simulated book fills at the far
  side's credit, stops at the far-side cost to buy back (a gap fills worse), takes the target at its limit, and
  closes one it cannot price at the widest wing.
- `core/engine.py`: `bench_structures` only with the simulated book (otherwise it refuses to start); every fill and
  close of one says "bench only: not a structure the bot may trade". `core/orders.py` refuses one outright as well.
- `core/decision/rule.py`: the `premium_selling` rule (iron condor or a credit spread at a time you choose, sold
  strikes a distance from SPY, wings a width further out, a minimum credit, stop and target as multiples of the
  credit); its numbers are blank in `agent/rule.yaml`, which may not name it: only a bench candidate may.
- `core/bench.py`, `replay.py`: the candidate key `bench_structures`; the replayed night and the bench report say
  "bench only". The agent's answer format never offers these structures.
- What it already shows: on the test feeds a thin condor is refused by your cost limit, since four legs of
  commissions can be more than the whole credit; and at US$65 a one-dollar-wide condor sold for 0.30 risks US$70,
  above the US$45.50 max loss, so the gate refuses it until the fund or the wings change.

## Why

The studies find that buyers of 0DTE options lose on average while sellers earn a small premium with very large tail
losses (`docs/research/STRATEGY_REVIEW_2026-10-31.html`). Version 1 only buys. Before anyone considers selling, the
bench should measure, on our own recorded nights and after costs, whether defined-risk selling would have paid, and
how deep its worst nights went.

## What would change

- **Bench-only structures:** call credit spread, put credit spread and iron condor (four legs: a call credit spread
  and a put credit spread). Each has a known maximum loss: the width less the credit received.
- **Where they can run:** only in replay and on the bench, through the simulated book. A new bench candidate key
  (`bench_structures`) turns them on for that candidate. The trading config's `gate.allowed_structures` keeps its
  four buying structures, and the gate refuses any other structure whenever the book is the order manager, so a paper
  or live night cannot send one.
- **Sizing and the gate:** the maximum loss per contract is the width less the credit; code sizes from your max loss
  per trade as now; the far side prices every fill.
- **A rule to test them:** a premium-selling rule plugin (for example, an iron condor opened at a time you choose,
  with short strikes a distance you choose from SPY), its numbers blank for you to fill, as the other rules are.

## Data and provenance

No new data: the same recorded nights and the same pessimistic pricing. Reports and the bench label every result
from these structures "bench only: not a structure the bot may trade".

## Risk

None to the account: nothing is sent. The risk is in reading the results: selling wins small most days and loses
big on a few, so a short sample flatters it; the bench's sealed nights and worst-night column stay beside the
balance. Trading these live on SPY would raise early assignment and share settlement (CLAUDE.md rule 7) and needs its
own decision; SPX, cash-settled, is the usual venue and is a later release.

## Tests to add

Credit and iron condor pricing at the far side; maximum loss and sizing; the gate refusing these structures when the
book is the order manager; a bench candidate with and without `bench_structures`; a replay that labels the results.

## Migration and rollback

Code only; no config change for trading. Rollback: check out the previous release.

## The owner's decision

1. Approve bench-only premium selling: **yes** (31 October).
2. Agree that trading any of these on paper or live needs a separate decision later: **yes**.
3. Still yours: the `premium_selling` numbers for a bench candidate (`config/bench.example.yaml`).
