$projectRoot = Split-Path -Parent $PSScriptRoot
$cli = Join-Path $projectRoot ".venv\Scripts\mcp-lab.exe"
$artifacts = Join-Path $projectRoot "artifacts"
$database = Join-Path $artifacts "demo-history.sqlite3"
$config = Join-Path $projectRoot "mcp-lab.example.toml"

if (-not (Test-Path -LiteralPath $cli)) {
    throw "Missing project environment. Run: python -m venv .venv; .\.venv\Scripts\python -m pip install -e `".[dev]`""
}

Push-Location $projectRoot
try {
    Write-Host "Modern 2026 + legacy 2025 batch"
    & $cli run --config $config --database $database
    if ($LASTEXITCODE -ne 0) { throw "Configured batch failed." }

    Write-Host "Repeat batch and compare the modern catalog"
    & $cli run --config $config --database $database
    if ($LASTEXITCODE -ne 0) { throw "Second configured batch failed." }
    & $cli diff example-modern --database $database --format json
    if ($LASTEXITCODE -ne 0) { throw "Identical catalog unexpectedly drifted." }

    Write-Host "Demo complete. Generated data: $artifacts"
    Write-Host "Clean it with: .\.venv\Scripts\mcp-lab clean"
}
finally {
    Pop-Location
}
