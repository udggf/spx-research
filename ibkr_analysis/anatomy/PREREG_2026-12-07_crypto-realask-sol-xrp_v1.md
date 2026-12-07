# PREREG: the real-ask rule on SOL and XRP 15-minute markets, an independent sample (7 Dec 2026, ~03:58 AEST, Claude) - written before any SOL / XRP row is scored

**Owner, 7 Dec:** "do it and let me know because we'll aim to deploy it into pilot at the end of the day." Earlier: "Trading on realistic edge is what i need not fake ones."

## Why
The one result that survived review today: on BTC / ETH, buying the model's side when its chance is 3+ cents above the recorded ask + fee gave 241 trades,
+10.5% a trade on actual settlements (t 1.74). Thin. SOL and XRP were recorded by the old pilot in the same windows and have never been scored with this
model: a sample the model, the rule and the margin have never seen.

## Data
- Books: VPS `data/headstart_paper/decisions_*.jsonl`, SOL and XRP rows with a t0-5 s book, 16 Nov - 4 Dec 2026 (old-rule windows), with the markets'
  ACTUAL settlements (`crypto_oldrule_books_rich_v1.py SOL XRP`).
- Inputs: Binance 1 s and 1-minute candles for SOL and XRP from the bulk daily files, 13 Nov - 5 Dec 2026, through the same panel code as BTC / ETH
  (`crypto_newrule_panel_v1.py` functions, unchanged). The model has two coin-specific inputs: "other coin" head start and 5-minute return - for SOL and
  XRP the other coin is BTC (as it is for ETH); coin flag is_eth = 1 (the non-BTC coin). Sensitivity shown: is_eth = 0.
- Model: S1-base exactly as the walk-forward made it (trained on BTC / ETH only: 2023 - 2024 plus development months before the predicted month, weight
  0.5^(age months/12)); November windows by the November model, December windows by the December model. No SOL / XRP row is ever trained on.

## Rule and reading
- Buy the model's likelier side at the recorded best ask if p_side >= ask + fee + margin; margin 0.03 is the test, 0.02 / 0.04 / 0.05 are shown.
  Return per $1 = win / (ask + fee) - 1 at the actual settlement, fee 0.07 p (1 - p) as assumed everywhere (unverified). Also the $50 and $100 fills.
- REPLICATES: SOL + XRP together at margin 0.03 have >= 100 trades, mean >= +4% a trade and t >= 1.5. FAILS: mean <= 0. Otherwise: UNCLEAR.
- Also shown: four coins together (BTC, ETH, SOL, XRP) at margin 0.03 with its t, and by coin and by week.
- If REPLICATES: SOL and XRP are added to the dry-run book and its order path (dry run; real orders only by the owner's switch).
  If FAILS: the pilot rule stays BTC / ETH only and the size of the BTC / ETH result is read down (it would then be one sample of two).

## Expected, written first
- Weaker than BTC / ETH because the model never trained on these coins: +2 to +6% a trade at margin 0.03, more trades (thinner books, wider asks).
  REPLICATES about 35%, UNCLEAR about 40%, FAILS about 25%.

## RESULT (7 Dec 2026, ~04:03 AEST): REPLICATES - SOL + XRP 259 trades, 58.7% won at ask 0.508, +11.8% a trade (t 2.00)
Scripts `crypto_fetch_bulk_coin_v1.py`, `crypto_oldrule_books_rich_v1.py OUT SOL XRP`, `crypto_realask_solxrp_v1.py`. 3,482 SOL / XRP windows with inputs
and a book (1,741 each). The rebuilt models give the walk-forward's own BTC / ETH chances exactly (difference 0.0), so these are the same models.
- Margin 0.03 (the test): 259 trades (14.3 a day), +11.8% (t 2.00). Bar was >= 100 trades, >= +4%, t >= 1.5: REPLICATES.
- In order by margin this time: 0.02 +9.6% (410, t 2.1); 0.03 +11.8%; 0.04 +16.7% (155, t 2.2); 0.05 +20.2% (85, t 2.0). By model-minus-ask bucket:
  <= -3c -9.5%; -3..0 -5.1%; 0..2c -3.9%; 2..4c +5.2%; > 4c +16.7%.
- Uneven: SOL +20.6% (126, t 2.5), XRP +3.3% (133, t 0.4); weeks +3.4% / +29.0% / +3.1%. Coin flag 0 instead of 1: +13.5% (250), so the flag is not it.
- THIN: median $6 at the best ask. Filling $50 through the book +6.1% (t 1.1); $100 +2.0% (t 0.4). On SOL / XRP this is a small-stake edge only.
- Four coins together, margin 0.03: 500 trades (27.6 a day), 58.6% at 0.510, +11.2% a trade (t 2.65). Counting each window once (coins in one window
  move together): 381 windows, +7.7% (t 1.62). Margins 0.02 / 0.04 / 0.05: +6.3% / +12.1% / +20.2%.
- Against what was written first (+2 to +6%, replicate chance 35%): better than expected.
- Honest size of it now: two samples agree; plain t 2.65, by-window t 1.62; 18 days; old-rule windows; fee assumed. Likely real and likely smaller
  than +11%: a fair working number is +4 to +8% a trade at stakes of $5 - $30, less above that.
- Done as written: SOL and XRP added to the dry-run book and its order path (v1.5, dry run). Live inputs for all four coins checked against the tested
  inputs (`newrule_feats_parity_v2.py`: 476 windows, every input within 1e-6, model chance identical).
- Next: the forward read on new-rule windows now covers four coins (same rule, same dates: interim >= 14 Dec 11:00 AEST, decision >= 21 Dec).
