@echo off
rem Started by Windows Task Scheduler ("SPX v3 paper bots", 23:15 Brisbane Mon-Fri). Read-only quotes, no orders.
rem Waits for the US open, paper-trades the five books, exits 10 minutes after the close. Needs moomoo OpenD running and logged in.
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "%~dp0spx_v3_bots.py" --day >> "%~dp0task_stdout.log" 2>&1
