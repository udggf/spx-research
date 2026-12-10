# Migration plan: train2 to a new research machine (9 Dec 2026, 22:44 AEST, Claude; owner: "I want a plan for migration on train 2, identify storage must need for migrated")

Plan only. Nothing is copied, created or stopped until the owner says so. The target machine is not chosen yet (Azure 30-day credit steps are ready;
the owner said "Dont set it yet").

## 1. What train2 is today (read 9 Dec, 22:00-22:44 AEST)
- Google Cloud e2-standard-8, australia-southeast1-a: 8 vCPU (Xeon 2.2 GHz), 31 GB memory, no GPU, Ubuntu 24.04.5.
- Disk 145 GB, 141 GB used (98%, 3.8 GB free). Home folder 132 GB.
- Steady load about 0.5 of 8 cores: moomoo OpenD (tmux "opend"), SPY option snapshot recorders v1 and v2, put/call volume recorder,
  Polymarket stream (ag1 forward, 8 days up), queue runner (systemd --user transient unit), two spxopt monitors. About 45 cron jobs a day.

## 2. Storage by tier

### Tier 1: MUST move (cannot be rebuilt, or a pending read needs it), about 70 GB
| Folder | Size | Why |
|---|---|---|
| `mm/crypto1s` | 8.8 GB | crypto reads 14 / 15 / 16 / 22 Dec (forward rows, model predictions, real-ask rows, reserved data `m5_reserved_*`); BTC / ETH 1 s files (re-downloadable, but quicker to copy) |
| `mm/in` | 11 GB | owner's SPY chain 2025-11 to 2026-10 (6.7 GB), moomoo recordings, OPRA 0DTE and SPX last hour (bought), HF SPY options |
| `mm/ag_work` | 14 GB | N6, A17, DIA, BT, HC / HB / HV2 / OB / PB forward records and their scripts; `lw_out` + `lw_out_co` 9.2 GB are outputs (see 5) |
| `mm/gex`, `mm/gex_live` | 3.2 GB | bought SPX data (friend keys), OI history, the running gamma forward record |
| `mm/out`, `mm/spy1s`, `mm/conf_v1`, rest of `mm` (no venvs) | about 3.5 GB | results and inputs of past tests |
| `ctouch` without `data/cache` | 16.3 GB | Polymarket recordings `pm_5m`, `pm_ud`, `pm_ud3` (7.5 GB, recorded, not re-downloadable), Binance 1 s klines / aggtrades, ag1 forward stream, reviews |
| `_protected` | 6.5 GB | holdout-protected sets with sha256 manifests; checked with its own `verify.sh` after the copy; never opened |
| `spy_opts` | 1.4 GB | SPY options by year (contains 2021: copied as bytes, never opened) |
| `books` | 2.0 GB | Polymarket books 9-14 Nov (recorded) |
| `golive` | 2.1 GB | live-model rebuild inputs (see 5) |
| `fable` (without `fable/venv`) | about 80 MB | ask tool, ledger, budget, attachments. The key file is copied as a file and never printed |
| forward-record folders | about 2 GB in all | `fwdQ fwdB fwdD fwdF fwdV fwdTT fwdta fwd6040 fwdmag7 dvp_fwd dvp cdip cdip_paper cdip_paper_t crypto_perp_cta_live spxopt spy_fwd queue` |
| moomoo OpenD | 0.2 GB | `moomoo_opend`, `.com.moomoo.OpenD`. Login on the new machine is the owner's step |
| text: crontab, queue runner, monitors | KB | exported to files first (step 0) |

### Tier 2: REBUILD, do not copy (about 9 GB)
- Python environments: `venv`, `mm/venv`, `optvenv`, `a100_venv`, `massive_venv`, `cal_venv`, `wn3venv`, `aifs_env`, `fable/venv`, `mm/modal_venv`
  (about 7.5 GB). A `pip freeze` list of each is saved in step 0; rebuilt on the new machine.
- `.cache` 1.3 GB, `ctouch/data/cache` 3.7 GB: dropped.

