# Crypto new-rule pilot: overnight report, Mon 7 Dec 20:30 to Tue 8 Dec 10:23 AEST (Claude)

## Problems first
- The vault's $30 rolling 24-hour buying cap refused XRP at 07:45 and 08:15 (2 missed orders). The owner restarted the vault at 08:17 and raised
  the cap to $75 at 08:33 (/etc/polymarket/ipc.env). The hourly check had not flagged refused orders; fixed (commit 1897195).
- The daily stop (then $10, open orders counted at full cost) blocked SOL at 02:30 and XRP at 03:30 while one order was open. Working as written.
  The owner raised the daily stop to $15 and the total stop to $30 at 08:32 (go_live_newrule.sh, LIVE).
- One vault refusal on Monday 22:15 (SOL, old $2 weather cap) before the four-coin vault fix.

## Real orders (stake $3)
- 13 sent, 12 filled and settled: 7 won, 5 lost. Ledger net +$4.41 (fees counted at the assumed 0.07). The wallet replay shows the exchange charges the
  published fee (0.05 BTC, 0.01 others), so the true net is about $0.84 better through 08:32 (about +$5.3).
- Fills against the ask at decision: 10 at the ask, 1 a cent worse (ETH 03:30, within its limit), 1 two cents better (SOL 05:00).
  One BTC order (02:30) did not fill.
- Win rate 58% (7 of 12) against the backtest's 59%; ledger return about +12% a trade against the backtest's +13%. Far too few to read.
- Running sequential test (Wald, +10% edge against break-even): about +0.07, between the bounds (+2.89 edge / -2.25 no edge). Undecided.

## Checks
- Hourly check every hour from 00:21 to 10:23: every hour ALL OK on the order rule (caps, clears, sides, limits), ledger rows, settlement against
  the exchange, Discord posts and services; the only flags were the two vault refusals once the check learned to see them.
- Ask still there after the decision (22 order decisions with after-books): at or under our limit 3.5 s before the open in 18 of 22, 2.5 s in 18,
  1.5 s in 17. Orders are sent before these reads, and 12 of 13 sent orders filled.

## Changes made overnight / this morning
- Hourly check: flags refused orders, rules-text changes and wording skips (commits 1897195, 3d8d6c4).
- Discord: posts when any coin's rules text changes (patch v4, live since 09:17).
- Pilot v1.12 staged (trades only on an exact rules-text match); active after the owner's next go_live_newrule.sh.
- Owner's settings: daily stop $15, total $30, vault cap $75.
