# Promotion criterion: Preview → Prod

**Status: CONFIRMED by the owner 2026-10-29: binding.** Proposed the same day at the owner's request ("follow
recomendation and whay most trader would day for dsy trades"); parts A and B confirmed ("It ends flat … yep this is
goal"; "at least 40 paper nights … yes enough testing"), item 7's 1.3 as the bare minimum ("1.3 shd be taken as
baremiunium as i want to make money not losing"), then the rest of C and all of D ("confirm all"). From here it
changes only by a new dated version, written before the Preview nights it judges and never after looking at their
results.

It applies per release (code + agent model + prompt + input-bundle version, `CLAUDE.md`). A new release restarts
the count, unless the release changes only the morning report.

## A. Runs clean: every session, no exceptions

1. Ended flat: zero option **and** zero share positions verified with IBKR after flatten.
2. Every position had a broker-held stop and target; every order has a gate approval in the event log.
3. No unexplained reconcile mismatch.
4. Every fault-drill replay (one per row of `SPEC.md` §10) passes on this release.

A halt caused by a limit doing its job (daily loss stop, stale data) does not reset the count. A halt or failure
caused by a bug does: fix it, tag a new release, start again.

## B. Long enough

5. At least **40 Preview sessions** (about two months) **and** at least **30 closed trades**, whichever comes later.

## C. Good enough, priced pessimistically

Paper fills are simulated and flatter than live fills, so for this test every fill is re-priced at the far side of
the quote recorded at fill time (buys at the ask, sells at the bid), after commissions.

6. Net P&L above zero.
7. Profit factor (gross wins ÷ gross losses) of at least **1.3**: the bare minimum, a floor and not a target
   (owner, 2026-10-29).
8. The agent beats the rule baseline on net P&L. The baseline runs in shadow on the same nights: decided and
   logged every interval, never traded.

## D. When a strategy lab picks the candidate

The owner expects a strategy lab that compares candidates on paper or recorded nights and keeps the best. The best
of many looks better than it is, partly by luck, so:

9. The nights used to compare and pick candidates do not count toward B for the one picked. Its 40 nights and 30
   trades start the night after the pick, with the candidate frozen as a release.
10. The lab ranks candidates on the same pessimistic pricing as C, inside the same limits.

## What it proves, and what it does not

These are the rules of thumb most day traders use to move a system from paper to live. They catch broken plumbing
and obvious losers. They do not prove an edge: 30 trades of 0DTE spreads cannot separate skill from luck. That is
why Prod starts at minimum size and `SPEC.md` §14's drop-back stays: any limit breach or watchdog failure drops
back one phase automatically.

## Where the numbers come from

Common practitioner rules of thumb (a forward test of one to three months; at least 30 trades; a profit factor of
1.3 or more), not this project's own evidence. The owner can change any of them before confirming. Scaling Prod
up from minimum size is a separate criterion, written before it is needed.