### Archives decided (owner, 9 Dec: the weather research is still active; contents listed without unpacking, all packed 1 Dec)
- **MOVE (Tier 1), 12.6 GB packed:** `cities.tar.zst` 2.3 GB (31 airport weather databases, recorded Polymarket weather books 1 GB),
  `v2.tar.zst` 6.4 GB (NOAA LAMP archive 5.8 GB, minute obs, weather-market prices and events), `replay.tar.zst` 3.9 GB (weather bot database
  snapshots, replay runs); plus `verify_gem1113`, `wn2`, `wn3test` (under 20 MB).
- **MOVE if the disk allows (Tier 1b), 9.8 GB packed:** `wn3` 3.3, `r12` 1.9, `toptr` 1.3, `gem` 1.2, `srcfeat` 0.9, `r6` 0.8, `work` 0.2,
  `arb1117` 0.1 (training arrays, run outputs, trade databases; rebuildable at hours of compute). Fits a 256 GB disk with Tier 1.
- **DROP, 9.6 GB packed:** `aurora` 8.8 (public model weights and free ECMWF data; keep `run.py`, `patch.py` and the logs, a few KB),
  `nbcheck` 0.6 (a Python setup), `err2` 0.2 (a torch setup; keep `runs/e1.pkl`, 50 MB).

### Tier 3: COLD, owner decides (the November work folders, about 20 GB; archives decided above)
- Archives: `aurora` 8.8, `v2` 6.4, `replay` 3.9, `wn3` 3.3, `cities` 2.3, `r12` 1.9, `toptr` 1.3, `gem` 1.2, `srcfeat` 0.9, `r6` 0.8, `nbcheck` 0.6,
  smaller `.tar.zst` (GB). Mostly the November weather and replay work.
- Old work folders from November: `phys1115` 2.9, `opt_lab` 3.6 (its `market_data` 1.8 GB may be bought: check), `reg1`, `stage2_bundle`, `v2var`, `p2`,
  `newcities`, `rank`, `cr1test`, `bf1115`, `factory`, `trackA`, `snapshot_0dte_20261118`, and about 80 small folders under 0.5 GB.
- Choices: (a) leave them to end with train2, (b) one compressed bundle to free storage, (c) move them too (fits on a 256 GB disk).

## 3. Steps (each one checked before the next)
0. **Freeze the setup (train2, read-only):** save the crontab, `pip freeze` of every environment, the queue runner and monitor commands, the OpenD
   start command (no password), and a sha256 list of every Tier 1 file.
1. **Find every link to train2 from outside:** VPS scripts and laptop scripts that copy to or from `train2` (for example the forward-rows export for the
   14 Dec read), the `train2` entry in the laptop's ssh config, scheduled tasks that ssh there.
2. **Set up the new machine:** Ubuntu 24.04, user `replay`, same folder paths, rebuild the environments from step 0.
3. **Copy Tier 1** straight from train2 to the new machine (rsync over ssh, resumable). About 70 GB. Google charges train2's account for outbound
   traffic, roughly $8-13 for 70 GB.
4. **Verify:** sha256 list matches; `_protected/verify.sh` passes; one known read re-run gives the same numbers on both machines
   (`crypto_deflated_sharpe_v1.py`: PSR 0.981, DSR 0.863 at 20 tried); the 14 Dec read's `--dry` run gives the same output on both.
5. **Recorders overlap one US session:** start the forward recorders and OpenD on the new machine while train2 still runs; next morning compare the
   two machines' records for that session; then stop them on train2.
6. **Cut over:** point the ssh alias and every link from step 1 to the new machine; install the crontab there; final rsync of anything changed since step 3.
7. **Keep train2 untouched** until the shut-off date, as a fallback.

## 4. Timing against the reads
- 14 Dec 11:07 crypto forward read, 15 Dec 5-minute and new-coin reads, 16 Dec TWAP-Rev look, 22 Dec counted read.
- If the move happens before 14 Dec, the reads run on the new machine after step 4 passes. If train2 still exists on those days, the reads run on
  train2 and step 6 waits until after them.
- The whole move takes about one day of work plus one overnight US session for step 5. Start at least 2 days before train2 shuts off.

## 4b. Dates (owner 10 Dec 2026: "Shutoff 22 lets say train2 move to azure most likely") - target Azure, not created yet
- train2 shuts off **22 Dec**. The 14 Dec and 15 Dec reads and the 16 Dec look run on train2 as planned.
- **By 15 Dec evening:** owner opens the Azure free trial and creates the VM (Claude does not create accounts). Opening it after the 15 Dec read
  starts the 30-day credit as late as possible (to about mid January).
