# RESERVE DATA LEDGER - crypto Up/Down lines (started 9 Dec 2026, 10:36 AEST, Claude)

**Owner, 9 Dec 2026:** "Dont use all right leave some for future test in case fail."
Rule: before any new test, look here; use only data marked FREE for that line; anything marked RESERVED is touched only for a final confirmation or a
redesign after a fail, once, with the owner's go, and then moved to SPENT here with the date.

Binance 1-second files on train2 (~/mm/crypto1s): BTC + ETH from 1 Jan 2021; SOL + XRP from 13 Nov 2026; DOGE / BNB / HYPE from Dec 2026.

## 5-minute line (models m5h v2, v3-5m, M3-5m, BLEND-5m, N1 / N2, three-arm arms)
- SPENT: 2025 (fit), Mar - Oct 2026 (check, read many times), 20 Nov - 6 Dec 2026 BTC hs5m books, 8 Dec 2026 four-coin books,
  2021 / 2022 / 2024 (stage 1b, read once 9 Dec 10:09 AEST).
- **RESERVED: calendar 2023 (BTC + ETH)** - never built or scored by any 5-minute model. Keep for a final confirmation.
- FORWARD: books from 9 Dec 08:40 AEST belong to the 15 Dec read (and a pass's second week 16 - 22 Dec). Not to be looked at before.

## 15-minute M3 TWAP-Rev (new rule)
- SPENT: 1 Jan 2025 - 6 Dec 2026 BTC + ETH (history, 9 Dec); SOL + XRP 14 Nov - 6 Dec 2026; pre-open books 7 - 9 Dec 10:30 AEST.
- **RESERVED: 2021, 2022, 2023, 2024 BTC + ETH** - TWAP-Rev never tested on them.
- FORWARD: windows from 9 Dec 10:30 AEST belong to the 16 Dec early look (decides nothing) and the 22 Dec counted read. Not to be looked at before.

## 15-minute live model line (S1-base, M2, M3 15m) - the other crypto session's and the pilot's
- 2021, 2022, 2023 read for the frozen v1 (7 Dec); 2024 read once by v1; 2023 - 2024 used as training history for S1-base / M2. No untouched full
  year left for this line; forward windows only (the 14 Dec read). Check the crypto session's ledger before any new 15-minute model test.

## Still FREE (no line has used them)
- BTC + ETH 1-second data before 2021 is not on train2 (would need a fetch; Binance has 1-second klines back to about 2020 - unsure).
- Any coin / period not listed above for a given line.
