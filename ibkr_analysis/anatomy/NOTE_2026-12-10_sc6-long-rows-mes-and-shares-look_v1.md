# NOTE: sc6 60-minute long rows traded as MES futures and SPY shares, a LOOK on already-seen years (v1)

Written 10 Dec 2026 before any number of this look exists. Owner: "I dont mind multihour but need win". The options look
(`NOTE_2026-12-10_sc6-long-rows-option-price-look_v1.md`) lost 2-6% a trade; MES futures and SPY shares cost far less per trade, so this
asks whether the sc6 long lean survives realistic costs there. **A look, not a test:** 2017, 2019, 2022 were already read by sc6, sc7 and
the option look. If positive, the clean confirmation is a forward paper record (and, only if the owner says so, a 2021 read).
US$0; no new data; 2021, 2024, 2025 and anything from 20 Nov 2025 on stay closed. Research only: the workbench's v1 release trades SPY
options only (CLAUDE.md); any futures or shares trading would be a separate owner decision.

## Rows and trades (same as the option look)
- sc6 forms A and B, H = 60, all days: the long rows on the judged years from sc6's own train-only fit; count check A 7,796, B 7,423
  before any price is read (stop if different).
- **One at a time:** the first long row of the day enters; exit 60 minutes later; the next long row at or after the exit may enter.
  All judged days (no same-day-expiry restriction). Also shown: every long row (overlapping), mean only.
- **Baseline:** the same one-at-a-time rule on every decision row (always long), same costs.

## Prices and costs (fixed now)
- **SPY shares:** entry at sc6's clock close at T, exit at the close at T + 60 (the prices sc6's R_60 uses). Cost per round trip:
  one cent of spread ($0.01 per share in total, half each side) plus $0.005 per share commission each way = $0.02 per share, as bp of
  the entry price. Net bp = R_60 - cost.
- **MES futures:** ES 1-minute closes from `~/mm/in/es/es_futures_1m_pre20251103.parquet` (front contract as in fs2's `load_es`) at the
  same clock times; return in bp. Cost per round trip: one tick of slippage in total (0.25 index points) plus $0.62 commission per side
  ($5 per point, so $1.24 = 0.248 points); cost in bp = (0.25 + 0.248) / entry price x 10,000. Dollar result per trade on 1 MES contract
  = (points moved - 0.498) x $5. A row with no ES price within 10 minutes of either time is dropped and counted.
- Roll days and half days as in sc6 (half days are not decision days).

## Readout and words
- Per instrument x form: trades, days, mean net bp per trade, day-clustered t and 95% range, win %, median, by year; the same for the
  baseline; long minus baseline with se. For MES also: mean $ per trade on 1 contract, trades per year, $ per year on 1 contract, worst
  day, worst 20-trade run.
- **POSITIVE:** the 95% range of mean net bp per trade wholly above 0. **NEGATIVE:** wholly below 0. **UNCLEAR:** otherwise.
- **Decision fixed now:** if form A on MES is POSITIVE, the next step is a pre-registered forward paper record of this rule on MES,
  written and rehearsed before any live day, and the 2021 read offered to the owner. If not, the sc6 lean is too small to trade even at
  futures costs, and that is said plainly.
