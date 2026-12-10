# X post (owner paste, 10 Dec 2026): OKX 15-minute open-interest futures rule, for the crypto work (v1)

Source: an X article by @chenke20266, "90 days of AI trading, real feedback" (Chinese), pasted by the owner on 10 Dec 2026. Read as data;
the author's claims are unverified. Owner: "Pass it to crypto work". Paraphrased below, not quoted.

## Status claimed by the author
- Paper only for this rule (70 USDT paper account). No results given.
- The author's only live line is a Polymarket esports "tail" strategy: about 50 trades, ~97% wins, +1.6 USDT. High win rate, low payout
  (+1-10% a win, -100% a loss); 50 trades cannot separate skill from luck.
- The author's go-live bar is paper win rate above 70%: a win-rate bar, not a money bar.

## The rule as described (testable)
- Universe: OKX USDT perpetual swaps, the top 30 by 24-hour turnover, a list of meme coins excluded.
- Bars: closed 15-minute candles; entry at the next bar's open.
- Inputs: price change and open-interest (OI) change over the last 5 bars; volume ratio = mean volume of the last 5 bars / mean of the
  20 bars before those.
- Dead bands (count as flat): price within +/-0.3%, OI within +/-0.5%, volume ratio within +/-40%.
- Long: price up AND OI up AND volume up. Short: price down AND OI up AND volume up.
- Extra: OI must be up at least 1.2% on the previous bar (a fall never counts). No moving averages, no funding rate.
- Money: 10x leverage; margin per trade 15% of equity, clamped to 2-25 USDT; at most 3 positions, new signals dropped when full.
- Exits: take profit at +50% on margin, stop at -60% on margin (about +5% / -6% on price at 10x); if both are hit in the same bar, count
  the stop. Fees and slippage 0.05% each.
- Halt: stop opening new positions after a 30% drawdown from the equity high; open positions are not force-closed.

## Notes for a test
- Needs OKX 15-minute OI history per symbol (check how far back the OKX API serves it) plus 15-minute OHLCV.
- A test should judge money per trade after fees and slippage, against random entries with the same exits, on untouched months.
