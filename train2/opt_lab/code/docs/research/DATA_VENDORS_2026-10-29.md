# Historical SPY options data: vendors and prices (2026-10-29)

**Why:** IBKR keeps no history for expired options, so every past SPY 0DTE option price has to come from a vendor
or from our own recordings (`docs/ARCHITECTURE.md` §8). The bench needs real bid/ask quotes at decision times,
not model prices.

**Evidence basis:** web searches on 2026-10-29. The vendors' own pricing pages could not be opened from this
session (blocked by its network settings), so **every figure below is from third-party comparison pages dated
August–October 2026 and is unconfirmed.** Where sources disagreed, both are shown. Confirm on the vendor's page
before paying.

| Vendor | What it sells for options | Price (unconfirmed) | History (unconfirmed) | Notes |
|---|---|---|---|---|
| ThetaData | 1-minute data on the lowest tier; tick trades and quotes, greeks and streaming on higher tiers | Value $40/mo, Standard $80/mo, Pro $160/mo | 4 / 8 / 12 years by tier in most 2026 sources (an older source says 6 / 10 / 14) | Retail tiers are for personal use; index data is a separate subscription. The handover spec already names it. |
| Databento | OPRA, all US options exchanges; trades and top-of-book quotes | Usage-based, priced per GB by schema: **CBBO-1m $2.00/GB** on the owner's portal (2026-10-30; one month of SPY options, $18.19); a source's "from about $0.04/GB" is for other schemas; or a plan from $199/mo | Plan: 13+ years of trades (L0), 1 year of top-of-book (L1), per one October 2026 source; a 2025 announcement said "up to 10 years" | $125 free credit for new users: enough to pull a sample before paying anything. |
| Massive (formerly Polygon) | minute aggregates on every tier; trades from Developer; quotes from Advanced | Basic free, Starter $29/mo, Developer $79/mo, Advanced $199/mo | 2 / 2 / 4 / 5+ years by tier, per one source | Quotes (bid/ask) only on the top tier. The dashboard compared it for stock bars on 2026-08-17. |
| ORATS | 1-minute options data with greeks and implied volatility; an intraday backtester that covers 0DTE | $399/mo for the intraday API in a 2022 post (current price unknown) | from August 2020 | Model-smoothed values alongside quotes. |
| Cboe DataShop | Cboe's own historical option data | not found in this search | — | The dashboard's backtester plan lists it; prices to be quoted. |

## What matters for us

- **Bid and ask, not just trade prices.** 0DTE options trade unevenly; a minute with no trade has no "last" price.
  The promotion test prices fills at the far side of the quote (`PROMOTION.md` part C), so the bench must too.
  That rules out sources with minute bars of trades only.
- **Granularity.** One-minute quotes are enough for strategies that hold minutes to hours; finer data matters only
  for testing fast entries.
- **History.** SPY has had expiries every weekday since late 2022 (Tuesday and Thursday expiries were added then)
  [check]. Before that, 0DTE existed only on some weekdays, so older years test a different market.
- **Licence.** Personal-use tiers fit a personal trading system; nothing here is redistributed.

## Free sources the owner asked about (2026-10-30)

Web searches on 2026-10-30; secondary sources unless marked, unconfirmed on the vendors' pages.

| Source | What it gives | Fit for past 0DTE nights |
|---|---|---|
| OptionsDX | End-of-day SPY chains free (about 10 tickers, 2010–2023 per one comparison table); intraday at extra cost (about $5 a year per symbol for 15-minute data, in an old post) | **No** for the bench: a 0DTE option lives one session, so an end-of-day row is taken at its expiry, and 15-minute rows are too coarse for decisions each minute with stops. Free for rough looks at older years. |
| IBKR API (`reqHistoricalData`) | 1-minute bars of an option **while it is listed** | **No** for the past: IBKR's own documentation lists expired options as unavailable historical data (expired futures are the exception). Every 0DTE has expired by the next day, so IBKR only serves today's, which the recorder already captures quote by quote. |
| QuantConnect | US equity options at minute resolution since 2010 (AlgoSeek), free to use inside its cloud backtester; local download only on a paid tier, priced per file | **Not as data for this bot**: the data stays in their cloud, and the bot (agent, gate, brackets) would have to be rewritten in their framework, with results that could not be compared with the bench's. Free-plan users report minute data not returned. Usable for a quick, separate look at a simple rule. |
| AlgoSeek sample on AWS Marketplace | One month of 2020 minute bars, free | A possible free extra, but 2020 had SPY expiries only on some weekdays, and it needs its own importer. |

