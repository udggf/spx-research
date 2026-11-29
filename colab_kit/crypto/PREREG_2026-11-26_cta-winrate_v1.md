# Pre-registration: raising the trend strategy's (CTA's) win rate (26 Nov 2026 ~07:35 AEST, written before running)

**Owner:** replied "Nah" to last night's result, then chose "Raise trend win rate". The target is still a 65% win rate with as much profit as possible. Research and paper only, on train2.

## What a "trade" is

- A trade is one episode of the 3-Pillar CTA on one coin: a run of positions with the same sign (long or short), exactly as in `PREREG_2026-11-26_perp-night_v1.md`.
- The episode's P&L is its share of the book's returns, after fees and funding.
- **The episodes are fixed by the unchanged CTA.** The levers below change only when and how much is held inside each episode, never the signal itself.

## Data

As in `perp-night_v1`:
- **D:** core 4 (BTC, ETH, SOL, XRP) perps, 2021-26, real funding, 5 bps a side.
- **C:** core 3 (BTC, ETH, XRP) Binance spot, 2017-20, funding 0.03% a day, 10 bps a side.
- CTA settings unchanged, k = 1.
- **This is look 6 on C.**

## Levers (every number fixed now)

**E, dip entry.**
- When an episode starts, the position stays flat until a 4H close is a pullback: Wilder RSI(2) on 4H closes < 25 for a long, > 75 for a short. The position is then taken at that close.
- At most 12 bars (2 days) of waiting:
  - **Ea:** after 12 bars the position is taken anyway;
  - **Eb:** after 12 bars the episode is skipped and stays flat.

**B, bank and breakeven.**
- The reference is the close where the position was taken; the ATR is the CTA's 4H ATR at that bar.
- Once the price has moved m ATR in the trade's favour, half the position is closed (banked).
- If the price then returns to the reference, the rest is closed and stays flat until the episode ends.
- m is 3 (**B3**) or 6 (**B6**).

**Versions:** base, Ea, Eb, B3, B6, Ea+B3, Ea+B6, Eb+B3, Eb+B6 (nine in total).

## Choice on D and test on C

- **Chosen on D:** the version with the highest episode win rate whose D Sharpe is at least the base D Sharpe minus 0.10. If none qualifies, the highest-Sharpe version is reported and nothing is chosen.
- **PASS on C (chosen version vs base), needs ALL of these:**
  - episode win rate at least 10 points higher;
  - Sharpe no lower than the base minus 0.15;
  - CAGR > 0.
- **Reported:**
  - whether 65% is reached;
  - the paired daily difference vs base (bootstrap P);
  - $5,000 a year at k = 1 and k = 1.5, with max drawdown.
- **Canary:** the base must reproduce `night.run` on D (equal daily returns).

**On PASS:** a second CTA paper book with the overlay beside the current one, on train2. No real money; the current CTA paper book is unchanged.

## RESULT (26 Nov 2026 ~07:50 AEST; train2 `~/cdip/winrate.py`, log `winrate.log`; C look 6): FAIL

**Canary:** the base equals `night.run` on D (largest daily difference 1e-17).

**D** (core 4, 5 bps):

| Version | Won | Sharpe | A year | Max drawdown |
|---|---|---|---|---|
| base | 24.3% | 1.12 | +29.7% | -23% |
| **Ea** | **36.1%** | **1.22** | **+31.6%** | **-21%** |
| Eb | 35.7% | 0.98 | +18.5% | -15% |
| B3 | 31.1% | 1.13 | +18.8% | -14% |
| B6 | 27.2% | 1.02 | +20.8% | -19% |
| Ea+B3 | 43.3% | 0.93 | +15.1% | -16% |
| Ea+B6 | 38.7% | 0.99 | +19.5% | -16% |
| Eb+B3 | 43.0% | 0.79 | +9.5% | -11% |
| Eb+B6 | 38.2% | 0.85 | +12.8% | -11% |

**Chosen on D:** Ea.

**C** (core 3, 10 bps):

| Version | Won | Sharpe | A year | Max drawdown |
|---|---|---|---|---|
| base | 27.6% | 2.31 | +87.7% | -15% |
| Ea | 41.1% | 2.07 | +74.7% | -13.5% |

**Verdict: FAIL.**
- Win rate is up 13.5 points (passes), CAGR > 0 (passes).
- Sharpe is 0.24 lower, more than the 0.15 allowed (fails).
- Paired daily difference on C: -1.9 bp a day, P(diff <= 0) 0.97.

**Reading.**
- Waiting for a pullback lifts the trend strategy's win rate from about 25% to 36-41%.
- Profit is about equal on 2021-26 but lower on 2017-20. The pullbacks it waits for are missed at the start of the strongest trends.
- Banking half the position lifts the win rate further, to 43%, but costs a third to half of the profit.
- **No version comes near 65%.** In a trend strategy a high win rate and high profit pull in opposite directions.
- No overlay paper book. The CTA paper book is unchanged.
