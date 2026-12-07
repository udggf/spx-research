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
