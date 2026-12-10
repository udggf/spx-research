# PREREG: Bitcoin halving cycle as a dated paper forecast (9 Dec 2026, 23:27 AEST, Claude; owner: "Yes" to writing it down and tracking it with no money)

Paper only. No money, no order, no change to the crypto bot. Not financial advice. Separate from the $5k-to-$50k plan.

## The idea (owner, 9 Dec)
"Buy about 500 days before the halving, sell about 500 days after." Past cycles (daily closes, approximate):
| Halving | Low before | Days before | Peak after | Days after |
|---|---|---|---|---|
| 28 Nov 2012 | - | - | Dec 2013 | ~370 |
| 9 Jul 2016 | Jan 2015 | ~540 | Dec 2017 | ~525 |
| 11 May 2020 | Dec 2018 | ~515 | Nov 2021 | ~550 |
| 20 Apr 2024 | Nov 2022 | ~515 | 6 Oct 2025 (close $124,720) | ~535 |
Three full cycles only: no test on past data can tell this from luck. This file makes it ONE forward forecast with fixed dates and lines.

## State when written (fetched 9 Dec 2026, 23:27 AEST)
- Block height 979,430 (mempool.space: next retarget 979,776, 346 blocks left). The halving is block 1,050,000: 70,570 blocks away.
  At 600 s a block: about 12 Apr 2028. At the last period's 638 s: about 13 May 2028. So H is expected April-May 2028, and H - 500 days
  falls about late Nov to late Dec 2026: now.
- BTC-USD (Coinbase daily closes, `btc_daily_coinbase_20221101_20261209.json`): peak close $124,720 on 6 Oct 2025; lowest close since then
  $43,023 on 5 Dec 2026; 9 Dec 2026 close so far $49,644 (-60% from the peak). Closes: 1 Jan 2026 $88,738; 1 Apr $68,112; 1 Jul $59,961;
  1 Oct $84,849; 1 Nov $78,231; 1 Dec $59,627.

## Fixed definitions
- Prices: Coinbase BTC-USD daily candles (UTC days), the close. If Coinbase is unavailable, Bitstamp BTC-USD daily close, said so in the read.
- H = the UTC day block 1,050,000 is mined (mempool.space block timestamp).
- Entry = the close of UTC day 10 Dec 2026 (the first full day after this file is committed). Exit = the close of UTC day H + 500.

## Three claims and their lines (decided when the data exist; nothing is re-dated afterwards)
- **C1, the low comes about 500 days before H:** the lowest daily close between H - 700 and H falls between H - 620 and H - 380.
- **C2, the peak comes about 500 days after H:** the highest daily close between H and H + 900 falls between H + 380 and H + 620.
- **C3, the trade pays:** Exit / Entry - 1 is at least +100%.
- Reported beside them, deciding nothing: the deepest fall below Entry before H + 500; Exit / Entry; the date and level of the peak.
- The forecast "worked" only if C3 holds. C1 and C2 say whether the timing rule itself held.

## Expected, written first
- Gains have shrunk each cycle (low to peak roughly 100x, 20x, 8x). Expected Exit / Entry about 2x-3x if the pattern holds at all.
- Chances, my guesses: C1 about 55%, C2 about 40%, C3 about 50%.

## Reads
- Each 1 Jan and 1 Jul: BTC close against Entry, one line (information only).
- On H + 1: C1 decided. On H + 501: C2 (as far as H + 500) and C3 decided; C2 final on H + 901.
