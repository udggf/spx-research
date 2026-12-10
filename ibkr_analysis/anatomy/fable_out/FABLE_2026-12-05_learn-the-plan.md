[fable] thread planlearn | input 1488 tokens | this call up to about $2.41 | spent $46.16 of $199.00 cap
**Short answer.** Do not build the whole-plan learner. Run one two-day test on the only live lead, and build a small model only if it passes.

The goal itself is out of reach of anything testable here. At half the account per trade, 10x in a year needs about +4 to +5% of premium per trade after costs, on one or two trades every day (assuming a 15-minute trade swings about ±35% of premium). N6 measures −2.9%. Before costs, the goal needs about 20 cents of SPY in your favour on the average trade. That is roughly the 0.15-volatility-unit effect your planted-effect checks ruled out, which I take to be 15 to 20 cents. I put the goal, reached by a tested edge, under 1%. With no edge, betting this way reaches 10x before going broke at most 1 time in 10, so a 10x year would not prove a method.

## 1. Can a model learn the whole plan?

Yes. At each decision moment, replay a menu of complete plans (side, stop, target, time limit) on the real option quotes. The label is each plan's result as % of premium: bought at the ask, sold at the bid, commissions in. If stop and target fall in the same minute, count the stop. One tree model takes the state plus the plan and predicts that result. Live, it scores every plan and takes the best, or none. Nothing is hardcoded, and it does not need the owner's own trades.

It would mostly fail like the rest, for two reasons:
- **Exits do not create profit.** A stop and a target change the shape of results (many small losses and a few big wins, or the reverse), not the average. To prefer one plan, the model must predict the path, which is what failed. Your coded full plans show it: +0.9 cents against a 9-cent cost.
- **More plans means more luck.** The more plans it can choose from, the more often it picks the one that was lucky.

Two things in it are new:
- **The label is option money after costs.** An option pays for the size of a move against the price paid for it, not only for direction. As far as your list shows, no test had the option's own price as an input.
- **"No trade" becomes the normal answer.**

I give the full version about 5% to produce an edge that survives the reserve. I would keep its label and cut the menu to four plans.

## 2. Inputs: eight, hard cap ten

All describe the present and use finished bars only. Signed ones are in units of the current typical move.

1. Price of movement: at-the-money same-day call plus put, relative to SPY.
2. Recent movement against that price: the last 30 minutes' movement, scaled to the time left, divided by (1).
3. Minutes to the close.
4. The day's move so far, signed.
5. The last 5 minutes' move, signed (or RSI(6), not both).
6. Last finished 5-minute candle: lower wick minus upper wick, over its range.
7. That candle's range against a typical one.
8. Signed distance to the key level.

NEW0 or one EMA gap may replace one of these, not join them.

Against memorising:
- **Shallow trees:** at most 3 deep, so three things are read together; each leaf needs at least 300 trades from 60 different days.
- **Nothing that identifies a day:** no dates, no price levels.
- **Mirroring:** a put is a call with every signed input flipped, so the model cannot learn "buy calls" from a rising market.
- **Count days, not rows:** split and resample by whole weeks.
- **Shuffle check:** refit 200 times with outcomes shuffled between days; the real result must beat 95% of those. Keep the planted-effect check.
- **Freeze first:** inputs, settings and trade threshold are fixed before fitting.

The failed trees could already read wick and momentum together, so "together" is not what was missing. The model looks only at the present when it decides, but it must learn from past outcomes. There is no other source, and no research tool adds one.

## 3. Smallest honest first test (no new model, no reserve)

N6's volatile-day result may be hindsight: on a day that moved more than was priced, any option buyer was paid. The test separates the two.

- **Trades:** N6's signals in the open years, on dates it was not fitted on (if none, use all; a fail still counts). Take only those where SPY's typical 15-minute move, from the past hour's 1-minute bars, was at least 12 times the round-trip cost (about $1.10 now). One per 30 minutes, none after 15:30.
- **For each:** N6's side and the opposite side, in at the next ask, out at the bid 15 minutes later, commissions in.
- **Read three numbers:** N6's side (the strategy), half the difference (its direction skill), and half the sum (what any buyer earned).
- **Pass, fixed now:** N6's side averages at least +3% of premium, and the bottom of the 95% range, resampling whole days, is above 0. It needs at least 300 trades on 100 days, and must be positive in both halves by date and without February to April 2020. Fewer trades is not a pass.
- **Second route:** if both sides together meet the bar instead, the pair becomes the design. Because that is a second chance, use the 97.5% range for both.
- **Power:** with 300 trades, this sees an edge of about +5% and up. Less would not serve the goal anyway.
- **Chance:** 5 to 10% to pass, and about half that to hold on the reserve too. A pass only earns the right to build the model in section 2, freeze it, and take the one reserve read.

**Change direction if** neither N6's side nor both sides together is above zero at bid and ask. That would be the seventh result saying the same thing. New inputs, labels or horizons on the same bars count as trying again. The conclusion would be that these bars hold no payable edge for an option buyer. The tool's remaining use would be discipline (stand aside, fixed plan), not prediction.

## 4. What I would do differently (the recommended design)

- **Predict option money, not SPY.** Use the net option result as the label and the option's price as an input, instead of predicting SPY and hoping the option follows.
- **Trade only when the typical move is many times the 9 cents.** The cost is fixed in cents; movement is not. Expect 50 to 150 trades a year, not daily.
- **Four plans only:** call or put, 15 or 45 minutes. Exits are fixed for survival, not learned: time limit, sell at −30% of premium, out by 15:45.
- **Size from the measured edge:** 10 to 15% of the account per trade, even after a pass. About half of at-the-money options held to the close expire worthless. At half the account, five in a row (near certain within a year) leaves about $150.
- **The honest prize:** if everything passes, roughly +30 to +70% a year on $5,000, with deep drawdowns.
- **Second-by-second data:** use it to price the entry delay at the level. Do not expect direction from it: order flow predicts a cent or two over seconds, against 9 cents.

**Next best, not chosen:** the full plan learner with learned stops, targets and holds, because with about a thousand independent days and direction near zero it would choose among plans by luck and look best where it is most wrong.

## Needed from the owner

1. The exact definition of "volatile day" behind the +6.2%, whether it was known at entry, and the dates N6 was fitted on.
2. Account type and commission per contract. In a cash account, sale money settles the next day, so two half-account trades a day is the limit.
3. A year of broker fills, to check the 9 cents.
4. A yes or no: is a tested +30 to +70% a year worth having? If only 10x will do, nothing here should be built.

[fable] claude-fable-5-2 | stop end_turn | in 4 (+1484 cache write, 0 cache read) out 48570 | $1.9577 | total $48.12 of $199.00 | saved /home/replay/fable/out/planlearn_01.md
