$projectRoot = Split-Path -Parent $PSScriptRoot
$python = Join-Path $projectRoot ".venv\Scripts\python.exe"
$cli = Join-Path $projectRoot ".venv\Scripts\mcp-lab.exe"
$artifacts = Join-Path $projectRoot "artifacts"
$database = Join-Path $artifacts "demo-history.sqlite3"
$modernFixture = Join-Path $projectRoot "tests\fixtures\healthy_stdio_server.py"
$legacyFixture = Join-Path $projectRoot "tests\fixtures\legacy_stdio_server.py"

if (-not (Test-Path -LiteralPath $cli)) {
    throw "Missing project environment. Run: python -m venv .venv; .\.venv\Scripts\python -m pip install -e `".[dev]`""
}

Push-Location $projectRoot
try {
    Write-Host "Modern 2026 fixture"
    & $cli check $python --transport stdio --arg $modernFixture --name demo-modern --database $database
    if ($LASTEXITCODE -ne 0) { throw "Modern fixture check failed." }

    Write-Host "Legacy 2025 fixture"
    & $cli check $python --transport stdio --arg $legacyFixture --name demo-legacy
    if ($LASTEXITCODE -ne 0) { throw "Legacy fixture check failed." }

    Write-Host "Repeat modern snapshot and compare catalogs"
    & $cli check $python --transport stdio --arg $modernFixture --name demo-modern --database $database
    if ($LASTEXITCODE -ne 0) { throw "Second modern fixture check failed." }
    & $cli diff demo-modern --database $database --format json
    if ($LASTEXITCODE -ne 0) { throw "Identical catalog unexpectedly drifted." }

    Write-Host "Demo complete. Generated data: $artifacts"
    Write-Host "Clean it with: .\.venv\Scripts\mcp-lab clean"
}
finally {
    Pop-Location
}
