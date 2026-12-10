# Owner paste, 6 Dec 2026 (~23:25 AEST): Gemini, "six additional liquidity-provision / flow-dislocation methods"

Methods, in our words: (1) single-stock closing-auction imbalance fade (15:50 imbalance feed -> next morning); (2) FOMC: fade the 14:00-14:28 statement move from
14:30 to 15:15-15:30 (post-pandemic press-conference reversal), and the T-1 hedging-pressure reversal; (3) quarter-end / month-end pension and target-date
rebalancing (SPY vs bonds quarter-to-date spread >= 5%; T+1 bounce about 17 bp); (4) Treasury auction 13:00 concession in ZN / ZB; (5) size-filtered opening gap
fade: buy at the open only above the 200-day average after a 0.30-0.85% gap down, hold 60 minutes (claimed 64-88% winners 2016-2026); (6) same-half-hour
institutional periodicity in single stocks. Also "stopped working": ETF NAV arbitrage for non-HFTs, top-of-book OFI at > 1 s latency, short dispersion.

Claim status (Claude, 6 Dec 2026):
- (5) TESTABLE NOW: `PREREG_2026-12-06_gap-down-buy-uptrend_v1.md`. Related earlier: pre-market description (gap downs 0.2-0.5% had 58% up days), setup 1.
- (2) Press-conference fade: TESTABLE on 29 SPXW FOMC days, but our follow test (-17.7% at 14:41) was seen first; to be pre-registered as its own test with that
  disclosed. T-1 hedging reversal: our cycle 41 found the opposite sign (a pre-decision DRIFT up, a LEAD), options positive far from a pass.
- (3) Quarter-end rebalancing: testable on daily data (SPY vs TLT as the bond leg; IEF not held); rare (1-2 a year).
- (1), (4), (6): OUT OF SCOPE (single stocks, Treasury futures, closing-auction imbalance feed not held).
- All numbers, papers and 2026 citations in the paste are UNVERIFIED here (several cited 2026 works could not be checked); the "64-88% win rate" has no stated source.
