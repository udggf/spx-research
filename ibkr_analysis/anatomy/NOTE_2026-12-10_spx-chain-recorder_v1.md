# NOTE: daily SPX option chain recorder with open interest (v1)

Written 10 Dec 2026 (Brisbane). Owner approval 10 Dec 2026: "All approved", then "Moomoo has option chain as weell".
Read-only moomoo quotes (OpenD quote context at 127.0.0.1:11111), no orders, no trade context.

## What it records
- Script: `~/mm/gex_live/spx_chain_oi_recorder_v1.py` on train2 (local copy `D:\0dte\gex_live\spx_chain_oi_recorder_v1.py`),
  the SPX twin of `chain_oi_recorder_v1.py` (SPY), which is unchanged.
- Once a day at 09:40 New York (gives up after 11:00 NY): every option moomoo lists under `US..SPX` expiring within 60 calendar days,
  strikes within 15% of the index level, with open interest (previous night's settlement), IV, delta, gamma, bid, ask.
- File: `~/mm/gex_live/rec/chainoi_spx/<date>_SPX_chain.csv`, columns
  `recv_ny, spx, code, root, settle, expiry, type, strike, oi, iv, delta, gamma, bid, ask`.
  Same as the SPY file plus `root` (SPX = monthly AM, SPXW = weekly/daily PM, SPXO = AM series on VIX-settlement Wednesdays, taken from
  the option code; moomoo's own `index_option_type` field is "N/A" for every SPX contract) and `settle` (AM / PM, moomoo's settlement mode).
- Spot: moomoo refuses quotes on the index itself (`US..SPX` snapshot, history bars and subscription all return "US stock indices are
  not supported"; `US..INX` unknown). The `spx` column is therefore the put-call parity level on the nearest PM expiry: median of
  K + mid(call) - mid(put) over the 5 strikes (both sides quoted) with the smallest |mid(call) - mid(put)|. Options are snapshotted
  within 17% of 10 x SPY first, then kept within 15% of the parity level. For the same-day expiry this is the index level to within cents
  of discounting; it is a derived level, not an exchange print.
- Load: 3 chain calls (25-day windows, 5 tries 10 s apart), then about 35 snapshots of 400 codes, 1 s apart (about 35 a minute, under
  moomoo's 60 per 30 s even with the SPY recorder's 15 at the same time), 3 tries per batch.

## Size
At SPX 7,211 on 10 Dec 2026: 16,796 contracts listed within 60 days, 13,164 within +-15% (30 expiry dates), under the ~15,000 the owner
set as the point to narrow the range. Kept at +-15% / 60 days as asked. (For reference: +-10% gives about 10,800, +-15% / 45 days about
12,200.)

## Test (10 Dec 2026 08:09-08:10 UTC = 03:09 NY, outside the schedule, overnight session quotes; `--now`, test folder only)
- `--now` wrote `~/mm/gex_live/rec/chainoi_spx_test/2026-12-10_SPX_chain.csv` (the real folder was not touched).
- 13,164 options, 30 expiries, strikes 6,130-8,290, run time 72 s; 13,850 snapshotted of 13,850 asked, no retries.
- Roots: SPXW 10,896 (PM), SPX 1,542 (AM), SPXO 726 (AM, 16 Dec and 20 Jan).
- SPX by parity on the 10 Dec expiry: 7,211.30; the K + C - P values at strikes 7,150-7,300 all fell within 7,210.95-7,211.35.
- IV = 0 on 2,400 rows (18.2%): 2,372 calls, 28 puts, 99% of them strikes below spot (deep in-the-money calls); delta and gamma are
  also 0 on those rows. 1,080 of them have open interest > 0, 6.8% of all open interest in the file. (SPY file of 9 Dec: 4.9% of rows.)
  A gamma measure built on this file must reprice those rows itself rather than take moomoo's gamma.
- Open interest > 0 on 79.3% of rows, bid > 0 on 98.5%.
- Sample rows:
```
recv_ny,spx,code,root,settle,expiry,type,strike,oi,iv,delta,gamma,bid,ask
2026-12-10 03:09:36,7211.3,US.SPXW261210P6150000,SPXW,PM,2026-12-10,PUT,6150.0,239,90.673,-1.903e-06,3.5e-08,0.0,0.05
2026-12-10 03:09:36,7211.3,US.SPXO261216C6540000,SPXO,AM,2026-12-16,CALL,6540.0,0,0.0,0.0,0.0,666.4,690.4
2026-12-10 03:09:36,7211.3,US.SPXW261218C8075000,SPXW,PM,2026-12-18,CALL,8075.0,253,24.932,0.003017378,3.3176e-05,0.15,0.35
2026-12-10 03:09:36,7211.3,US.SPXW261221C7625000,SPXW,PM,2026-12-21,CALL,7625.0,996,13.627,0.024701122,0.000329051,1.5,1.75
2026-12-10 03:09:36,7211.3,US.SPXW261224P6790000,SPXW,PM,2026-12-24,PUT,6790.0,166,28.31,-0.107512083,0.000451093,21.7,22.2
```

## Schedule
Crontab on train2 (backed up first to `~/crontab_backup_20261210.txt`), one line added after the SPY chain recorder's, nothing else changed:
```
0 13 * * 1-5 cd $HOME/mm/gex_live && $HOME/mm/venv/bin/python -I -W ignore spx_chain_oi_recorder_v1.py --day >> spx_chain_oi_recorder_stdout.log 2>&1
```
First scheduled run: 13:00 UTC 10 Dec 2026 (08:00 NY), storing the 10 Dec session at 09:40 NY. Log: `~/mm/gex_live/spx_chain_oi_recorder.log`.

## Correction
The earlier statement "SPX index options are not on moomoo" (`PREREG_2026-12-09_forward-gamma-gate-record_v3.md`, "Addition"; relied on by
`PREREG_2026-12-10_own-dealer-gamma-state_v1.md`) was wrong; both files carry a dated erratum line, no rule changed.
