# Gemini deep research, 5 Dec 2026: how a model can learn the whole trade plan (run through the API; first report of this kind)

Full text: `GEMINI_2026-12-05_learn-the-trade-plan_FULL.md`. **Status:** numbers and citations not checked; several sources are blogs. Cost about US$1-3.

## What it recommends
- **Keep a first model that gives direction, and train a second one to decide whether that trade is worth taking** ("meta-labelling"), judged by whether the profit target is hit before the stop, with both scaled to current volatility. Size to zero when unsure.
- **Few, recent inputs;** look at the market when it moves, not at every fixed minute.
- **Judge on new years with the ask for buying and the bid for selling;** if that kills it, it was never an edge.
- **Shown to fail:** predicting price a fixed number of minutes ahead; models rewarded only for profit; many quick trades.

## What it changes here
- Matches what the owner asked: N6 (the earlier tree) is the first model, and the new tree learns when N6's read is worth an option trade. N6's walk-forward score is already an input of the option-money tree (`PREREG_2026-12-05_option-money-tree_v1.md`).
- Its warning about fixed horizons is the reason the new tree's label is the option's result after costs.
