# Gemini Deep Research, 3 Dec 2026 night: candle wicks in context and how a model can learn them. Condensed with claim status

Owner paste (prompt `PROMPT_2026-12-03_gemini-deepresearch-candle-wick-context-learning_v1.md`, no project details given). Full text: `GEMINI_2026-12-03_candle-wick-context_FULL.md`. All numbers are Gemini's report of its sources: UNVERIFIED until checked against the papers.

## Main points
1. Wicks and ranges predict VOLATILITY and short-lived liquidity, not direction (range estimators: Garman-Klass 1980, Alizadeh-Brandt-Diebold 2002, Chou 2005; Detollenaere-Mazza 2014 intraday candle shapes predict order-book liquidity, not alpha). Strongly supported.
2. Standalone candle patterns, intraday and daily, fail after costs and data-snooping control (Duvinage-Mazza-Petitjean 2013: 83 rules on 5-minute DJIA stocks, none beat buy-and-hold; Fock-Klein-Zwergel 2005 DAX / Bund 5-minute; Marshall et al. 2006 / 2008). Adding RSI / %D / MFI filters did not help (Tharavanij 2017; Fock 2005). Matches our R1-R7.
3. THE ONE DIRECT SUPPORT for the owner's stall read: Castillo Perdomo et al. 2026 (NASDAQ-100 futures, 1-minute, Sep - Dec 2025, 86,731 bars): a local breakout that RE-ENTERS the prior range with a dominant wick and a reduced body shows 11.8 - 23.8 percentage points lower continuation over 5 - 10 minutes than matched breakouts (1,314 matched pairs, session-clustered). Re-entry and the wick drive it; reduced body alone slightly the other way. Profit after cost NOT examined. Short sample, new paper: verify before relying on it.
4. "Repeated absorption wicks" from OHLC alone: not shown; the literature says absorption needs order flow (OFI, Cont-Kukanov-Stoikov 2014) or volume-at-price, which OHLC cannot separate from a thin-book spike.
5. Sequences of 2 - 6 candles: mixed daily, weak intraday; Caginalp-Laurent 1998 failed replication.
6. Stall as its own outcome: barely studied; triple-barrier "timeout" class is the standard definition.
7. Pooled pretraining across instruments helps (Sirignano-Cont 2019 universal model beat 500 stock-specific models, also on unseen stocks; Jiang-Kelly-Xiu 2023 chart CNN transferred across markets and timescales). Net-of-cost minute-horizon profit not shown.
8. "Candles first, momentum as modifier" (FiLM, gated networks, tree interaction constraints): methods exist, no out-of-sample proof in finance; Kelly-Malamud-Zhou 2024 warns hard priors only help if true. So test it as one candidate, not as the design.
9. Humans reading charts: Hasanhodzic-Lo-Viola 2019, people can't tell real charts from random walks for direction (they perceive volatility clustering) - explains our blind-read failure.
10. Where it could pay: as a FILTER / veto / exit on an existing entry (no extra spread), not as a reversal trade; longer holds or high-volatility windows; with inside-bar volume / order flow; around watched levels (prior-day high / low, opening range).

## Protocol it proposes (Part II), mapped to ours
- Ablation ladder: M0 momentum only; M1 + candle (unconstrained trees); M2 interaction-constrained trees; M3 two-stage (momentum predicts continuation, candles predict stall / veto); M4 pooled 1-D CNN with FiLM (momentum modulates the candle encoder); M5 the same CNN unconstrained. This is the learned step-1 check the owner asked for.
- Inputs: ATR-scaled body, upper and lower wick per bar; re-entry feature; wick counts and body-ratio slope over 3 - 5 bars; sequence tensor of the last 16 bars (gap, body, wicks, close location, time-of-day volume).
- Labels: triple barrier, stall = timeout; CPCV with purge and embargo; PBO < 0.25, deflated Sharpe; go / no-go: log-loss gain >= 1.5% over momentum-only with p < 0.01, and a filter that improves the base strategy net.
- Its universe (ES / NQ futures, crypto, tick and order-book data) we do not have; we have 1-minute OHLCV on 20 symbols (inside-bar high / low order from 1-minute bars inside 5-minute bars is possible; Yahoo forward bars have no turnover).

## Status against our work
| item | status |
|---|---|
| Wick shape as a directional reversal signal | tested many ways, failed (R1-R7, blind read); literature agrees |
| Breakout + RE-ENTRY into prior range + dominant wick -> stall (Castillo Perdomo 2026) | NOT in the preregistered wick map (no re-entry condition); candidate for its own preregistered test |
| Repeated absorption wicks (class C) | in the wick map; literature says OHLC alone may not separate it |
| Wick map as a filter on N6 (skip entries) | the use the literature supports; planned |
| Pooled pretraining + ablation ladder M0-M5 | matches the planned learned step-1 design (Antigravity + Fable, 4 Dec) |
| Inside-bar high / low order, wick volume share | possible from 1-minute bars (volume, not turnover); later learning stage |
