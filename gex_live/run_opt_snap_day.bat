@echo off
rem Forward record for the gamma-gate test (PREREG_2026-12-09_forward-gamma-gate-record_v1.md). Read-only quotes, no orders.
rem Snapshots same-day SPY option bid/ask at 10:30-15:30 and 15:55 New York, then stores the day's SPY bars. Added 9 Dec 2026 on the owner's "yes".
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "%~dp0opt_snap_recorder_v1.py" --day >> "%~dp0opt_snap_recorder_stdout.log" 2>&1
