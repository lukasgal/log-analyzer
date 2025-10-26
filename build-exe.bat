@echo off
setlocal
REM Build a one-file, windowed executable using PyInstaller.
set SCRIPT_DIR=%~dp0
cd /d "%SCRIPT_DIR%"

if exist "venv\Scripts\python.exe" (
  set PYEXE=venv\Scripts\python.exe
  "%PYEXE%" -m pip install --upgrade pip
  "%PYEXE%" -m pip install pyinstaller
  "%PYEXE%" -m PyInstaller --onefile --windowed --name LogAnalyzer src\LogAnalyzer.py
) else (
  py -m PyInstaller --version >nul 2>&1 || (
    echo PyInstaller not found. Create venv and install first.
    exit /b 1
  )
  py -m PyInstaller --onefile --windowed --name LogAnalyzer src\LogAnalyzer.py
)

echo Build complete. See dist\LogAnalyzer.exe
endlocal
