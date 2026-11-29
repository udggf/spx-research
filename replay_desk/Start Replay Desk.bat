@echo off
rem SPY Replay Desk, local copy. Serves this folder on http://127.0.0.1:8790 and opens it in your browser.
rem Decisions made here are NOT saved for Claude to read; use the online page for that: https://claude.ai/artifact/PaVKwnvjr7YyLpuu8VZj7g
cd /d "%~dp0"
start "" http://127.0.0.1:8790/
py -3.14 -m http.server 8790 --bind 127.0.0.1
pause
