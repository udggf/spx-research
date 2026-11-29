@echo off
rem Started by Windows Task Scheduler ("Tick recorder", 23:15 Brisbane Mon-Fri). Read-only quotes, no orders.
rem Records SPY trades + best bid/ask and SPX same-day at-the-money option quotes, 09:25-10:05 and 15:25-16:05 New York; exits after.
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "%~dp0tick_recorder_v1.py" --day >> "%~dp0tick_recorder_stdout.log" 2>&1
