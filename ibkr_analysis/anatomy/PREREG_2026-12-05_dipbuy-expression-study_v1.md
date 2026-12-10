# Dip-buy calls v2.0: which option, which exit, and does the option's price matter? (Qwen designs 1-3; owner "sure", 5 Dec 2026; written before any number is computed)

Dip-buy v2.0 itself stays frozen and on paper; this is a study of how the SAME entries are best expressed. Results are candidates for the toolkit's final reserved-year test, not changes to v2.0.

## Entries
The v2.0 entries (triggers A fear / B deep / C ordinary, one position at a time, the tracker's own `signals()` and order of triggers) whose entry and every exit fall between 10 Jan 2022 and 19 Nov 2025 (the SPY option file `hf_spy_options` covers 2022-2025 with expiries up to about 44 days; 2021 and later dates stay closed). Prices: the last option trade between 15:45 and 16:00 of the day (else that day's last trade, counted); cost 3 cents a contract round trip, as in the option-money test. Entry at the signal day's close.

## Design 1: the same entries, five options, each held 10 trading days
ATM (strike nearest the close) 21+ days; in the money (0.97 x close) 21+ days; out of the money (1.03 x close) 21+ days; ATM 7+ days; ATM 35+ days. Plus v2.0's own contract and own exit as the reference. Reported: mean and median return as % of premium, by trigger, and leave-one-cluster-out (2022 H1, 2022 H2, 2023, 2024, 2025).

## Design 2: does the call's price at entry sort good trades from bad?
At entry: A = the ATM 21-day call's implied volatility minus a HAR forecast of SPY volatility (daily, weekly, monthly realised; fitted only on earlier days); B = skew = implied vol of the 0.97 x put minus that of the 1.03 x call. Entries split in halves (too few for thirds) on A and on B; ATM 21-day call, 10-day hold.

## Design 3: exits on the ATM 21-day call
Fixed 10 days; fixed 20 days; +100% target (else 20 days); give back 40% from the peak close (else 20 days); implied vol up 5 points from entry (else 20 days); VIX below 20 or 2-day RSI above 70 (else 20 days). Reported: mean return, median, log growth per trade at 15% of the account, worst trade.

## Reading (fixed now)
- A choice is a candidate only if it beats the reference by at least 3% of premium per trade AND wins in at least 4 of the 5 clusters left out one at a time.
- The sample is small (expected 30-60 trades) and in-sample for v2.0's design years: nothing here is a pass; the reserved-year toolkit test decides.
- Expected: higher-delta and longer options steadier; exits mostly noise.

## Amendment 1 (5 Dec 2026; after a first run showed counting errors, before reading its results as findings)
- A 21-day call expires after about 15 trading days, so "20 days" and "else 20 days" rules fell after expiry and those trades were silently dropped (the +100% target then counted only its winners). Now every hold is capped at the option's expiry, and on or after expiry the option is valued at what it is worth exercised at that day's SPY close. The 7-day call's "10-day hold" is therefore held to expiry.

## RESULT (5 Dec 2026): 33 v2.0 entries 2022-Aug 2025 (A 10, B 4, C 19); 23% of prices are the day's last trade before 15:45
- **Reference (v2.0's own contract and exit): +35% of premium a trade** (median +45%).
- Design 1 (10-day hold, capped at expiry): ATM 21-day +24%; in the money +12%; out of the money +46% (median +1%: a few big winners); **ATM 7-day held to expiry +57%** (beats the reference by +11 to +25 points in all 5 leave-one-out samples); ATM 35-day +22%.
- Design 3 (ATM 21-day call): 10 days +24%; **held to expiry (about 15 days) +62%** (beats the reference by +13 to +35 points, 5 of 5); +100% target +45%; 40% give-back +21%; **implied vol up 5 points +51%** (5 of 5); VIX < 20 / RSI > 70 +17%.
- Design 2 (halves, ATM 21-day, 10 days): call priced BELOW the volatility forecast +53% vs above -11% (15 / 14 trades); skew below median +41% vs above +6%.
- **Reading:** holding longer won, but 2023-2025 was a strong rising market, so "hold longer" may simply be the market's drift; 33 trades, in-sample for v2.0's design years. Candidates for the reserved-year toolkit test, not changes: hold the call to expiry; buy only when the call is priced below the volatility forecast. Neither is adopted without the owner's go.
