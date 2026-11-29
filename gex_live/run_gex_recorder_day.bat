@echo off
rem Started by Windows Task Scheduler ("GEX recorder", 23:20 Brisbane Mon-Fri; stopped by the task after 9 hours, i.e. after the New York close).
rem Read-only moomoo quote context, no orders. Needs moomoo OpenD running and logged in. Added 28 Nov 2026 on the owner's yes.
"D:\0dte\gex_live\venv\Scripts\python.exe" -I -W ignore "D:\0dte\gex_live\fwd_gex_moomoo_v1.py" >> "D:\0dte\gex_live\gex_recorder_stdout.log" 2>&1
