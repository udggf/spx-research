@echo off
rem Weekly trading check: flags costly habits in your IBKR fills (local only). Opens the page when done.
"C:\Users\ZheZheng Xin\polymarket-weather-bot\.venv\Scripts\python.exe" -I "%~dp0weekly_check.py"
start "" "%~dp0weekly_check.html"
pause
