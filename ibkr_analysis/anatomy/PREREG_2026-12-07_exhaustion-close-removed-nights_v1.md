# PREREG 7 Dec 2026: the nights the exhaustion close playbook removes (two cells), SPY shares

The last unmapped corners of the exhaustion close rule (part 3 of Trading Model V1). Free: data held. Written and committed before any number. Record check:
on file are the trades below the 200-day average WITH VIX over 28 (4 trades, +337 bp); the two cells below were never read.

## Cells (fixed now; everything else is the frozen rule: close position <= 0.15, stretch A or B, entry 15:57, the frozen exit, one trade at a time per cell)
- **(a) Calm downtrend:** the 15:56 price is at or below the 200-day average AND yesterday's VIX close is at or under 28 (the frozen rule needs above the
  average, or VIX over 28). The veto on a next-day Fed / CPI / jobs day stays.
- **(b) Event eve:** the frozen rule signals but its veto removed the night: the next session is a Fed decision day (all years) or a CPI / jobs day (calendar
  held from 2021 only, as in the frozen rule).
- A night is taken only when, on what is known at the close of D: no frozen-rule trade is open over the night of D, the frozen rule did not signal on D-1, and
  no Trading Model V1 day (F1; setup 1 from Nov 2022) falls on D-1 or D.
- Data: SPY 2016 - 19 Nov 2025, same loader, reserved rows dropped. Self-check: the generalised loop reproduces the frozen rule's 79 trades first.

## Reading (fixed now, per cell; no "without the best N" bar)
- **PASS:** at least 10 trades, winners >= 65%, mean >= +20 bp, t >= 2, positive in >= 60% of the years with >= 3 trades. A pass is a LEAD on seen years: its own
  forward paper record; part 3 is not changed (the owner's decision).
- FAIL or fewer than 10 trades: closed; the playbook's gate / veto stays as written.
- Two cells are read, so one pass at t just over 2 is weak; said now.
- Shown: by year, by exit, the ordinary hold of the same length; for (b) by kind of event.

## Expected, written first
- (a) 1 to 2 trades a year, mean between -20 and +20 bp. (b) about 1 a year, mean +20 to +50 bp but too few for t 2. PASS for either about one in five.

## Amendment 1 (independent review of `ecrg_train2_v1.py`, before any number)
- No blocking defect; the loop reproduces the frozen rule, the blocked nights are as planned and use nothing after the close of D.
- Year bar, made exact: it is read on the years with 3 or more trades; if a cell has no such year, it becomes "mean positive in both 2016-20 and 2022-25".
  The number of such years is printed.
- Added: the kind of event for cell (b) (Fed / CPI / jobs); the trades that the "Model V1 day on D" block alone removes (it is fixed at 16:00, three minutes
  after this entry), as information for both cells; three sanity checks (cell (b) nights are frozen-rule signals, cell (a) nights are not, neither is a
  frozen-rule trade).
