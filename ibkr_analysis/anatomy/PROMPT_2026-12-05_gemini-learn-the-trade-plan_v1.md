How can a machine-learning model learn a whole trade plan for short-term trading of a liquid stock index, instead of following hand-written rules?

A human trader looks at momentum, candle wicks, indicators and patterns together, then decides when to enter, where to get out if wrong, where to take profit and how long to hold. I want the model to learn that combined judgement from the results of trades, using only a few inputs from the last few minutes. Trading costs are high compared with the size of the moves. The instrument traded may be the index itself or short-dated options on it.

Please cover, with evidence from real markets:
1. Methods that learn entry and exit together (reinforcement learning, learned stops and targets, policy trees, offline learning from past data). Which worked out of sample after costs, and which looked good but failed?
2. What to use as the training label so the model learns trade results, not just price direction.
3. How many inputs to use, and how to stop the model memorising noise. Is it better to ignore older history or weight recent data more?
4. How studies test this honestly: no look-ahead, real costs, unseen data.
5. Where a small trader has had a real, documented edge intraday, if anywhere, and what information it came from.

For each finding give the source, market, years, number of trades, result after costs, and whether it held on new data. Say when a claim is only opinion.

End with the one approach you would try first, the smallest test that could prove it wrong, and the approaches already shown not to work.
