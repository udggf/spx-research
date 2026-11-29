@echo off
rem GEX forward recorder (read-only). Needs moomoo OpenD running and logged in.
rem 27 Nov 2026: paths rewritten (the previous file had control characters in place of "\0", "\v" and "\f"; copy kept as .broken_20261127).
"D:\0dte\gex_live\venv\Scripts\python.exe" "D:\0dte\gex_live\fwd_gex_moomoo_v1.py"
pause
