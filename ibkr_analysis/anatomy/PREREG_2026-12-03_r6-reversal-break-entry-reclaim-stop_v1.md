# PREREG R6: the owner's reversal entered on the break, stopped on a reclaim (3 Dec 2026, before any run)

From the Gemini report (entry / stop / target). Claude (A-line). Events as in the counting test (15-minute and 1-minute charts stretched, fast break through the 1-minute middle line within 5 bars), one per direction per 30 minutes. No model fitted; allowed dates only.

**Trade:** reversal direction, entered at the close of the minute after the break (no waiting for the hold).
**Exits, first to happen:** target = the 15-minute middle band touched; stop = a 1-minute close back through the 1-minute middle line against the trade (exit at the next minute's close); time = 15 minutes after entry; and in any case a new extreme beyond the top.
**Result:** cents of SPY scaled to $680, 9 cents cost.
**Pass:** above zero after cost on 2022-2024 (weekly bootstrap one-sided p at most 0.05) and on Dec 2018-2020. 2025 apart.
**Reported, deciding nothing:** split by the share of the distance to the 15-minute middle band already used at entry (at most 0.45 / more); by time of day (before 10:00 / 10:00-14:30 / after 14:30).

## RESULT (21:40 AEST 3 Dec 2026): NO PASS
- All trades: Dec 2018-2020 -5.5 +- 11.0 cents after cost (101); 2022-2024 -7.7 +- 5.8 (171, winners 36%); 2025 -1.5 +- 10.2 (45).
- The reclaim stop ended 75% of trades (129 of 171 in 2022-2024); the target was reached on 12%. The 1-minute middle line is too close: price wiggles back through it within minutes.
- Splits (deciding nothing): entries that had used more than 0.45 of the distance did better (+12.4 in 2022-2024, +38.7 in 2018-2020, -7.8 in 2025; 13 to 34 trades), the opposite of the Gemini rule; time of day flips between periods.
