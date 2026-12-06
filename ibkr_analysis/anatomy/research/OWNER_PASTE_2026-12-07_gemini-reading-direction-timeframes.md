# Owner paste, 7 Dec 2026 (~00:00 AEST): Gemini, "reading SPY direction across 1m / 5m / 15m / daily"

Summary: give each timeframe one job (daily = regime and levels; 15m / 30m = direction only at bar closes; 5m = VWAP stop and volume; 1m = limit execution only);
three frameworks: (A) the "Noise Area" intraday momentum model (Zarattini, Aziz & Barbon 2024/25: 14-day average move from the open to each half hour as bands;
trade 30-minute closes outside the band; VWAP trailing stop; claimed 19.6% a year, Sharpe 1.33, 2007-2024, SPY shares); (B) Internal Bar Strength (IBS < 0.2)
above the 200-day average -> next 1-2 days up (claimed 61-70% wins, +0.35% next day); (C) NYSE internals ($TICK, $ADD) to filter fakeouts. Practical rules: skip
11:30-14:00, avoid dip-buying while 5m ATR rises, trade shares / MES not short-dated options while learning.

Claim status (Claude, 7 Dec 2026):
- (A) Noise Area: our frozen v2 (N6, "continuation at the band edge") is the same family; measured +18 cents a trade before cost on SPY 2022 - Nov 2025 walk-forward,
  about break-even as same-day options (cost wall 4-5 bp). As SPY shares it may well pay (the paper's claim is plausible), but the owner trades options only.
  The paper's numbers are UNVERIFIED here.
- (B) IBS: CHECKED tonight (`ibs_info_v1.py`, scoreboard data, outcome = +-0.5 ATR bounce first within 2 sessions): IBS < 0.2 above SMA200 -> 52.2% vs base 46.6%
  (232 SPY days 2010-17), 51.4% vs 49.8% (216, 2018-25); across 8 funds 47-54%. Adding RSI(2) < 10: 57.9% (57) then 50.0% (48). The claimed 61-70% is NOT seen on
  our outcome; the effect is small and faded after 2017. The parts that hold are already in setup 1 / F1 (multi-day dips + gap / fear).
- (C) $TICK / $ADD: NOT TESTABLE (intraday NYSE internals not held).
- "Timeframe roles", "skip midday", "shares not options while learning": advice, consistent with our findings (same-day options cost more than intraday edges).