- Trial limits to plan around (check on the portal when creating): about US$200 of credit for 30 days and a 4-core limit per region, so 4 cores /
  16 GB (half of train2's 8 / 31). A 4-core VM plus a 256 GB standard SSD should cost roughly US$150-180 for 30 days in Australia East - inside the
  credit, but only for 30 days.
- **16 Dec:** steps 0-4 (freeze, links, set up, copy about 70 GB, verify). **16-17 Dec night:** step 5, recorders overlap one US session.
  **17 Dec:** step 6, cut over. **17-21 Dec:** train2 untouched as fallback. **22 Dec:** off.
- The 22 Dec counted read and the 16-22 Dec 5-minute second week (if N2 passes on 15 Dec) run on Azure.
- Before the credit ends (about mid January) the next home must be chosen; nothing is paid without the owner's word.

## 5. To confirm before the copy
- ~~The exact date train2 shuts off.~~ 22 Dec (owner, 10 Dec).
- `mm/ag_work/lw_out` and `lw_out_co` (9.2 GB): outputs of the closed 4-5 Dec wick test (FAIL), rebuildable, nothing reads them (0DTE session,
  10 Dec). **Not migrated.** Its suggestion: archive to the laptop, or drop if the owner agrees - owner decides.
- `golive`: already moved to the laptop 10 Dec 04:04 AEST, checksum-verified (D:\0dte\train2_archive\folder_golive.tar); not on train2 any more.
  `opt_lab/market_data`: weather side, still open.
- SPY recorder v1: a one-night backup for 9 Dec, not running, not in crontab. **Not migrated.** The three crontab lines that matter (13:00 UTC
  weekdays, ~/mm/gex_live): opt_snap_recorder_v2, pcv_recorder_v1 (timeout 9h), chain_oi_recorder_v1.
  Added 10 Dec (0DTE session): a fourth, spx_chain_oi_recorder_v1.py --day (13:00 UTC weekdays, ~13,200 SPX options a day, OpenD quote context
  only, ~72 s; output rec/chainoi_spx/). Moves with the others and runs in the step-5 overlap night. Crontab before that change:
  ~/crontab_backup_20261210.txt; step 0 saves the crontab as it is on the copy day.
- 0DTE side needed on the new machine (0DTE session, 10 Dec): ~/mm/gex_live (135 MB, with rec/); OpenD + the owner's login; ~/mm/venv; ~/mm/ag_work
  scripts fs2/sc5/sc6/sc7/rb*/gmt *_train2_v1.py, holdout_2021.py, fgr_score_v3.py; ~/mm/in lockbox_build (381 MB), es (45 MB), moomoo (1.3 GB),
  opra_0dte (358 MB) and the VIX / GEX / calendar files fs2_train2_v1.py loads. Check: sc6 and its option look rerun on the new machine.
- **N6 forward record - no gap allowed** (0DTE session, 10 Dec; 5 sessions scored 3 - 9 Dec, 20 needed before paper trades):
  cron `12 22,23 * * 1-5 $HOME/mm/ag_work/ag_a17_daily_train2_v1.sh` (A17 bar fetch, first) and `40 22,23 * * 1-5 $HOME/mm/ag_work/n6_fwd_daily_train2_v1.sh`
  (08:12 / 08:40 AEST, and an hour later). Needs ~/mm/ag_work/n6_fwd/ (ledger, scores/, parity files), ~/mm/ag_work/n6_frozen_v1 (also in the repo),
  n6_fwd_prep/score/slices_train2_v1.py, jump_fwd_train2_v1.py. Check: its parity test on the new machine matches n6_fwd_parity_results_v1.json exactly.
  Cut-over: during the step-5 overlap the new machine runs both lines into a scratch copy of n6_fwd/ (never the real ledger) and its scores are compared
  with train2's for the same session; at step 6 the two cron lines move in one step after that day's train2 run has finished, then a final rsync of
  n6_fwd/, so no session is run twice or missed.
- Tier 3 (November work folders, about 20 GB): list their contents the same way, then leave, bundle, or move.
