# Prompt for Gemini Deep Research: KOSPI 200 signals for option buyers (19 Nov 2026)

```text
I am researching signals for trading KOSPI 200 index options (KRX; monthly expiries on the 2nd Thursday, weekly expiries every Thursday since Sep 2019 and every Monday since Aug 2023; cash-settled to the official KOSPI 200 closing index). Please do a deep search of the academic and practitioner literature (English AND Korean sources: KCI, Korean finance journals, KRX research, brokerage research) and return candidate signals.

TWO KINDS OF SIGNAL ARE WANTED:
1. DIRECTION: predicts the sign of the KOSPI 200 return over a window from intraday (entry 09:05-15:15 KST) to 5 trading days.
2. SIZE: predicts that the KOSPI 200 will move MORE (or less) than option prices imply (realised vs implied volatility, VKOSPI), useful for buying or selling straddles.

MY DATA (free only): KOSPI 200 index daily 2006-2026 and hourly since Nov 2023; KOSPI 200 front-month futures daily since 2010; daily net buying by foreigners / institutions / individuals in the KOSPI cash market (2005+) and in KOSPI 200 futures (2010+, in KRW and contracts); USD/KRW daily; KRX calendar with expiry dates; and (soon) daily end-of-day KOSPI 200 option prices per series, VKOSPI and futures open interest from the KRX Open API. US market data (SPY 1-minute, VIX) is also available. Every input must be known before entry.

For each candidate give:
1. The exact rule (inputs, threshold, direction, entry and exit times in KST, holding period).
2. The source (authors, year, journal or report, link). Korean-language sources are welcome; give the Korean title too.
3. The reported effect: hit rate, average return in basis points, sample period, gross or net of costs.
4. Out-of-sample evidence after publication, especially 2019-2025, and whether it survived the arrival of weekly options (2019, 2023), the 2017 multiplier cut, the 2021-2024 short-selling bans, and the June 2025 KRX night session. Say plainly if it decayed.
5. Whether it can be computed from MY DATA.
6. For DIRECTION signals: is the expected move large enough to beat an at-the-money option's time decay plus about one tick of spread and fees? For SIZE signals: does it predict realised minus implied volatility, not just realised volatility?

Specifically look at: foreign investors' futures and cash flows (do they lead the index?), US overnight returns and the KOSPI open / rest of day, USD/KRW moves, expiry-day effects (monthly 2nd-Thursday closing auction, weekly expiries, program trading unwinds), the KOSPI 200 "witching day", MSCI rebalancing, dealer / market-maker hedging of KOSPI 200 options (gamma exposure), the volatility risk premium in KOSPI 200 options (VKOSPI vs realised), the well-known heavy retail option trading in Korea, and any put-call ratio or open-interest signals.

Also list credible evidence that KOSPI 200 direction is NOT predictable after costs.

Return a table first (ranked by strength of out-of-sample evidence, not headline returns), then short notes per candidate. Mark each claim VERIFIED (you read the primary source), REPORTED (second-hand) or UNSURE. Do not invent citations; if you cannot find a source, say so.
```
