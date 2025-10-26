@echo off
setlocal
REM Run LogAnalyzer using venv if available, otherwise fallback to py launcher.
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

if exist "venv\Scripts\python.exe" (
  "venv\Scripts\python.exe" src\LogAnalyzer.py
) else (
  py src\LogAnalyzer.py
)

endlocal
