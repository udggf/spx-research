# PREREG 7 Dec 2026: the frozen new-rule crypto model, forward, on real prints - three ways of buying (owner: "Go go")

Written and committed before any forward window is scored. Research only: public Binance prices and public Polymarket prints, fetched after the fact;
no new process on the VPS, nothing on the VPS changed, no orders.

## What is tested
- The frozen candidate `frozen_newrule_v1/` (commit bc44c45; model sha256 5da1c122...): v1 inputs, trained 1 Jan 2025 - 6 Dec 2026, side = the more likely
  side, trade if p_side >= fitted decision-time price + fee + 0.05 (PRIMARY); margin 0.03 shown beside it.
  Fitted decision-time price = 0.434 + 0.145 x table + 0.332 x (p_side - 0.5).
- Its 2024 read: 61.2% of 2,319, +6.5% a trade at that fitted price (`PREREG_2026-12-07_crypto-newrule-model-dev_v1.md`). The open question is the price.

## Windows
- BTC and ETH 15-minute windows with t0 from 7 Dec 2026 00:00 UTC through 20 Dec 2026 23:45 UTC (14 complete UTC days), settled, with the new rule wording.
  Outcome = the real settlement. Inputs from Binance (1 s bulk files or API; 1-minute candles), built by `crypto_newrule_panel_v1.py range`, the same code as
  development (checked identical on 4 - 6 Dec).
- Prints: every public trade of each market (data API v2), `crypto_newrule_prints_v1.py`.

## Entries (`crypto_newrule_entries_v1.py fwd`)
- A (PRIMARY) taker at decision time: the highest BUY print on the side's token in [t0-30, t0-3); no print = no trade (counted). Fee 0.07 p (1 - p).
- B taker at the open: the highest BUY print in [t0-10, t0+10). Fee as A.
- C resting bid at the fitted price rounded down to 0.01, posted t0-5, kept to t0+120, filled only if a print trades through it (below it on the side's token,
  or above 1 - bid on the other); no fee. C+ (at or through) shown.

## Reading (fixed now), PRIMARY = margin 0.05, entry A
- Read once, on or after 21 Dec 2026 (AEST 21 Dec 11:00 or later), on all 14 days.
- PASS if mean per $1 >= +4% AND win rate >= 58% AND the average A price is no more than 0.02 above the fitted price. A PASS leads to a paper book with real
  asks at t0-5 (prereg first, the owner's OK to start any process), then money only on the owner's word.
- FAIL if mean per $1 <= 0. Otherwise UNCLEAR: the same test is extended by 14 more days (read on or after 4 Jan 2027), once.
- Expected about 6 candidate trades a day, about 4 with an A print: roughly 55 - 85 PRIMARY trades in 14 days. This is a price check more than a
  profit proof (one trade's sd is about 0.85, so 70 trades give a standard error near 10% a trade).

## Development check before writing this (4 Dec 16:45 - 6 Dec, walk-forward p, model trained to 30 Nov; shown, not deciding)
- Margin 0.05: 29 candidate trades. A 19 with a print, 79% won, price 0.581 (fitted +0.016), +33% (t 2.0). B 29, price 0.602 (+0.037), +17%.
  C filled 79%, +16%; the 6 unfilled all won.
- Margin 0.03: 80 trades. A 52, 65%, price 0.555 (+0.001), +14%. B 77, 0.580, -0.1%. C filled 85%, 54% won, -0.8% (unfilled would have won 83%).
- Margin 0: 227 trades. A -4%, B -8%, C -5%.
- Read: a resting bid is filled mostly when it is wrong (adverse selection), so C is not better than a taker; buying before the open (A) costs 2 - 4 cents less
  than at the open (B). Tiny samples, inside the data the price was fitted on.

## Expected, written first
- A at margin 0.05 near +3 to +8% a trade; B about 3 points worse; C no better than A. UNCLEAR is the most likely reading after 14 days.

## Addition (7 Dec 2026, owner: "No need frozen data straight to pilot if you deem it good enough"), before any forward window is scored
- Claude's judgement: not good enough for money yet (+6.5% a trade on 2024 only at the decision-time price; +1.7% at the open price; real asks never
  measured). Good enough for the pilot as a DRY RUN that reads the real order book at t0-5 s.
- Started on the VPS 7 Dec 02:05 UTC: unit ct-newrule, `newrule_paper.py` (no order path), live inputs from `newrule_feats.py`, checked identical to the
  training panel on 148 windows of 4 - 6 Dec (every input < 1e-6, model p equal). Real asks replace the after-the-fact print proxy for entry A.
- The reading of this prereg is unchanged (14 days, on or after 21 Dec); the dry-run book's real-ask results are shown beside it (rules take_m05 = the frozen
  rule filled at the walked real asks; take_m03; take_ask_m05 = buy only if p_side >= real best ask + fee + 0.05). Switching money on stays the owner's
  own command (go_live script pattern); nothing here can place an order.
