I trade Polymarket's 15-minute crypto Up/Down markets (BTC, ETH, SOL, XRP). Current rule: "Up" wins if the Chainlink 60-second TWAP at the end of the window is greater than or equal to the 60-second TWAP at the start. Taker fee is about 0.07 x p x (1 - p). I buy one side shortly before the window opens, at prices near 0.50, only when my own probability estimate beats the ask plus the fee by a small margin, and I hold to settlement. Stakes are small ($3 to $25 an order). In backtests over about 3 weeks (574 trades) I win about 59% of trades at an average price of about 0.51, roughly +13% a trade. A small live pilot is running.

ALREADY TESTED, all on the same backtest, with rules written before the results (please don't re-suggest these unless you have new evidence):
- Stop-losses at any minute, early exits at minute 2 / 3 / 5, and "wait to confirm, then enter": all cut both total profit and Sharpe. Winners are often behind early too, and selling pays the spread and fee twice.
- A classifier to skip trades likely to lose, using the same inputs: no better than chance on unseen days (AUC about 0.52).
- Buying only Up or only Down: no gain (Up did slightly better, the opposite of the "retail Up bias" idea).
- Raising the minimum edge: fewer trades, lower total and lower Sharpe.
- Splitting by the window's start minute: windows starting on the hour (:00) lost money while :15 / :30 / :45 made money. It narrowly failed my bar, and I'm re-checking it on new data.
- Checked my settlement proxy: averaging Binance 1-second prices like the TWAP agreed with the official result in 933 of 936 markets.

WHAT I NEED. Evidence only. Give a working link for every source, and say plainly when something is practitioner opinion or when you cannot find a source. Do not invent papers or numbers.
1. Sizing several correlated binary bets that resolve at the same moment (2 to 4 coins in one window): how to size them for the best Sharpe, how to estimate their correlation for 15-minute up/down outcomes, and any worked examples.
2. Ways to reduce losses on binary bets held to expiry without giving up expected profit: anything beyond sizing, such as hedging across correlated coins or using the other side's book. Include the honest case for why it can't be done, if that's the answer.
3. Resting (maker) orders on Polymarket in the last 30 to 60 seconds before a 15-minute window opens: real fill rates, adverse selection, maker rebates and fee rules as they stand now, and how quotes behave around the open.
4. Time-of-day and hour-boundary effects in 15-minute crypto returns, especially windows that start on the hour against :15 / :30 / :45. Is there a known reason the top of the hour would differ, such as funding, index rebalances, options expiries or scheduled algorithms?
5. How Chainlink Data Streams builds its 60-second TWAP for BTC, ETH, SOL and XRP: which venues, the weights, the update rate, and any public documentation of the method.
6. Telling a real edge from luck with about 25 trades a day: sequential tests (for example SPRT), the minimum number of trades needed for a +10% per-trade edge at a win rate near 58%, and how to correct for having tested many variants on the same data.

Answer in plain English, with sources, and separate "well evidenced" from "plausible but unproven".
