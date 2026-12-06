# Owner paste, 6 Dec 2026 (~23:25 AEST): Gemini's backtest specification for research signals 1 (close-to-open after a late selloff) and 3 (no-news 15-minute air pocket)

Summary: data it calls for (NYSE Arca SPY book + official closing / opening auction prints, CRSP dividends, ES futures mbp-10, point-in-time S&P 500 membership,
RavenPack-style wire news with receipt times); guards (decide by 15:58:45 ET before the Arca closing freeze; MOO before 09:29; no retroactive news filter after the
cutoff; survivorship-free breadth; ES contracts never spliced; right-closed bars; early closes out); fills (auction prints with square-root impact; a FIFO
queue-depletion model for passive limit entries; taker exits); falsification checks (filled vs unfilled adverse-selection gap; 2x queue and taker fallback;
decision clock moved to 15:55 / 15:50; regime splits 2018-19, 2020, 2022-23, 2024-26 with block bootstrap and CVaR). Reference Python included in the paste.

Claim status (Claude, 6 Dec 2026):
- Signal 1 was already tested tonight (`PREREG_2026-12-06_late-selloff-overnight_v1.md`) with: decision at 15:55 (earlier than its 15:58:45, so no look-ahead; it
  is also its own "decision-clock perturbation" check), the dividend added back on ex-date mornings, early closes out, next session enforced, the next 09:31 bar's
  open for the exit. Result -13.2 bp GROSS on 66 days (other days +3.9 bp); by its regimes: 2018 -6.6, 2020 -15.3, 2022 -18.8, 2023 -23.5, 2024 +6.5, 2025 -30.5.
  Its extra realism (auction impact, fees) can only lower that further. NOT CHECKED: its no-news filter (we hold no news feed); a no-news subset could differ.
- Signal 3: NOT TESTABLE with data held (no point-in-time constituent minutes beyond a few names, no news feed, no ES tick book); the paid data it names is outside
  the owner's budget ("no paid data subscriptions").
- Its execution guards (auction cutoffs, queue-depletion fills, adverse-selection gap) are sound practice; our option tests already use taker prices (ask in, bid out).
