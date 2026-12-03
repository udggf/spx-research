# PREREG: the owner's reversal as a trade (3 Dec 2026, before any run)

Owner: "I'm happy for you to even experiment". Claude (A-line). Events exactly as in `PREREG_2026-12-03_reversal-vs-retrace-counting_v1.md` (fast break, then the 1-minute middle line holds for 5 bars). No model fitted; no reserved period.

**Trade:** in the reversal direction (short after a top, long after a bottom), entered at the close of the minute after the hold is confirmed.
**Exits (first to happen):** target = price touches the 15-minute middle band (exit at that minute's close); stop = a new extreme beyond the top (exit at that minute's close); time = 15:55 close.
**Result:** cents of SPY scaled to $680, 9 cents cost. Reported beside it: the same trade after a fast break that was reclaimed, and after every fast break.
**Pass:** the hold trades are above zero after cost on 2022-2024 (weekly bootstrap one-sided p at most 0.05, at least 50 trades) and above zero on Dec 2018-2020. 2025 reported apart.

## RESULT (20:45 AEST 3 Dec 2026): NO PASS
- Hold trades: Dec 2018-2020 +26.1 +- 34.1 cents after cost (39); 2022-2024 -14.3 +- 25.6 (67, winners 51%, 36 targets / 29 stops); 2025 +92.0 +- 69.2 (15).
- Reclaimed: +4.7 / +12.1 / -52.5. Every fast break: +13.0 / +1.7 / -4.4.
- Reading: the hold raises the odds of reaching the 15-minute middle band (counting), but entering after the 5-bar hold leaves the stop (beyond the old top) far away and the target close, so the wins are small and the stops large; the odds do not turn into money.
