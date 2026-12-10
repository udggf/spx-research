# Owner paste, 7 Dec 2026 (~00:10 AEST): Gemini review in Chinese, "intraday panic selling: overshoot, reversal and liquidity-provision premium, 2005-2026"

Summary in English: conditional short-horizon reversal exists (high-volume, no-news drift bursts; ETF no-news jumps; positive dealer gamma), unconditional reversal
and overnight drift have shrunk 50-100% since 2010-2020; SPY / ES costs (0.14-0.45 bp) leave room for 8-17 bp conditional reversals, while SPX 0DTE half-spreads
(~2.2 bp of the index; "Vilkov 2026 correction") make market-order option strategies net-negative; index late-day momentum (15:30-16:00) then reversal over 1-3 days;
cited decay of the ES overnight 2-3 AM drift (Boyarchenko et al.), of end-of-day stock reversal (Vidovich 2026 pre-registered), of 5-day reversal (van der Beck et
al. 2026). Ranked signals for SPY / SPX, all to be executed in SPY / ES rather than options: (1) high-volume no-news negative drift-burst reversal with a positive
gamma gate, 15-60 min; (2) positive-gamma intraday mean reversion (negative gamma = stop); (3) high-VIX / big-down day: buy 15:55-16:00, hold to the next open;
(4) 0DTE dealer delta unwind 15:30-16:00; (5) two-day weak opening order flow -> buy 15:59, sell next 09:31. Lists unsupported claims (JPM 0DTE crash scenario,
NYSE TICK +-1000, VIX9D intraday rule, retail 0DTE backtests, VPIN).

Claim status (Claude, 7 Dec 2026):
- Agrees with our record: same-day option costs exceed intraday edges (cycle 24 stress bounce +3 to +12 cents on SPY, 15-60 min, under the option cost; v2 +18 cents;
  early-morning and release-day option tests negative). Its own advice is to trade these in SPY / ES, not options; the owner trades options only, and at $5k
  in SPY shares a few cents a trade cannot reach the $50k goal.
- Signal 3, CHECKED (information, after tonight's FAIL; `lso_vix_info_v1.py`): of the 66 late-selloff days, VIX >= 25 (37): close -> next open -24.3 bp, next close
  -6.5; VIX/VIX3M >= 1 (26): -25.7 bp to the open, +7.6 to the next close; VIX < 25 (29): +1.0 to the open, +23.8 to the next close. The high-fear filter makes the
  overnight WORSE on our data, the opposite of the claim. Closed.
- Signals 1, 2, 4, 5: NOT TESTABLE as stated (no news feed, no dealer gamma / Cboe positions, no long order-flow history); the nearest tests (cycle 24, R4 option flow,
  GEX direction) were under cost or failed. Every cited 2026 work (Vilkov correction, Vidovich, Amaya et al. 2026, van der Beck et al.) is UNVERIFIED here.
