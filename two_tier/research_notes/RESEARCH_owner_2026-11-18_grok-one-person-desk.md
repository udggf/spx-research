# Owner-shared: "Build a One-Person Trading Desk With Grok Bot" (page 1 of 6), 18 Nov 2026

Source: phone screenshot of a vendor field report ("Grok Bot research notes", paper 01 of 06, Nov 2026), saved as
`grok_one_person_desk_p1.jpg`. Only page 1 seen. It is product marketing for a multi-agent bot, not a study.

| Claim | Status | Relevance to the 0DTE options project |
|---|---|---|
| Gate 1: strategy counts only if positive after fees and slippage on unseen data | Standard practice; already our rule (fill model +/-1 cent + $0.65/leg, locked 2024 test) | Already done |
| Gate 2: deflated Sharpe probability >= 0.95 (Bailey & Lopez de Prado) | Real, published method; we do NOT compute it yet | **Worth adopting**: corrects for the number of variants tried |
| Gate 3: holds in at least 4 of 5 walk-forward windows | Standard; we use forward folds 2021H2..2023H2 | Add as an explicit pass rule in the next prereg |
| Paper account first, real money after every test | Same as our ladder | Already done |
| Seven always-on AI agents (scout news/X, chart analyst, etc.) find profitable strategies 24/7 | Unverified marketing; no results, returns or test shown on page 1 | Not useful: our limit is a small edge (~ trading costs), not attention; conflicts with owner's minimise-AI rule |
| Risk officer with hard veto; nightly auditor journal | Sensible process; we have caps owner-only + forward paper ledger | Already covered |
