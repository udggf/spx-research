# Owner paste, 6-7 Dec 2026 (~23:45 AEST): Gemini, after-hours (16:00-16:30 ET) unwind of single-stock closing-imbalance inventory

Summary: for the single-stock closing-auction imbalance fade (method 1 of the earlier paste), unwind 30-50% of the filled inventory on lit ECNs between 16:00 and
16:30 ET and carry the rest overnight; traps named (FINRA TRF "Form T" prints that are not lit liquidity; NYSE does not trade after 16:00; NYSE closing prints can lag
16:00 by seconds to minutes; no Reg NMS 611 / LULD after the close, limit orders only); a synthetic multi-ECN book schema, a sector-contagion news veto, cum- vs
ex-dividend accounting, a two-stage SPY beta hedge, reference Python, and four calibration checks.

Claim status (Claude, 7 Dec 2026):
- OUT OF SCOPE for this project: single stocks (not SPY / SPX options), needs direct ECN feeds (XNAS ITCH, ARCX Pillar, EDGX / BATS PITCH), the closing imbalance
  feed and a real-time news feed: none held, all paid (owner: no paid data subscriptions), and short selling / stock inventory is outside the owner's
  options-only trading.
- The microstructure facts listed (TRF prints, NYSE after-hours venue switch, DMM print lag, no 611 / LULD after hours) are standard and plausible; the numbers
  (unwind percentages, lit volume shares, fees) are UNVERIFIED here. Nothing is tested.
