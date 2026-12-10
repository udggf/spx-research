# Prompt for Gemini Deep Research: how to present a discretionary trader's chart reads to a model, and how to learn from his good trades

**Written:** Claude, 2 Dec 2026. **Owner:** "should we get Gemini to do a deep research on how to best present those data so the model learn them best rather than hardcoding. Obviously learn the good trade only as well."
**Use:** paste the block below into Gemini Deep Research. It contains no name, account or trade detail. When the report comes back, paste it to Claude: it is filed with each claim marked as checked, unchecked or contradicted by our own tests, and only checked claims are used.

```
I need a research report, with primary sources, on two linked questions in machine learning for intraday trading. Please be sceptical: I want what the evidence supports, including negative results, not a survey of everything that exists.

BACKGROUND
- Task: decide, every 5 minutes during the US session, whether to buy a same-day or next-day S&P 500 index option (call or put), or wait. One index only. Edge must exceed a round-trip cost of about 6 to 9 cents of index-ETF move.
- Market data: 8 years of one-minute bars (open, high, low, close, volume) for the index ETF and a few related ETFs; daily volatility index. About 130,000 five-minute decision points.
- Expert data: one discretionary trader. About 580 of his real option round trips, about 230 chart decisions he made on a replay tool (buy / wait / sell with a short written reason), and a written description of his method: about 26 distinct "reads". Examples: the higher timeframes (daily, 4-hour, 1-hour) set the side, partly from the SHAPE of the still-forming candle; the 1- and 5-minute charts give the trigger; "price lost the Bollinger middle line and could not recover it"; "lower lows have stopped"; "rejected two or three times at the same level"; "broke the earlier intraday high and held"; a confirming candle must be solid-bodied, not a star; he plans with branches and often waits for confirmation.
- What we already tried, so please do not recommend these as if new: gradient-boosted trees and a small transformer on about 70 hand-coded features of those reads; a larger transformer on raw multi-timeframe bars; a CNN-plus-transformer encoder pre-trained by masking on the same index; a public pre-trained candlestick foundation model used zero-shot (Kronos); behaviour cloning of the trader's replay decisions. All ended at or below the cost. Trees and networks gave the same result within noise. Each read tested alone is mostly weak; his timing of entries and his exits show some value; his choice of side does not.
- Our suspicion: the hand-coded features are too crude. His reads are sequences with memory and conditions ("A happened, then B failed, while C"), and they reach the model as flat snapshot numbers.

QUESTION 1: REPRESENTATION
What is the best-supported way to present multi-timeframe price action and reads like those above to a model so that it can learn them, instead of hard-coding each read as a number? Please assess, with evidence and with the data sizes above in mind:
a) learned sequence representations: candle tokenisation / vector quantisation, patching, multi-scale encoders, self-supervised or contrastive pre-training on many instruments and then fine-tuning on one;
b) event-based representations: sampling and features built on events rather than the clock (event bars, "time since X", counts of failed attempts), shapelets, symbolic encodings (e.g. SAX), path signatures;
c) explicit structure: detected support / resistance levels and swing points as objects the model can attend to; graph or relational encodings of levels and touches;
d) image encodings of charts with CNNs or vision transformers;
e) concept-based and neuro-symbolic approaches: concept bottleneck models where the trader's reads are the concepts; turning written rules into noisy labelling functions (weak supervision); differentiable rule learning;
f) using a large language model to turn chart state or the trader's notes into features.
For each: what the peer-reviewed evidence shows for financial time series specifically (and whether it is for ranking many assets or timing one), the amount of data it needs, and how it fails.

QUESTION 2: LEARNING FROM THE EXPERT'S GOOD TRADES
He wants the model to "learn the good trades only". With a few hundred labelled trades and decisions:
a) What are the valid ways to use trade outcomes when learning from demonstrations (meta-labelling, outcome- or advantage-weighted imitation, filtered behaviour cloning, positive-unlabelled learning, learning to abstain / selective prediction)? What does each assume?
b) What goes wrong if one trains only on the winners (selection on the outcome, learning luck), and how is that avoided?
c) Is a few hundred examples enough for any of these? What do few-shot or data-efficient imitation methods realistically deliver at that size, and can the 130,000 unlabelled decision points be used to help (semi-supervised, pre-training, pseudo-labels)?
d) How should "waiting for confirmation" and a plan with branches be represented as actions or targets?

QUESTION 3: HONEST EVALUATION
With a small expected edge, one instrument, and test years that have already been read several times: how should a new representation be judged without fooling ourselves (purged / combinatorial cross-validation, deflated Sharpe, probability of backtest overfitting, forward-only testing, information-based tests on the training years)? Is there evidence that representation choices alone have turned a no-edge intraday index problem into an edge after costs? If the honest answer is "rarely", say so.

OUTPUT
1. A ranked table of at most 8 approaches: what it is, the strongest evidence (paper, year, link), whether that evidence is for timing one instrument intraday or for something easier, data needed, how I would apply it with the data above, expected benefit in plain words, main failure mode.
2. A short "do not bother" list with reasons.
3. For Question 2, a concrete recommended recipe for about 580 trades plus 230 replay decisions, with the sample-size caveat stated.
4. Mark every claim as peer-reviewed, preprint, or vendor / blog. Give links. Where sources disagree, say so.
```
