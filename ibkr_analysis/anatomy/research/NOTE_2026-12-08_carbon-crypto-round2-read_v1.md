# Claude's read of Carbon round 2 on the crypto binaries (8 Dec 2026)

Prompt: `PROMPT_2026-12-08_carbon-crypto-binary-round2_v1.md` (no inputs, models or thresholds described). Answer: `CARBON_2026-12-08_crypto-binary-round2.md`
(gemini-4-carbon, medium, US$0.14; no web search, so every link is from memory). Sources cited are mostly long-standing and real (Markowitz 1952,
Sheppard 1899, Wald 1945, Budish-Cramton-Shim 2015, Bailey-Lopez de Prado 2014, Harvey-Liu-Zhu 2016, Eross et al. 2019); the Chainlink aggregation
detail and Polymarket maker-fee details are stated as fact but not checked - treat as unverified until read on the docs.

## What can be used
1. **Same-window sizing** (Q1): weights from expected return and the covariance of the binary outcomes; two coins bought the same way with a binary
   correlation of 0.4 should each get about 30% less than alone. Testable on the 574 trades: measure the binary correlation between coins in the same
   window, then score "scale each order by 1 / (1 + (k - 1) x phi) when k coins trade at once" against flat stakes (prereg first; Sharpe decides).
2. **The :00 split by hour of day** (Q4): funding (00 / 08 / 16 UTC), Deribit expiry (08 UTC), CME/ETF fixing (15 - 16 London / New York). If the :00 gap
   is real, it may sit in those hours. Not to be scored on the 574 now (that would be slicing a near miss after the fact): written down here as a
   second look for the 14 Dec forward read, beside P1.
3. **How many trades before believing the edge** (Q6): about 555 trades at 95% / 80% for +10% a trade against break-even, about 890 once same-window
   correlation is allowed for (about 5 weeks at 25 a day). The 14 Dec and 21 Dec reads are early reads, not proof.
4. **A running test for the live pilot** (Q6): Wald's SPRT, break-even win rate p0 = average all-in cost, p1 = p0 x 1.10; log-ratio +0.0953 a win,
   -0.1170 a loss at p0 0.525; edge confirmed at +2.89, "no +10% edge" at -2.25. Best run on window net results, not coin trades.
5. **Backtest strength** (Q6): z about 3.0 once same-window correlation is allowed for, which only just clears what luck gives after 20 or more variants:
   the backtest is a hypothesis, the forward rows and the live pilot are the test. Agrees with how the reads are already set up.

## What is not new or not usable
- Q2: no way to cut losses on held binaries without cutting expected profit, beyond pairing two positive-edge bets that lean opposite ways. Agrees
  with the never-ahead result.
- Q3: maker orders before the open - no published fill rates; only a live trial can tell (owner's call, live order path).
- Q5: Chainlink does not publish venue weights; our Binance proxy agreeing 933 / 936 is the practical answer.

## Fact-check of Carbon's unchecked claims (8 Dec, ~10:20 AEST; official pages read by a sub-agent, URLs in this session's record)
- Polymarket fee: formula right, rate wrong. docs.polymarket.com/trading/fees: 0.05 for BTC 5- and 15-minute up/down, 0.01 for other crypto markets;
  makers are never charged. Maker rebates (docs.polymarket.com/programs/maker-rebates) start only above $200k of 30-day maker volume. The liquidity
  rewards allocation that covered the TWAP-settled 15-minute crypto markets has ended.
- **Checked against our own wallet:** replaying every live fill from the first live balance ($65.70) to the 08:32 restart balance gives $68.86 to
  the cent with the published fee (0.05 BTC, 0.01 ETH / SOL / XRP), and $68.02 with the ledger's assumed 0.07 on all coins. The exchange charges
  the published fee. The ledger and Discord overstate fees by about 7c a trade; the pilot's true net is about $0.84 better than the ledger
  through 08:32. Every backtest here assumed 0.07 (re-costed at the published fee on 7 Dec: +11.2% -> +13.7% a trade).
- Chainlink Data Streams: several data providers, DON median price (docs.chain.link/data-streams); TWAP streams are a rolling window on ~1 s
  reports; venue weights not published. Binance funding 00 / 08 / 16 UTC: true. Hyperliquid hourly: true. Coinbase International: its API perps
  ended 1 Oct 2026, schedule not confirmed. Deribit 08:00 UTC expiry on a 07:30 - 08:00 TWAP: true. BRR / BRRNY 15:00 - 16:00 London / New York,
  12 five-minute partitions: true.
