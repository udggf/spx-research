# PREREG: the owner's 5-minute engulfing as a veto and as an exit, on T's and N6's past trades (5 Dec 2026, written before any run)

Owner, 5 Dec 2026: "in the 10 i did i looked at 1m then 5m, 3 of them had a 5m bullish engulfing candle while 1m did not show, so they were easy reversal sign"; to "veto + exit check on T's and N6's trades, then Brent": "Go". Claude. Checks of an entry filter and an exit on trades that already exist: nothing fitted or tuned.

## Trades
- T: the 985 trades of `PREREG_2026-12-05_t-trades-reversal-exit_v1.md` (Jan 2022 - Oct 2025).
- N6 (v2): the 907 walk-forward gate trades `n6_out/n6_gate_trades_v1.csv` (10 Jan 2022 - 19 Nov 2025), call target (action 1) or put target (action 5); entry = `dec_entm`, own exit = `Y_exm[row, action]` from `ag_n1_dataset.npz`.
- Each trade priced as in the reversal-exit check: same-day option at the money (`v3_opt.pick`), bought in option bar `mi = ent_m - 570`, sold in the bar after the SPY decision; fair (opens) and pessimistic (high in, low out) fills, 1.5 cents fee. Trades without an option file or entry print are dropped from every leg and counted. Allowed dates only.

## 5-minute candles
Built from END-labelled 1-minute bars: the candle ending at minute e (a multiple of 5) uses bars e-4 .. e (open of the first, max high, min low, close of the last); all five bars present.
**Engulfing against a position:** the candle and the one before have opposite colours; the candle's colour is against the position (green against a put, red against a call); its body covers the previous body (body high >= previous body high and body low <= previous body low, one of them strict).

## Veto (known at entry: candles ending at or before ent_m)
- **VC (primary):** the last complete 5-minute candle is an engulfing against the trade, OR it made a new low (put) / new high (call) beyond the 3 candles before and closed back inside (the 5-minute failed extreme "V2" of `PREREG_2026-12-05_t-trades-wick-veto_v1.md`).
- Shown: E5 (engulfing only), V2 (failed extreme only), by book.
**Judged (VC, both books pooled):** kept mean minus all-trade mean above 0 with a day-clustered bootstrap 5% bound above 0 (days resampled once, both means recomputed) at both fills; vetoed below kept in at least 3 of the years that have vetoed trades (fair fills); at least 40 vetoed priced trades. Otherwise "not shown".

## Exit
- **X (primary):** the trade's own exit, or earlier at the close of the first 5-minute candle that ends after entry and is an engulfing against the position; sold in option bar `mi = e - 570`.
- Shown: X5-only (engulfing, or 50% loss cap on the last price proxy, or 15:55).
**Judged (X vs own exit, both books pooled, paired per trade):** mean difference above 0 with a day-clustered 5% bound above 0 at both fills, and above 0 in at least 3 of 2022-2025 (fair). Otherwise "not shown".

## Checks
Look-ahead: veto and exit signs recomputed with every SPY price after the decision bar spoiled (all trades for the veto; 300 random exit decisions), must match; a positive control (veto one candle later must change some); the SPY move of each book's own exit recomputed from bars must match its stored move; Qwen and Kimi read the code before the result is opened.

## Amendment 1 (5 Dec 2026, after the Qwen and Kimi audits `qwen_out/en_audit_qwen.md`, `qwen_out/en_audit_kimi.md`; before any result was read)
A first run of the unaudited script printed counts only (priced T 852 / N6 748, VC vetoed 91); its result file was not opened and is overwritten. Changes:
1. Exit look-ahead test: 300 candle ends inside each trade's real holding time (not any time of day), plus every realised early exit recomputed with all prices after its candle spoiled; both must match.
2. X5 (shown only): the 50% cap is measured against each leg's own entry price (high paid for the pessimistic leg, open for the fair leg).
3. A 5-minute candle needs all five bars complete in open, high, low and close.
4. Checks raise errors instead of asserts; years with no kept trade are left out of the year rule instead of counting as NaN; holding times are also reported from the actual fill minutes.
Not changed: Qwen's bootstrap point (both day sums come from the same grouping, so they are aligned).
