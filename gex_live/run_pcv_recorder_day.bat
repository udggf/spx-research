@echo off
rem Started by Windows Task Scheduler ("PCV recorder", 23:30 Brisbane Mon-Fri; stopped by the task after 9 hours). Read-only quotes, no orders.
rem Records every trade (with buy / sell side) of same-day SPY calls and puts within 5 strikes, 09:40-16:01 New York. Added 9 Dec 2026 on the owner's "All approved".
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "%~dp0pcv_recorder_v1.py" --day >> "%~dp0pcv_recorder_stdout.log" 2>&1
