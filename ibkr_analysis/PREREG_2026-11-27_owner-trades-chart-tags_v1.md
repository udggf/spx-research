# Owner's own SPX trades tagged by the chart at entry (filed 2026-11-26 23:15 AEST, clock-read, BEFORE any tag is computed)
Owner 27 Nov: "Approved" (offer: tag each of your trades with the chart situation at entry and measure which setups make money).
Data: `spx_trades_all.csv` (536 SPX option trades, 10 Oct 2025 - 13 Nov 2026, from the fills file). LOCAL ONLY: nothing goes to train2,
only aggregates are printed. Chart = SPY 1-minute bars as a stand-in for SPX: regular hours from `market_data/hf_spy_stock_1m.parquet`
(to 2025-10-31) and `market_data/oos_2025_11/base`, 04:00-09:30 / 16:00-20:00 from `oos_2025_11/premarket` (from 3 Nov 2025).
Trades with no SPY bars in the 60 minutes before entry (20:00-04:00 New York, and Oct 2025 pre-market) are listed as "no chart".
Only bars completed before the entry minute are used. Trade direction: call bought = up, put bought = down (sells listed apart).
Result per trade: % of premium (px_out / px_in - 1) and $ P&L.

Tags (fixed now):
- T1 with / against the move: the SPY move since the reference (09:30 open in regular hours, prior close otherwise) has the trade's sign = with.
- T2 stretched: that move >= 0.5% either way.
- T3 at a level, bouncing: SPY within 0.10% of the prior-day high / low / close or today's pre-market high / low, trade direction away from it
  (call at or above a level just below, put at or below a level just above).
- T4 reversal candle: the last completed 5-minute bar (or the one before) is a hammer / bullish engulfing (calls) or shooting star /
  bearish engulfing (puts); same shapes as the pattern test (hammer: lower shadow >= 2 x body, upper <= 25% of range).
- T5 Bollinger fade: last 5-minute close outside the 20 / 2 band on the opposite side (below the lower band for a call).
- T6 RSI(6) extreme on 5-minute closes: < 20 for a call, > 80 for a put.
- T7 trend of the day agrees: SPY above (below) VWAP since 09:30 for a call (put); outside regular hours: above (below) prior close.
- T8 quick exit (< 15 min held) - known from 21 Nov, shown for reference.
Reported per tag: trades, winners, mean % of premium, median, total $, with vs without the tag, and the monthly sign count. With ~370
tagged trades and very wide P&L, these are descriptions of the owner's record, not tested rules: no result here becomes a rule without a
forward paper check.

## RESULT (2026-11-26 23:17 AEST, clock-read; `owner_trades_chart_tags_v1.py`, per-trade tags `owner_trades_chart_tags_v1.csv`, local)
536 fill rows = 441 decisions (439 buys). 310 buys have a chart (-$47,165); 129 have none (20:00-04:00 NY, Oct 2025 pre-market; +$2,098).
- **Fading is where the money went.** Against the move AND against the day's trend: 151 trades, 48% winners, -8.0% of premium a trade,
  -$50,935. With the move AND the trend: 132 trades, 64% winners, +0.8%, +$4,224. Trend agreement (T7) better in 10 of 12 months;
  with the move (T1) better in 9 of 11.
- **Held fades did the damage:** fades held >= 15 min: 91 trades, 37% winners, -13.5% a trade, -$50,852; fades exited < 15 min: 60 trades,
  about break-even (-$83). With-trend trades exited < 15 min: 67, 72% winners, +$6,026. The 5 worst fades = -$35,619.
- **The owner's own reversal signals (Strategy V1 parts) were the worst tags:** Bollinger 20/2 fade (20 trades, 40% winners, -10.4% a trade),
  RSI(6) extreme (22, 32%, -14.5%). Same answer as the 21 Nov SPY backtests of V1.
- Stretched move >= 0.5% (T2): better (67% winners, +1.9%), because most of those trades were with the move. At a level (T3): no help (3/12 months).
  Reversal candle (T4): slightly better than without, still negative.
- Caveats: one year, SPY as the stand-in chart for SPX, trades with no chart excluded, a few large losses dominate. Description of the
  record, not a tested rule; a rule from it ("no fades of the day's trend; any trade not working in 15 min is closed") needs forward paper.

## FORWARD TEST (filed 2026-11-26 23:22 AEST, clock-read; owner 27 Nov "Yes to test it out")
The Saturday weekly check (`guardrails/weekly_check.py`, task "Weekly trading check") now flags FADE (long SPX call / put against the move
since the reference AND the day trend) and FADE_HELD (a fade held >= 15 min), from `guardrails/spy_chart.py` (local SPY files + Yahoo's free
1-minute chart incl. pre / post market, cached in `guardrails/spy_1m_cache.parquet`; only "SPY" is requested). Trades 20:00-04:00 New York
have no SPY chart and are not flagged. On the record so far it marks 136 positions (-$50,877) and 77 held fades (-$50,461).
Forward = SPX positions opened from 30 Nov 2026. Review when >= 30 forward SPX positions have a chart: the rule holds if FADE positions
average below the unflagged-by-FADE positions ($ per position) and FADE_HELD positions are net negative. Nothing is changed before that.

## Second record (27 Nov 2026): moomoo, 2024 - Jun 2026 (moomoo_records/SUMMARY_2026-11-27_moomoo-deals.md)
Same FADE rule on 319 moomoo SPX / SPY option trades: fades worse per trade (-6.3% vs -1.9% of premium) but not in dollars (-$1,468 vs
-$15,850). Holding >= 15 min lost in both groups (-$31,906 together); exits < 15 min made +$14,588. Across both brokers the consistent
finding is hold time; fading is a weaker, IBKR-mostly finding. The FADE forward test stays as filed.

## FORWARD TEST 2 (filed 2026-11-26 23:49 AEST, clock-read; owner 27 Nov "yes" to the 15-minute flag)
Weekly check flag SPX_HELD15 = any SPX option position held >= 15 min or still open (IBKR fills). Basis: both brokers, SPX held >= 15 min lost
(IBKR -$57,490 on 170 chart-tagged buys; moomoo 2025 -$23,205 on 132 plus -$7,430 expired) while exits < 15 min made money.
Forward = SPX positions opened from 30 Nov 2026; review at >= 30 forward SPX positions: the rule holds if SPX_HELD15 positions are net
negative and below the < 15 min positions in $ per position. moomoo is not read weekly (it needs OpenD running).

> **Clock correction (2026-11-27 12:29 AEST, from Python zoneinfo):** times written "AEST, clock-read" in this file on 26-27 Nov 2026 by Claude came from `TZ=Australia/Brisbane date` in Git Bash, which ignored the zone and printed UTC. Add 10 hours to each of them (e.g. "02:14 AEST" = 12:14 AEST). The order of filings and results is unchanged.
