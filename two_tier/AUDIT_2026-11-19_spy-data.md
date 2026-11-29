# SPY data audit (19 Nov 2026, script: scratchpad verify_spy.py; results below)

1. **Dividends: SPY 1-minute bars are NOT dividend-adjusted (confirmed).** On the 24 ex-dividend days 2018-2023 the
   opening gap averages -43.1 bp against an expected -41.8 bp (minus the dividend); other days +3.1 bp. Fix: add the
   dividend back for any return that spans an ex-date (`market_data/hf_gemini/batch3/spy_dividends.csv`, 2018-2023;
   2016-2017 amounts missing). Re-runs: expiry-overnight test changed (false t -2.7 -> -0.3, still FAIL); 60/40 E2/E3 and
   the 8 direction signals unchanged in verdict and almost unchanged in size; intraday and option-price tests unaffected.
2. **No splits:** the largest opening gaps are March 2020 (7-11%), not split-sized.
3. **Second SPY file** (`market_data/hf_spy_stock_1m_pre20251103.parquet`): identical closes on all 2,012 days (same
   source, so it shares the dividend issue; not an independent check of prices). 1,993 full sessions, 19 short days.
4. **Minute alignment:** the `spot` column in the option files equals the SPY close of the SAME minute stamp exactly
   (100% within 2c; one minute off gives 12-14%). So option bar m and SPY bar m line up, and the convention "price at
   HH:MM = close of the bar stamped HH:MM-1" is applied the same way to both.
TLT (60/40 bond leg) is also unadjusted (monthly dividends about 0.2-0.3%); small effect, the forward record adds them back.
