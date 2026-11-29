# Copy model v1: a bot that learns the owner's calls (27 Nov 2026, late)
Scripts: `owner_copy_model_v1.py` (features `owner_copy_model_v1_features.csv`), `owner_copy_model_v1_price.py`. Laptop only. Not pre-registered
(first look; the SPX desk is the pre-registered test).
- 120 Replay Desk calls (59 Buy / 22 Hold / 39 Sell); 64 inputs (10 per timeframe x 6 + gap + time of day) from the clean SPY file.
- Agreement with his call on calls it was not trained on (leave-one-out): Buy / Hold / Sell 53-56% (always-Buy baseline 49%);
  Buy vs Sell only 69-70% (baseline 60%). Hold is the hard part.
- What it learned (strongest inputs): long LOWER wicks on 1h / 5m / 15m -> Buy (buyers rejecting lows); daily NEW0 长线 very high (> 92)
  -> Sell unless 1m is still strong; 15m 中线 > 88 with no lower wick -> Sell; rising 4h middle line -> Buy, rising daily middle line -> Sell.
- On real options (74 priced calls, his holding times): owner +2.2% a trade (4h/D part +12.1%, 60 min +11.2%); copy bot -3.2%
  (4h/D part +1.3%, 60 min -3.6%); agrees with him on 52 of 74. The calls where they differ are where his money is.
