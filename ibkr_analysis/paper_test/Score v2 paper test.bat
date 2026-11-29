@echo off
rem Scores the Strategy v2 forward paper test (N225M, K200, SPX) from the TWS trade exports in the exports folder (local only).
"C:\Users\ZheZheng Xin\polymarket-weather-bot\.venv\Scripts\python.exe" -I "%~dp0score_paper.py" "%~dp0exports"
pause
