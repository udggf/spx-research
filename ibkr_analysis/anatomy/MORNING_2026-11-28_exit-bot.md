# Morning summary, 28 Nov 2026 (work done 27 Nov 23:10-23:25 AEST while the owner slept)

1. **Copy bot scaled up and optimised (63,000 moments, 2016-2025): FAIL.** Best setting right 54.5% (bar 55%), +0.009% an hour.
2. **Real trades split into skills (562 positions, local only):** direction at any fixed holding time = coin toss in both accounts;
   exit timing looked good on moomoo 2024-25 (+$17k real), not on IBKR Oct 2025 - Nov 2026 (-$16k).
3. **Exit bot (learned from moomoo, tested on IBKR): FAIL.** The chart and position state explain almost none of when he exits
   (exit rate 5.2% a minute when up vs 4.1% when down); on IBKR it does no better than random exit times.
4. **Conclusion:** none of the three copy routes (desk calls, scaled optimisation, real-trade exits) finds anything a bot can use. The one
   untested item is the 80-moment SPX desk (fixed 30 / 60 min), but his real trading lost on held trades, so I would not spend his time on
   it now. The strategy with historical evidence is still the dip-buy calls (v2.0, forward paper running since 20 Nov).
Files: PREREG_2026-11-27_copy-bot-optimise_v1.md, owner_real_trades_decompose_v1.out, PREREG_2026-11-27_exit-bot_v1.md (all in anatomy\).
