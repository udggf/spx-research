# Multi-year strike-level GEX: SPY 2022-26 and SPX 2023-26 (plan fixed before the data arrived)

Filed 2026-11-26 22:20 AEST (clock-read ~12:15 UTC). The paid pull had started (friend's Databento account; owner: "Yes, full plan,
cap US$110", friend agreed) but no result had been computed. Research, not advice.

## Context (results already known)
- **One year of SPY strike-level GEX, Nov 2025 - Oct 2026** (`PREREG_2026-11-26_spy-gex-intraday_v1.md`):
  - direction, next 60 min: AUC 0.549 for the 4-input model in the read half (May - Oct 2026);
  - negative GEX: moves x1.4-1.5.
- **Ten years of daily SPX GEX** (`PREREG_2026-11-26_gex-10yr-daily_v1.md`): direction 0.50; movement x2-4.
- **Option prices already include the bigger moves** (`PREREG_2026-11-26_gex-0dte-straddle_v1.md`, FAIL).

## Data (fixed)
**SPY:**
- Open interest (OPRA `statistics`, published before 09:30):
  - Sep 2022 - Oct 2025: friend's pull, `~/mm/gex/friend_oi`;
  - Nov 2025 - Oct 2026: `~/mm/gex/oi`.
- Band: expiring within 7 days, strikes within 5% of the 09:30 open.
- Option prices:
  - to Oct 2025: the owner's 1-minute TRADE bars (`~/mm/in/hf_spy_options`; last trade carried forward up to 15 minutes; close
    known at the bar's end);
  - from Nov 2025: quote mids, as before.
  - The quality check (`gex_trade_vs_quote_check_v1.py`, 41 days in Nov - Dec 2025) found trade-based and quote-based GEX agree:
    correlation 0.989, same sign 98.9%, same flip.
- SPY price: the lockbox build minute bars (to Oct 2025), then the owner's SPY quotes.

**SPX / SPXW:**
- Quotes (cbbo-1m, 09:25 - 16:05 ET) + open interest, Apr 2023 - Oct 2026, `~/mm/gex/friend_spx`.
- Band: within 7 days, strikes within 5% of SPY open x 10.05, 5-point grid; SPX AM monthlies included.
- The SPX level at each decision is taken from put-call parity at the strike nearest the money (median over the 3 nearest strikes).
- Moves are measured on SPY minute bars, the traded proxy.

**Method:** the same as `spy_gex_intraday_v1.py` (Black-Scholes implied volatility from the price, dealer sign calls + / puts -,
GEX = sum of gamma x OI x 100 x S^2 x 1%). Decisions every 5 min, 10:00 - 15:00 ET; full days only.
- Inputs: GEXN (GEX / the median |GEX| of the previous 20 days), FLIP, PIN, SxM.
- Targets: SPY up or down over 15 min, 60 min and to 15:55.
- VIX: previous close.

## Periods
- **SPY:**
  - fit: Sep 2022 - Aug 2023;
  - clean read: Sep 2023 - Aug 2024 (R1) and Sep 2024 - Oct 2025 (R2);
  - Nov 2025 - Oct 2026 (R3) was looked at before, so it is reported but not part of the verdict.
- **SPX:**
  - fit: Apr 2023 - Mar 2024;
  - read: Apr 2024 - Oct 2025 (clean);
  - Nov 2025 - Oct 2026 (also clean for SPX, never looked at) is a second read.

## Verdicts (fixed)
**Direction (the owner's 0.60 bar), for SPY and for SPX separately, the 4-input logistic fitted on the fit period:**
- **PASS** needs ALL of:
  - pooled clean-read AUC >= 0.60 for at least one of 15 min / 60 min / to 15:55;
  - its day-bootstrap 95% interval above 0.50;
  - AUC > 0.50 in each clean read period.
- GEXN alone and the hedging rule SxM are reported beside it.

**Movement:** the mean |60-min move| on GEX < 0 / GEX > 0 decisions, within VIX terciles (cut per period).
- It **holds** if the ratio is >= 1.10 in every tercile with >= 200 negative-GEX decisions, in every read period.
- Periods or terciles below 200 negative decisions are reported n/a.
- Already known: the bigger moves are priced into same-day options, so a hold here is a size / risk use, not a money source.

**SPY vs SPX:** the correlation of GEXN and the sign agreement at the same decisions (overlap Apr 2023 - Oct 2026), reported.

## What follows
- Direction PASS: a money test (owner's decision), plus the forward moomoo recorder read.
- Direction FAIL: GEX direction is closed for good. Strike-level GEX stays only as a movement / size input on the forward recorder.

## Addendum, 27 Nov 2026 ~08:40 AEST: two free extras (filed before any multi-year result was computed)
Owner agreed on 26 Nov to add these. They are **reported beside the verdicts and change neither of them.**

**E1, macro days.**
- Calendar `~/mm/gex/cal/macro_2021_2026.json`:
  - CPI and jobs report from the BLS archive pages, 08:30 ET;
  - FOMC statement days from the Fed calendar page, 14:00 ET; notation votes excluded.
- A decision is a "macro day" decision if its date is in the calendar.
- Reported per instrument, read periods pooled, macro days vs other days:
  - the movement ratio (GEX < 0 / GEX > 0, mean |60-min move|);
  - the 4-input model's 60-min AUC.

**E2, SPY 0DTE volume so far.**
- Fit, R1 and R2 only; the trade bars end in Oct 2025.
- VOL0 at decision T = SPY 0DTE option contracts traded from 09:30 up to T (bars finished by T), divided by the median of that
  same number at the same minute over the previous 20 trading days.
- Reported:
  - the 60-min / 15-min / to-15:55 AUC of a 5-input logistic (the 4 inputs + log VOL0), fitted on the fit period, beside the
    4-input model on R1+R2;
  - within GEX < 0 and within GEX > 0 separately: mean |60-min move| in the top third vs the bottom third of VOL0 (thirds cut on
    the fit period).

## Data note, 27 Nov 2026 ~09:10 AEST (before any result)
**What the data showed:**
- Before Apr 2023, OPRA open interest in the friend's pull is one record per contract per day, stamped 09:31 ET.
- From Apr 2023 the records are stamped 06:30 ET.
- Coverage is complete in both: open interest exists for 98-100% of the contracts asked.

**Rule:** a contract takes its last record published before 09:30. If it has none, it takes its first record before the first
decision (10:00). Open interest is a once-a-day number, so this does not look ahead.