**Strike band for downloads (owner, 2026-10-30):** far strikes are not needed. The replay applies the owner's
`data.strike_band_half_width` exactly as the recorder does (`replay.py`, `core/band.py`), so strikes outside it are
never seen by the bot and only cost money to download. A download limited to the day's 0DTE strikes within that
band of SPY's range that day is a superset of what the live recorder would hold: nothing is lost and nothing is
seen early. That selection needs Databento's API (the portal cannot filter by strike under Parent symbology).

## Suggested next step (owner's decision; nothing bought)

Use Databento's free credit to pull a sample, for example a few weeks of SPY 0DTE top-of-book quotes, and check
coverage and quality against the first nights of our own recordings. Then choose between a usage-based pull of
the years the bench needs and a monthly plan (ThetaData Value or Standard looks cheapest for multi-year 1-minute
data). Allowing `databento.com`, `thetadata.net` and `massive.com` in this environment's network settings would let
Claude confirm the prices on the vendors' own pages.

## Sources

- [Historical Options Data (2026): 7 Free and Paid Sources — QuantVPS](https://www.quantvps.com/blog/download-historical-options-data)
- [Options Data API (2026): 7 Providers Compared — QuantVPS](https://www.quantvps.com/blog/options-data-api)
- [ORATS vs ThetaData: Options Data API Comparison — ORATS](https://orats.com/compare/orats-vs-thetadata)
- [Best Options Data APIs 2026: 7 Compared — FlashAlpha](https://flashalpha.com/articles/best-options-data-apis-2026)
- [Options Data Pricing Compared — FlashAlpha](https://flashalpha.com/articles/options-data-pricing-comparison-flashalpha-thetadata-polygon-spotgamma-squeezemetrics)
- [ThetaData vs FlashAlpha (2026) — FlashAlpha](https://flashalpha.com/articles/flashalpha-vs-thetadata-options-greeks-iv-api)
- [ThetaData Review — DeskTested](https://desktested.com/posts/thetadata-review/)
- [Theta Data commercial use](https://www.thetadata.net/commercial-use)
- [Unavailable historical data — IBKR TWS API documentation](https://www.interactivebrokers.com/docs/tws-api/doc/market-data-historical/historical-data-limitations/unavailable-historical-data)
- [Unavailable historical data — IBKR Web API documentation](https://www.interactivebrokers.com/docs/web-api/v1/endpoints/market-data/unavailable-historical-data)
- [Historical options and futures data using TWS API — IBKR Campus](https://www.interactivebrokers.com/campus/ibkr-quant-news/historical-options-futures-data-using-tws-api/)
- [Free historical option chain data, four sources — David Arias](https://davidariasfinance.com/scripts/free-options-data/)
- [SPY options EOD data 2010–2023, from OptionsDX — Kaggle](https://www.kaggle.com/datasets/dudesurfin/spy-options-eod-volatility-surface-2010-2023)
- [Free options data, EOD and 15-minute — Quora](https://www.quora.com/Is-there-a-website-that-offers-free-Options-data-Im-looking-for-EOD-and-eventually-to-15mins-or-better-Im-starting-options-data-analysis-for-trading-purposes-and-would-eventually-want-a-complete-dataset)
- [US Equity Options dataset — QuantConnect documentation](https://www.quantconnect.com/docs/v2/cloud-platform/datasets/quantconnect/us-equity-options)
- [Download by ticker, costs — QuantConnect LEAN CLI documentation](https://www.quantconnect.com/docs/v2/lean-cli/datasets/quantconnect/download-by-ticker/costs)
- [Getting data with the free plan — QuantConnect forum](https://www.quantconnect.com/forum/discussion/19781/getting-data-with-free-plan/)
- [QuantConnect pricing](https://quantconnect.com/pricing)
- [AlgoSeek US options sample — AWS Marketplace](https://aws.amazon.com/marketplace/pp/prodview-sk2vtzeo5noje)
- [Databento options market data](https://databento.com/options)
- [Databento OPRA dataset](https://databento.com/datasets/OPRA.PILLAR)
- [Databento usage-based pricing and credits](https://databento.com/docs/faqs/usage-pricing-and-data-credits)
- [Databento OPRA plans announcement (X)](https://x.com/DatabentoHQ/status/1930233824798974202)
- [Massive (formerly Polygon) pricing, free tier and features (Oct 2026) — OptionToolStack](https://optiontoolstack.com/tools/massive/)
- [Massive (formerly Polygon.io) Review (2026) — OptionsStack](https://optionsstack.com/tools/massive/)
- [ORATS: get 1 minute options data in Excel](https://orats.com/blog/get-1-minute-options-data-in-excel)
- [ORATS intraday backtester](https://orats.com/intraday-backtester)
