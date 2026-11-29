@echo off
rem Run by Windows Task Scheduler (task "Weekly trading check"): rebuild the habit page and the Layer 9 review scorecards, open both.
rem 22 Nov 2026: SPY model forward-test fetch removed (that forward test was disabled: its frozen models had a look-ahead input).
"C:\Users\ZheZheng Xin\polymarket-weather-bot\.venv\Scripts\python.exe" -I "%~dp0weekly_check.py" > "%~dp0last_run.log" 2>&1
"C:\Users\ZheZheng Xin\polymarket-weather-bot\.venv\Scripts\python.exe" -I "%~dp0layer9_review.py" >> "%~dp0last_run.log" 2>&1
start "" "%~dp0weekly_check.html"
start "" "%~dp0layer9_review.html"
