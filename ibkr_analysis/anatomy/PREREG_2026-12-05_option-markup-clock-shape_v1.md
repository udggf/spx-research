# Does the same-day option markup have a clock shape? (Qwen design 4a; 5 Dec 2026, written before it is computed)

Data: step B's rows (`vb_out/vb_rows.parquet`): SPY same-day at-the-money straddle at each decision minute 10:00-14:00 (every 5th minute), implied move on the variance clock, realised move. 2022-2025 (to 19 Nov). Step B's overall averages are already known (realised about 0.89 of implied); this splits them.
- **Buckets:** 60-minute holds by start hour (10, 11, 12, 13, 14 o'clock) x day type (FOMC day, first-Friday jobs day, other Friday, other day). Also the to-close hold by start hour.
- **Measure:** mean realised / implied move, share of windows where realised beats implied; standard errors clustered by day.
- **A cheap bucket counts only if:** ratio at least 1.05, t-statistic of (ratio - 1) above 3 with day clusters, at least 150 days in it, and ratio at least 1.05 again in 2025 alone (the held-out last year).
- Expected: every bucket below 1.00 (Qwen's and our expectation). If so, the intraday "buy movement" route is closed for these buckets and the 0DTE line turns to direction (B1 / B2 / direction model).

## RESULT (5 Dec 2026): no cheap bucket
- 60-minute holds by start hour (10:xx, 11:xx, 12:xx, 13:xx, 14:xx): realised / implied 0.88, 0.84, 0.86, 0.91, 0.87 (t -4 to -9); 2025 alone 0.82-0.94. To-close holds: 0.83-0.92.
- By day type (60-minute holds): FOMC days 0.44 (mornings 0.27-0.46: the event markup is priced into the morning; only the window spanning 14:00 reaches 0.94); other Fridays 0.88; other days 0.88; **first-Friday jobs days 1.06 (43 days, t 1.2; 2025 1.05)**: the only group above 1, too few days and too weak to count.
- **Reading:** the markup is there at every hour; there is no clock window where same-day options are cheap. Jobs days are a weak lead (after the 8:30 report the option prices less movement than comes), recorded, not a pass. The 0DTE line turns to direction: B1 / B2 / direction model, then step C.
