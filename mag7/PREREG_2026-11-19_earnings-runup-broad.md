# Pre-registration: pre-earnings straddle run-up, broad universe (19 Nov 2026, before any of this data is downloaded)

Owner, 19 Nov 2026: "1" (broaden the universe), then "~150-200 most-traded". Source idea: Gao, Xing & Zhang (2018, JFQA),
"Anticipating Uncertainty: Straddles around Earnings Announcements": at-the-money straddles bought a few days before an
earnings release and sold before it gain as implied volatility rises into the event (+3.3% gross, all firms; +1.8% for
large, well-covered firms; 1996-2013, 10-60 day options). Question here: does the run-up exist in SHORT-DATED options
(at most 14 days to expiry) since late 2021, after costs?

**Universe (fixed rule, no returns used).** Hugging Face dataset syncster-data/historical-market-data,
`data/options/1m/<TICKER>/<expiry-year>.parquet`. Rank every ticker by the size of its expiry-year-2022 file (a measure
of option trading activity). Walk down the ranking and keep a ticker if it (a) has expiry-year 2022 and 2023 files,
(b) maps to an SEC registrant (SEC company_tickers.json) with 8-K item 2.02 filings in 2021-2023 (so funds, ETFs and
foreign 6-K filers drop out). Stop at 200 tickers; the Mag 7 are always included. Known bias: tickers that no longer
exist or changed symbol may be missing (survivorship); reported, not fixed.

**Data split (Mag 7 lock rules).** Train: events with E on or before 2023-06-30 (data starts about Oct 2021; AAPL and
TSLA also 2016-2021 from the files already downloaded). Validation: E from 2023-07-01 to 2023-12-28. Locked: 2024 onward
(no expiry-year 2024+ file is downloaded).

**Event day.** Earnings = the last 8-K item 2.02 filing in any 40-day cluster (earlier ones in the cluster are other
events). Accepted at or after 16:00 ET: after-close release, E = filing date. Accepted before 09:30 ET: before-open
release, E = previous trading day. Accepted 09:30-16:00: dropped (timing unclear). Known risk: a before-open release
whose 8-K is filed after 16:00 would make E one day late (the hold would then include the release); count of events
filed 16:00-23:59 on a day whose straddle already lost more than 25% overnight is reported as a timing check.

**Trade.** Entry: trading day E-3, 15:45 ET (last trade of each leg in bars 15:40-15:44). Expiry: the nearest expiry
strictly after E with at most 14 calendar days to expiry at entry (none -> event dropped, counted). Strike: the
at-the-money strike = the strike, among those with both legs traded in the entry window, where |call - put| is smallest
(no stock data needed; split-proof). Exit: trading day E, 15:45 ET (last trade 15:40-15:44; else last trade 15:00-15:44;
else the event is dropped, counted). Costs: buy at last + $0.02, sell at last - $0.02, $0.65 a contract each way, both
legs. Beside, not a pass check: the same with slippage 5% of each leg's price.

**Measure and PASS.** Per-event net return on the straddle cost r. PASS (train), all: mean r > 0 with t >= 2.0
(standard errors clustered by calendar week of E); mean r > 0 in each half of the train events split by date; median
r reported. Power stated now: about 1,200 train events, per-event SD about 25% (from 2022-23 Mag 7 1-3 day straddle
holds already seen), expected t about 2.4 at +1.8% (large firms) and about 4.5 at +3.3%. Validation, run once only
after a train PASS: mean r > 0. Reported beside: Mag 7 subgroup, the 50 most-traded subgroup, by year, by days to
expiry. FAIL otherwise; no variants afterwards (no other entry days, times, expiries, strikes or cost rules).

## Amendment 1 (19 Nov 2026, before any price data of the new universe is downloaded)
The rule produced 178 tickers, not 200 (`data/universe_200.csv`): only about 220 tickers have both 2022 and 2023 option
files, and the tail has very little trading (131 have a 2022 file over 1 MB, 92 over 5 MB). Mix by the rule: large caps
plus heavily traded retail names (AMC, GME, COIN, RIVN, LCID...). Earnings from SEC (`data/earnings_broad.csv`):
2021-10 .. 2023-12: 969 after-close, 568 before-open, 11 intraday (dropped). Revised power: about 800 usable train events
expected after the trade-window filters -> expected t about 2.0 at +1.8% (below the 2.3 run bar) and about 3.8 at +3.3%.
Borderline; the owner is told before the download. Rules above unchanged.

## Result (19 Nov 2026): train FAIL, confirmed by a blind replication
Two independent implementations (Claude: `ml/test_runup_broad.py`; Antigravity, blind: `antigravity_runup_replication/`)
chose the same 469 events, with identical E, D, expiry, strike and gross return on every one. Net r differs on 7 events
only: a leg whose exit price after the $0.02 slippage was under $0.05 was abandoned (proceeds 0) in Claude's version and
sold at last - $0.02 less the fee (the literal rule) in Antigravity's. Mean +2.02% vs +2.03%.
- n 469 (fewer than the ~800 planned: most filings predate the option files; 496-533 had no paired strike at entry).
- Net mean +2.03%, t 1.30 (clustered by week), median -2.64%, SD 27.8%, win 44%. Halves +2.78% / +1.28%.
- Gross +5.56%. With 5% slippage a leg: -5.3%.
- -> FAIL (t < 2.0). Validation not run. No variants.
- Beside only: 50 most-traded +4.81% (t 2.59), ranks 51-178 -2.43%; Mag 7 +5.48% (t 1.83); after-close +2.57%,
  before-open +0.8%; 2022 +3.9%, 2023 H1 -0.7%.
- Timing check: the literal reading (straddle down >25% from E-1 close to E open, after-close events) flags 1 event
  (SCHW 2023-04-17, -37.6%: probably a morning release filed after 16:00, so the hold included it). Claude's version
  measured E-1 to E 15:45 instead and flagged 8; either way the mean barely moves.
