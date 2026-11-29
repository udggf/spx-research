@echo off
rem SPY Live Replay, local copy. Serves this folder on http://127.0.0.1:8791 and opens it in your browser.
rem Trades made here are NOT saved for Claude to read; use the online page for that: https://claude.ai/artifact/HHgKVjRFKz9F36GtiHFrYY
cd /d "%~dp0"
start "" http://127.0.0.1:8791/index.html
py -3.14 -m http.server 8791 --bind 127.0.0.1
pause
