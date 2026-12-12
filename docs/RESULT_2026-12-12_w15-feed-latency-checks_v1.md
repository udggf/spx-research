# RESULT 2026-12-12 (~05:15 UTC) - owner's three checks on the live w15 losses: feed age, stale price at decision, Binance move after entry

1. **Feed age (live, VPS):** clock NTP-synchronised (Ubuntu server, offset +0.3 ms). 60 s on the same Binance kline_1s stream (4 coins, 238 messages):
   receive - Binance event time median 122 ms (p90 125, max 138); a closed 1 s bar reaches the VPS median 174 ms after it closes (p90 240, max 361). Not late.
2. **Price at each decision (21 live decisions incl. 5 blocked by HALT):** the bot's logged D equals Binance's own 1 s history for bar n-1 (the latest closed bar)
   exactly in 21 of 21 (mismatch 0.000 bp). Not stale. (`crypto_w15/w15_feedcheck_v1.py`)
3. **Binance after entry, for our side (bp):** live 2 s -0.82, 5 s -1.08, 10 s -1.31, worst in 10 s -1.84. Same measure on the backtest fills
   (`iw15_fwd_baseline_v1.py`): 11 Dec sim (49) -0.77 / -1.21 / -1.17, worst -2.57; PMData sim (621) -0.40 / -0.49 / -0.66, worst -1.60.
   The dip keeps going ~1 bp on Binance after entry in the profitable backtests too (a 15-min window's sd is ~20-30 bp): a property of the rule, not a live defect.
   Live winners vs losers: 10 s move -1.22 (won) vs -1.21 (lost) - no difference.
Reading: the feed, the clock and the decision price are fine; the post-entry drift matches the backtest. These do not explain the live losses (12 settled, 7 won).
Not done (research earlier): waiting longer to buy the continued dip - in the PMData judge d5 (later entry) earned +0.75c vs +1.82c at d2.
