# friend2_spx: SPX / SPXW 1-minute quotes + open interest (second friend's Databento account)

- **Source:** Databento `OPRA.PILLAR`. Bought 27-28 Nov 2026 (finished 02:46 AEST 28 Nov / 16:46 UTC 27 Nov) on the owner's
  SECOND friend's account. Key file `~/.databento_key_friend2` is read only by `friend2_db_key_v1.py` and never printed.
- **Approval:** the owner said "Approbal granted" in session c51d1380, 27 Nov 2026 ~22:25 AEST, on a free estimate of about
  US$15 (exact dry run: US$12.63 + US$2.28 = US$14.91). The hard cap was US$18; the script refuses any cap above US$30.
- **Cost:** **US$15.1087** in total, from ledger `~/mm/gex/friend2_spend.json` (948 requests, of which 4 were retries after network
  errors, each charged again). Every paid piece has its saved file; there are no partial files.
- **Script:** `~/mm/gex/friend2_spx_pull_v1.py`, run through `friend2_spx_run.sh`. It is a copy of `friend_spx_pull_v1.py` with its own
  key, ledger and cap. Logs: `pull.log`, `run_recent.out`, `run_2022.out`, `dry.log` / `dry.out` (free cost checks).
- **Days (250):**
  - 2022-05-02 .. 2023-03-31 (231 days): the 2022 bear market. It joins `../friend_spx` (2023-04-03 .. 2026-10-29).
  - 2026-10-30 .. 2026-11-25 (19 days): brings `friend_spx` up to date.

## Band (same as friend_spx)
- Contracts: SPXW expiring within 7 calendar days, every weekday expiry, plus SPX AM monthlies on the third Friday.
- Strikes: 5-point grid within +-5% of the SPX level estimated as the SPY 09:30 open x 10.05 (column `spx_est_open`).
- A symbol that does not exist returns nothing and costs nothing.
- SPY 09:30 opens:
  - to 2025-10-31: lockbox base `B_open` at minute 570;
  - 2026-10-30 onward: moomoo 1-minute SPY, the bar stamped `09:31:00` (moomoo stamps the bar END).
- Holidays assumed beyond the last known trading day: only 2026-11-26.
- Note: Thursday SPXW expiries began in May 2022, and Tuesday expiries in April 2022.

## Files: one pair per day
**`<date>.cbbo.parquet`:** consolidated best bid / offer, 1-minute (`cbbo-1m`), 09:25-16:05 ET request window.
- Columns: `ts_recv` (UTC), `symbol` (OCC raw symbol, e.g. `SPXW  220615C04000000`), `bid_px_00`, `ask_px_00`, `bid_sz_00`, `ask_sz_00`,
  `spx_est_open`.
- `ts_recv` is the as-of minute. The first record of a day is 09:31 ET.

**`<date>.stats.parquet`:** Databento `statistics` for the same symbols over the whole day.
- Rows with `stat_type == 9` are open interest; `quantity` is the contract count.
- Columns include `ts_recv`, `ts_event`, `price`, `quantity`, `stat_type`, `symbol`, `spx_est_open`.
- Time stamp of open interest: in 2022 to Mar 2023 it is one record per contract stamped 09:31 ET; from Apr 2023 it is stamped 06:30 ET.
  `gex_multiyear_v1.oi_before_open` handles both: the last record before 09:30, else the first record before 10:00.

## Known issue in the older set (not in this folder)
In `../friend_spx`, 4 days (2026-10-09, 10-21, 10-22, 10-27) used SPY opens about $11.5 too high from `../oi`. Their strike band
sits about 1.5% high (-3.5% .. +6.5%). Near-the-money strikes are fully covered.

Size about 0.5 GB. One day this goes back to the laptop with the rest of `~/mm/gex` (owner, 26 Nov 2026).
