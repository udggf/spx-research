# Fear-dip calls on SPY (strategy card, 25 Nov 2026)
Research summary of Parts AQ, AR, AS, AU and AX in `PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md`. Not advice. Owner: "Do it on fear dips".

## Rule
1. **Signal**, at the US close, all of:
   - SPY's 2-day RSI (Wilder) of the dividend-adjusted close, today + yesterday, is below 35;
   - the VIX close is 30 or higher.
   There is no 200-day condition. One position at a time.
2. **Buy** a SPY call about **5% out of the money** (strike nearest 1.05 x the close), with the **nearest expiry at least 30 days out**, at the close.
3. **Sell** at the close **5 trading days later**.
4. **Size:** a fixed share of the account in premium per trade. The backtest used 10%; any single trade can lose most of its premium.

## What it did (SPY option quotes, 2014-2025)

| | This rule (5% OTM, >= 30 d, 5 days) | ATM 1 week, 5 days (for comparison) |
|---|---|---|
| Trades | 20 (about 1.7 a year) | 21 |
| Winners | 75% | 67% |
| Mean a trade | +50.9% | +42.1% |
| Mean without the 2 best | +32.1% | +18.9% |
| Best trade | 3.9x | 4.2x |
| 10% sizing: $10k became | $25,367 | $21,602 |
| Largest drop at 10% | 8.1% | 14.6% |

Other strike / expiry combinations from 3% to 10% OTM at 30-60 days also beat the ATM weekly. Short expiries (14 days) far OTM lose.

SPY shares on the same signals, 1994-2026: about 2 trades a year, 76% winners, +1.7% a trade (5-day hold +2.4% in 2014-26). The worst share trades were about -8%: Oct 2008, Jul 2002, Sep 2001.

## Limits
- **Few trades:** 20 in 12 years, most in 2020 and 2022. Only 3 before 2020.
- **No real option prices before 2014.** The model estimate for 1994-2013 is about 0% for this contract (unreliable for far strikes), and +15-17% a trade for ATM calls.
- **The VIX threshold is not smooth:** VIX >= 25 lost money, while >= 20 and >= 30 made money. Keep 30; do not tune it.
- **No 10x trade** in any version tested.
- **Not yet checked on real SPX quotes** (the owner chose SPY for this strategy).
- **Last signal:** 20 Nov 2026 close (VIX 35.9). SPY was +4.7% by 23 Nov. Recorded only; no trade.

## Status
A research candidate. No paper book or alert is running for it; adding one is the owner's decision.

## Order pricing (Part AY, SPY quotes on the 2014-2025 fear-dip days)
- **Cost per contract (5% OTM, >= 30 d):** median $354 (range $169-$1,065). At 10% of the account, 1 contract needs about $3.5k-10k.
- **Normal spread:** about $0.10 a share at entry and $0.05 at exit, about 1-3% of the price.
- **Entry:** decide at about 3:55 pm New York (the 3:55 pm check found no loss against the close). Place a limit at the mid and step toward the ask; never pay above the ask. Skip the trade if the spread is wider than about 10% of the mid.
- **Exit (day 5, about 3:55 pm):** a limit at the mid, stepping toward the bid.
- **Mean a trade by fill:**

  | Fill | Mean a trade |
  |---|---|
  | Mid both sides | +49.5% |
  | Ask in / bid out | +45.1% |
  | 10% above the ask | +31.9% |
