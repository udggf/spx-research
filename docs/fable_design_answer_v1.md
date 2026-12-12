**Verdict:** Step 2 cannot pass anything honestly; it can only kill. Your estimated-ask error on picks was 3-3.5c last time, and the pass bar is +1c. Only Step 3 (real asks, 150 ms hold) is a judge.

**1. How it fools you, biggest first**

- **Timestamp lag.** I believe data-api timestamps are Polygon block/settlement time, not match time; verify this. If so, a trade stamped s was matched some seconds earlier, with a variable lag and a fat tail under congestion. Your model, using Binance through s-1, then sees prices newer than the print. That produces fake edge and a mechanically positive b. Delays of 1-3 s are too short.
  - *Measure:* on Oct, cross-correlate Δlogit(print) with Binance 1 s returns at lags of -5 to +30 s; the peak gives the median lag. On book-recording days, match each data-api trade to the book change or WS trade event to get the full lag distribution.
  - *Neutralise:* set model delay to the lag's p90 and also run 5/10/20 s. A real edge decays smoothly with delay; an artefact collapses once delay exceeds the lag.

- **Print is not an ask you could have hit.** Prints cluster where a taker just picked off a stale quote, so that quote is gone. The mean of trades at s also mixes bid-side and ask-side prints. "First second the rule fires" then selects the largest model-print gap, which is the stalest or most mis-stamped print (winner's curse).
  - *Neutralise:* use the taker side field if it is reliable. Take as ask only the price of a taker buy of your side, and fill at the next such print after s + delay or the estimated ask, whichever is worse. Require the signal to persist across two prints at least 5 s apart.
  - *Measure:* on book days, compute real ask at s + 150 ms minus print price *conditional on the signal firing*. The unconditional per-band half spread will repeat the 3-3.5c mistake.

- **150 ms hold.** Any edge from Binance leading is exactly what makers cancel on. You get filled mostly when makers choose not to cancel, which is when you are wrong. Prints cannot show this, so Step 3 must model cancels and report fill rate and win rate filled vs unfilled.

- **Spread regime.** Dec half spreads applied to Oct/Nov assume the same liquidity. Use at least the p75 spread per band, not the mean.

- **Weak judge.** Fifteen days gives 15 day-blocks, so the bootstrap lower bound will be noisy. Daily Sharpe on that sample is close to meaningless.

- **Train/validation overlap.** As written, Jul-Sep sits inside the training range. Exclude it from the fit and purge by window.

**2. Binance-only training with Chainlink settlement**

This is fine for tau above about 300 s and poor late. Using Binance for both S and K cancels the level basis; what remains is the change in basis over the window (my guess is 1-3 bp for BTC, more for SOL/XRP; measure it). Against a 15-min sigma of roughly 20-30 bp that is small, but at tau = 60-120 s remaining sigma is only about 5-8 bp, so it matters.

- Add it to the variance: V = sigma²(tau - 39.5) + sigma_basis².
- Measure the label flip rate (Binance-rebuilt vs official) on Oct by |z| bucket. I expect a few percent overall, concentrated at |z| < 0.3.
- If flips exceed about 10% in a cell, exclude that cell. Start with tau ≥ 120.

**3. Sigma and fair value**

- Forecast the *remaining-window* variance instead of using trailing variance. A HAR-style regression of forward RV on RV over 5 min, 15 min, 1 h and 1 d, times a time-of-day/weekday seasonal, plus in-window realised vol so far, would do. Score it by QLIKE on forward RV.
- Sixty 1-min returns give about 9% standard error on sigma. Use 5-10 s mid returns over 30-60 min as the main estimator.
- Phi is overconfident at |z| > 1.5. Use a Student-t (nu about 4-6) or an empirical CDF of standardised outcomes by tau bucket.
- Flag scheduled events (8:30 and 10:00 ET releases, FOMC) or exclude those windows.
- Do not expect sigma to be the edge. Makers already have it; your 5m lambda of about 0.15 says so.

**4. Where an edge could live**

Your history says the market prices in-window state fairly. The only things that worked were slow pre-open information (E2) and adding to favourites at 0.65-0.68.

- **Plausible:** early to mid window (tau 300-840), where E2-type inputs still carry weight. Specifically, the side that is ahead (sign D agrees with the model) at ask 0.55-0.80, where the fee is also lower.
- **Implausible:** tau < 120 (basis, Chainlink catch-up, fastest makers, the hold) and longshots below 0.40.

Pre-register one primary cell:
- tau 300-840, ask 0.55-0.80, side ahead and model-favoured;
- only markets E2 did not trade, with the add-on variant reported separately;
- margin 0.03;
- delay at the measured p90 lag;
- conservative fill rule from question 1.

On Oct, search only margin in {0.02, 0.03, 0.05}. Everything else is exploratory and cannot pass.

Raise the Step 2 bar to at least +3c/share at the p90 delay, with b > 0 at that delay. Even then it is only a licence to run Step 3.

**5. Prior and first check**

- Passes Step 2 as written: about 50%, mostly for the wrong reasons (lag and print bias).
- Survives Step 3 with meaningful volume: about 10%.
- Most likely good outcome: a small favourite-side edge that duplicates the add-on result and does not raise combined Sharpe.

Cheapest informative check, before building the XGBoost: on the Dec book-recording days, run plain P_fair through the Step 2 print pipeline and, for the same signals, compute P&L at the real ask at s + 150 ms. The difference in c/share is your proxy bias, and the trade-to-book matching gives the timestamp lag for free. If the bias is at least as large as the Step 2 edge, skip Step 2 and wait for book data.