Param(
    [string]$Python = ""
)

$ErrorActionPreference = 'Stop'

# Run LogAnalyzer using venv if available, otherwise fallback to py launcher.
$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $repoRoot

$venvPy = Join-Path $repoRoot 'venv\Scripts\python.exe'
if (Test-Path $venvPy) {
    & $venvPy 'src/LogAnalyzer.py'
} elseif ($Python) {
    & $Python 'src/LogAnalyzer.py'
} else {
    & py 'src/LogAnalyzer.py'
}

