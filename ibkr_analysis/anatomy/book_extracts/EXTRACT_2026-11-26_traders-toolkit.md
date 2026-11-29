# Extract: "The Trader's Toolkit: An Evidence-Based Framework for Intraday Trading on US Equity Indices" (owner's .md, Downloads)
Extracted 26 Nov 2026 by a reader agent (whole file read). The document is an AI-style literature synthesis: no data of its own; most numbers
come from practitioner blogs; the two headline strategies are named without their entry rules. Rules marked "from memory" are the reader's
recollection of the original papers and MUST be checked against those papers before coding.

## Setups usable for the specialist book (round 2)
| ID | Setup | Rule status | Notes |
|---|---|---|---|
| TK-C1 | Zarattini, Aziz & Barbon 2024 intraday momentum "noise band" (SSRN 4824172) | rules not in the doc; from memory: sigma_t = 14-day mean of abs(price_t / open - 1) per minute-of-day; upper = max(open, prev close) x (1 + sigma_t), lower = min(...) x (1 - sigma_t); checks at :00 / :30 from 10:00; long above upper, short below lower; trail max(band, VWAP); flat at close | we ran this as Playbook H1 (24 Nov): FAIL (5 of 8 years positive); OOS replication (Swedroe) also worse |
| TK-C3 | Stübinger & Schneider 2019 (JRFM 12(2):51) overnight-gap mean reversion "RVS" | rules not in the doc; reader recalls the paper trades S&P 500 CONSTITUENT stocks, not the index | index version would be a fade of the opening gap above k x gap volatility (our G1 trigger is the fixed-0.3% version) |
| TK-C4 | Practitioner gap-fill fade (NASDAQ, 3-min): gap > 0.5%, reversal candle (unspecified), volume > 20-bar average, EMA50 > EMA200 for longs; stop 1 ATR, target / trail 2 ATR | partly specified; blog only | |
| TK-C5a | Plain 5-minute ORB on SPY 2008-2025: no net return; filters unspecified | blog (Concretum) | |
| TK-C5b | ES 5-min ORB: skip if range > 0.55% of the open; skip Tuesdays (post-hoc); $700 max loss | blog (edgeful), six months | |
| TK-C5c | Zarattini, Barbon & Aziz 2023 ORB (from memory): side = colour of first 5-min bar (doji none); enter at 2nd bar open; stop at bar 1 opposite extreme; target 10R else close | from memory, verify | |
| TK-C6a | VWAP trend (Zarattini & Aziz 2023, from memory): always in the market from ~09:31, long above session VWAP, short below, flip on each cross, flat at close | partly from memory; QQQ 2018-23 Sharpe 2.1 claimed | cost-sensitive (many flips) |
| TK-C6b | VWAP + session bias: close > VWAP and > day open (+ bar colour); trail 1.5 ATR | blog, no results | |
| TK-C6c | VWAP reclaim 10:00-11:30: price below VWAP then closes back above | blog, no results | |
| TK-C6e | VWAP breakouts larger / faster on negative-GEX days | unsupported claim | fits our movement result |
| TK-C7 | ICT fair-value gap (3-bar gap) reversal | no rules in the doc; near-zero expectancy per its source | |
Also not in the doc but cited by the reader: Gao, Han, Li & Zhou 2018 (first half-hour -> last half-hour), tested here 23-24 Nov (L5-G / H).

## Overlays (risk, not direction)
Volatility targeting (target 20-30%, no estimator given), fixed fractional 1%, fractional Kelly (no fraction), daily stop -2% to -3%
(unsupported), flat by 15:45, max trades / consecutive-loss stops (no numbers). The document's own conclusion: limits cut variance, not
expectancy.

## Overnight / global hours
Nothing in the document.

## Errors the reader flagged
Duplicate citation ([11] = [12]); misattribution (max trades per day credited to pysystemtrade, source is a GitHub repo); "2022 study" is a 2019
paper; RVS max drawdown 0.5991 next to Sharpe 2.52 implausible; sub-period consistency mislabelled out-of-sample; CTA Sharpe claim reversed
(negative autocorrelation makes square-root scaling overstate volatility, so Sharpe is understated); VT "consistently improves Sharpe"
over-generalised.
