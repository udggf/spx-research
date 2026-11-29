# Playbook B expressed with multi-day CALLS (24 Nov 2026, BEFORE any option quote for these trades is bought or seen)
**Owner's instruction** (relayed by the L5-O session): "test B with calls" ("Go", about 12:05 AEST, after "Percentage too low was
expecting more" on B's lockbox result).

**The question:** does buying a call on B's signal and holding it to B's own exit turn B's edge into a larger return on the money
at risk, after real costs, and with what losses?

## 1. Trades (B's own, unchanged)
- **Entries and exits:** B_base v2.1 exactly. Buy at the close on the signal day; sell at the close of the first day the close
  is above SMA(5).
- **2016-23 (study):** the 67 trades of `playbook_B_blotter_unit_v1.csv` BASE.
- **Checks on dates that are already open** (the SPY moves are known; only the option cost and decay are new), reported
  separately:
  - lockbox 2024-25: 16 trades;
  - Massive 2025-26: 8 trades;
  - the forward-paper trades from 2026-07-10.

  After the two openings there is no untouched history left. New evidence comes only from forward paper.

## 2. Option (fixed now)
- **Type:** SPY CALL only (standing finding: calls, at or slightly in the money, never out of the money, long holds).
- **Expiry:** the first listed expiry >= the entry date + 21 calendar days. B's longest hold is 13 calendar days in 2016-23 and 10
  in the holdouts, so the option cannot expire before B exits, and the 3-week tenor keeps time decay modest.
- **Strike arms (3):**

  | arm | strike nearest to | role |
  |---|---|---|
  | ATM | the entry close | secondary |
  | ITM1 | close x 0.99 | **PRIMARY**, named in advance |
  | ITM2 | close x 0.98 | secondary |

- **Fills:**
  - buy at the ASK stamped 15:59 on the entry day; sell at the BID stamped 15:59 on the exit day;
  - commission $0.70 a contract a side;
  - no usable quote (missing, ask < $0.05, ask < bid) = the trade is skipped for that arm and counted.
- **Trial ledger:** +3 (one per arm). No arm is chosen on results; all three are reported, and the primary is named now.

## 3. Reported for each arm and period
**Per arm and period:**
- return on premium per trade (mean, median);
- $ per contract;
- winners, the worst trade and the total;
- by year;
- the total without the 2 best trades;
- the typical losing trade as a share of the premium.

**Measured costs:** the spread plus commission, as a % of the premium.

**Beside each arm, the same dollars in SHARES:** the premium invested in SPY at B's entry close and sold at B's exit close, with
dividends and $0.009 a share.

**The money check** (standing finding 8): every number is after costs. A placebo is not needed here, because B's direction is
fixed and already tested. The "without the 2 best" is beside every total.

## 4. Also reported (owner, via the L5-O session): plain-shares arithmetic, labelled as arithmetic, not advice
B in shares at 1x, 2x and 3x size: total and maximum drawdown over each trade sequence, for 2016-23, 2024-25 and 2025-26. Size x
the trade return; costs scale with size.

## 5. Data
**What is bought:** Databento OPRA.PILLAR cbbo-1m, only the planned contracts:
- strikes from close x 0.975 to close x 1.005, one expiry per trade;
- 15:50-16:00 on the entry day and 15:50-16:00 on the exit day.

**Spending:** the owner's key in their own tmux session; free estimate first, then the download. Hard cap: the owner's $10 total
for this session's option data.

**Date limit:** quotes end before 2026-11-25. Both holdouts were opened by the owner earlier today.

## RESULT (24 Nov 2026, run once; B_calls_study_v1.py, B_calls_out_v1\)
Data: 59 of the 62 windows that first failed were re-fetched with the first expiry LISTED on the entry day (databento_opra_b_calls_fix_v1.py;
the Tue/Thu expiries 21 days out are not listed yet on the entry day). Usable ITM1 trades: 65/67, 15/16, 8/8, 3/5.
PRIMARY arm ITM1 (strike 0.99 x close, about 0.60 delta), one contract a trade:
| Period | Trades | Win | Mean on premium (95% interval) | Median | $ total | $ without the 2 best | Years + |
|---|---|---|---|---|---|---|---|
| 2016-23 | 65 | 68% | +2.5% (-7.4%, +11.8%) | +13% | +1,202 | +29 | 4/8 |
| lockbox 2024-25 | 15 | 80% | +18.3% (+8.8%, +26.8%) | +21% | +3,698 | +2,523 | 2/2 |
| Massive 2025-26 | 8 | 63% | +2.4% (-9.1%, +11.6%) | +9% | +377 | -103 | 1/2 |
| catch-up | 3 | 100% | +22.0% | +18% | +1,080 | | |
ATM and ITM2 tell the same story (2016-23 mean +3.4% / +2.1%).
**Calls vs the same exposure in shares (delta-matched, after costs):** calls make LESS in every period: 2016-23 $1,202 vs $5,018;
lockbox $3,698 vs $4,919; Massive $377 vs $1,754. The calls' only gain is capital: about $1,400 of premium carries the exposure of about
$34,000 of SPY, and the loss is capped at the premium (worst trade -86%).
**Verdict: fails the owner's option money gate** (2016-23 interval spans zero, 4/8 years positive; the 2016-23 total rests on 2 trades).
B stays a shares playbook. Calls are only a capital-saving form of it, paid for by 25-80% of the share profit.
