param([string]$Engine)
$ErrorActionPreference = 'Stop'
if (!$Engine) {
    $choices = @((Join-Path $PSScriptRoot '../Plumbing-AI-Engineer'), (Join-Path $PSScriptRoot '../..'), (Get-Location).Path)
    $Engine = $choices | Where-Object { Test-Path -LiteralPath (Join-Path $_ 'app/streamlit_app.py') } | Select-Object -First 1
}
if (!$Engine) { $Engine = Read-Host 'Enter the installed Plumbing-AI-Engineer folder' }
$Engine = (Resolve-Path -LiteralPath $Engine).Path
$runner = Join-Path $Engine '.venv/Scripts/python.exe'
if (!(Test-Path -LiteralPath $runner)) { $runner = (Get-Command python).Source }
$env:PLUMBING_ENGINE_DB_PATH = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot 'Riverside.db')).Path
$env:STREAMLIT_BROWSER_GATHER_USAGE_STATS = 'false'
Push-Location -LiteralPath $Engine
try { & $runner -m streamlit run app/streamlit_app.py --server.address 127.0.0.1 --server.port 8516 }
finally { Pop-Location }

