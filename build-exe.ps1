$ErrorActionPreference = 'Stop'

# Build a one-file, windowed executable using PyInstaller.
$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

$venvPy = Join-Path $repoRoot 'venv\Scripts\python.exe'

function Ensure-PyInstaller($pythonExe) {
    try {
        & $pythonExe -m PyInstaller --version | Out-Null
    } catch {
        Write-Host 'PyInstaller not found. Installing into venv...' -ForegroundColor Yellow
        & $pythonExe -m pip install --upgrade pip
        & $pythonExe -m pip install pyinstaller
    }
}

if (Test-Path $venvPy) {
    Ensure-PyInstaller -pythonExe $venvPy
    & $venvPy -m PyInstaller --onefile --windowed --name LogAnalyzer src/LogAnalyzer.py
} else {
    try {
        py -m PyInstaller --version | Out-Null
    } catch {
        Write-Host 'PyInstaller not found. Consider creating a venv first.' -ForegroundColor Yellow
        exit 1
    }
    py -m PyInstaller --onefile --windowed --name LogAnalyzer src/LogAnalyzer.py
}

Write-Host 'Build complete. See dist/LogAnalyzer.exe' -ForegroundColor Green

