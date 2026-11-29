@echo off
rem SPX v3 paper bots (read-only quotes, no orders). Needs moomoo OpenD running and logged in.
rem Leave this window open; it sleeps outside US hours and trades on paper only during 09:30-16:00 New York.
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "%~dp0spx_v3_bots.py"
pause
