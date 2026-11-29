@echo off
cd /d D:\0dte\gex_live
start "" /b cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:8787"
D:\0dte\gex_live\venv\Scripts\python.exe gex_dashboard_v1.py
pause
