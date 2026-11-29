# Research bench: the plan

**Status: APPROVED by the owner 2026-10-29 ("6 is approved; remember it is almost like an optimisation exercise
where we want to optimise the amount in the account"). Built: `bench.py`, `core/bench.py`, `config/bench.example.yaml`.**
Nothing here changes trading, the gate or the promotion criterion; the bench only replays recorded nights.

## 0. The objective: the account

The bench is an optimisation: of all the candidates, which leaves the most money in the account. Each candidate is
run from the same starting balance (yours) over the same nights; each night's result is its trades at the far side,
less commissions, less the AI bill for that night; the balance carries from night to night. Candidates are ranked by
the **ending balance**, and every ranking shows beside it the **largest drawdown** and the **worst night**: two
candidates ending at the same balance are not equal if one went through a much deeper hole to get there, and the
deeper hole is what ends a real account. Your config's limits (max loss per trade, daily loss stop, the allowed
structures, the times) stay hard constraints on every candidate.

Sizing is the strongest lever on the ending balance, so a candidate may set `risk_fraction`: its max loss per trade is
then that share of the balance at the start of each night, and the curve compounds (more after wins, less after
losses). That is for the bench only: live trading keeps the fixed USD max loss you set, and the bench tells you what
a given choice would have done.

An optimisation over many candidates fits the past better than it predicts the future. Sections 3 and 4 are what
keep it honest: the sealed nights, and the count of every try.

## 1. What it is for

To compare candidates on the same recorded nights, priced the same pessimistic way, before any of them gets paper
nights:

- agent models (Haiku 5.5, Sonnet 5.5, Opus 5.5), effort levels and prompt versions;
- the rule baselines (`stand_aside`; `opening_range` or `intraday_momentum` with your numbers);
- later, other strategies you want to try.

It answers "which candidate deserves the 40 Preview nights", never "is it profitable": only the Preview nights after
the pick count for that (`docs/PROMOTION.md` D).

## 2. The data

- **Recorded nights**, from `record.py` or `shadow.py`, are the only data until a history vendor is chosen
  (SPEC §16). Each night is one unit: everything is reported night by night.
- **Real-time nights** are the evidence. **Delayed nights** (IBKR's free 15-minute-late data) may be used to develop
  and debug a candidate, never to rank one: their times are wrong by about fifteen minutes and the gate would not
  have traded them.
- Fills are simulated at the far side of the recorded quote (what `replay.py` already does), plus a commission per
  contract once you give the figure (SPEC §16). Without it, the bench reports P&L before commissions and says so.

## 3. Splitting the nights, so a result is not just a fit

Every recorded night is put, once and for good, in one of two sets by date:

- **development nights**: where candidates are built, tuned and compared freely;
- **evaluation nights**: later nights, sealed. A candidate is run on them only once it is frozen (code, model,
  prompt, numbers: a release), and each run is counted (§4). Results on them are never used to change the candidate
  that produced them; a changed candidate is a new candidate.

The split moves forward in time (walk-forward): when enough new nights are recorded, the old evaluation nights
become development nights and the new ones are sealed. How many nights each set holds is your decision (§7).

## 4. Counting every try

The best of many candidates looks better than it is, partly by luck. So:

- every run on evaluation nights is written to an append-only **trial ledger**: date, candidate (its release), the
  nights, the result; nothing is ever removed;
- every result is reported with the number of candidates tried so far on those nights;
- a candidate is preferred only if it beats the next one by more than the night-to-night spread of results, and a
  dearer model only if it beats a cheaper one, and the free rule baseline, by more than its extra cost;
- a candidate the bench picks then starts `docs/PROMOTION.md` from zero: its 40 nights begin the night after the pick.

## 5. What it reports

For each candidate, each night on its own line (no averages, as in the morning report): trades, P&L at the far side,
the largest loss, and the agent's calls, failures and cost. Then the totals: net P&L, profit factor, the worst night,
the cost of the agent, and the trial count. The same scorecard rules as `docs/PROMOTION.md` C.

## 6. Cost

A fresh model run over recorded nights costs what live nights would (`docs/COSTS.md`), with prompt caching. (The
plan first said the half-price Batch API; that does not work here: each decision depends on the ones before it, the
positions and the pending entry, and a batch answers hours later.) A bench budget, a USD number of yours, caps each
bench run: once reached, the remaining agent candidates stop and say so. Every run is kept, so a candidate is never
paid for twice on the same night and sizing while nothing it depends on has changed: your config, the program files,
the event calendar and the night's recorded quotes (a change to any of them runs the night again; documents and tests
do not count).



## 7. Your decisions before it is built

1. Approve this plan, or change it.
2. The split: how many nights go to development and to evaluation, and when the split moves forward.
3. The first candidates: which models, efforts and rules.
4. A commission figure per contract for simulated fills.
5. The bench budget in USD per comparison.

## 8. What was built

- `bench.py --split | --set development | --set evaluation [--only …]`: runs each candidate over the nights through
  the same decision loop, gate and far-side fills as `replay.py`, and prints every night, the totals and the ranking
  by ending balance;
- the ledger (append-only): the split, each candidate's spec hash, every run; an evaluation run is a counted trial,
  needs a clean tagged checkout, and a candidate changed after its trial must take a new name;
- `config/bench.example.yaml`: every number blank for you to fill.
