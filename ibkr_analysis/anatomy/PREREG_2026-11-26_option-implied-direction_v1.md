# Route 4: do same-day SPY option quotes tell which way SPY moves next? (pre-registered measurement)

Filed 2026-11-26 14:25 AEST (clock-read: 04:24 UTC), BEFORE any result. Owner, 26 Nov 2026: "Keep trying" (direction research).
Research, not advice. Never tried before: every earlier direction input came from SPY prices, levels, candles, volume or
option TRADE volume (L3F flow). This uses the option QUOTES (where options price SPY, implied volatility and skew).

## Data and honesty note
The owner's SPY chain, OPRA cbbo-1m, on train2 `~/mm/in/owner_spy_chain_20251103_20261030` (249 full days, 3 Nov 2025 - 29 Oct 2026),
and SPY 1-second best bid / offer (EQUS.MINI bbo-1s) for the same days. **Not a fresh sample:** the old 0DTE bot priced options on
these quotes, and SPY minute prices for Nov 2025 - Jul 2026 were opened on 24 Nov 2026 (playbooks B / E). These quotes have never
been used as DIRECTION inputs. Only contracts expiring the same day (0DTE) are used. Early-close days are dropped.

## Inputs at minute T (5, fixed; option quote = best bid / ask at T:00, SPY mid at T:00, each option quote carried forward at most 5 min)
- **FWD**: option-implied SPY price minus SPY mid, bp. For each same-day strike within 1% of the SPY mid that has a two-sided call and put
  quote, K + call mid - put mid; the median over strikes.
- **IVCH**: 15-minute change of the at-the-money straddle in implied-volatility units: straddle mid / (SPY mid x sqrt(minutes to 16:00)),
  nearest strike, now minus 15 minutes ago (log ratio).
- **RR**: skew level: (put mid at the strike nearest SPY - E) minus (call mid at the strike nearest SPY + E), divided by the straddle,
  E = half the ATM straddle (about half the expected move left).
- **RRCH**: 15-minute change of RR.
- **MOM**: SPY mid 15-minute return (control: the price-only input everything else must beat).

## Decisions, targets, guard
Every 5th minute from 10:00 to 15:00 New York. To avoid quote-bounce artefacts the outcome starts ONE MINUTE LATER: sign of
SPY mid(T+1+h) / mid(T+1) - 1 for h = 5, 15, 60 min and to 15:55. Zero moves are dropped for that horizon.

## Split and reading (fixed)
Fit half: 3 Nov 2025 - 30 Apr 2026. Read half: 1 May - 29 Oct 2026. Logistic regression (C = 0.1) on the 5 inputs, standardised
with fit-half means; each input alone also reported with its sign fixed on the fit half.
**PASS** per horizon only if, on the read half: AUC >= 0.60, a day-block bootstrap 95% interval above 0.50, and at least 5 of the
6 read months above 0.50 (owner's bar). Also reported: model minus MOM-alone AUC (does the option information add anything).
Tries counted: this is 1 test, 4 horizons.

---

## RESULT (26 Nov 2026 14:27 AEST, clock-read 04:27 UTC; train2 `~/mm/route4`, `option_implied_direction_v1.py` -> `optB_out_v1\option_implied_direction_v1.json`): NO HORIZON PASSES
247 days (2 early closes dropped), 15,067 decisions; fit 121 days, read 126 days (May - Oct 2026).
| Next | Read AUC [95%] | Read months > 0.5 | Best input alone (read) | Top 5% of up-calls | Bottom 5% |
|---|---|---|---|---|---|
| 5 min | 0.509 [0.496, 0.522] | 4 / 6 | 15-min skew change 0.514 | up 55.5%, +1.0 bp | up 47.4%, -0.8 bp |
| 15 min | 0.504 [0.488, 0.520] | 3 / 6 | skew 0.503 | 50.7% | 52.5% |
| 60 min | 0.538 [0.514, 0.564] | 4 / 6 | skew 0.525, implied price 0.524 | up 60.8%, +1.3 bp | up 44.4%, -0.9 bp |
| to 15:55 | 0.541 [0.512, 0.569] | **6 / 6** | **skew 0.532** (fit half 0.534) | up 57.3%, +0.4 bp | up 42.4%, -4.1 bp |
- The one steady piece: **skew level** (puts dear against calls at about half the expected move left) -> SPY more often UP later in the
  day; 0.534 in the fit half, 0.532 in the read half, every read month above 0.50 to the close. Same contrarian direction as the
  session put/call volume found steady on 2016-2025 (0.542 / 0.548 / 0.513). The 15-min price move alone adds nothing (0.504).
- Implied volatility changes and the option-implied price add nothing at 5-15 min (0.49-0.51).
**Reading.** Option quotes carry the same small contrarian lean the option volume does (about 0.53-0.54), not the 0.60 the owner's
bar needs. Closed as a test; the skew level is worth a place on the lean list (steady in both halves), not alone.
