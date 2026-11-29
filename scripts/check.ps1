$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot

Write-Host "==> Backend: test + lint" -ForegroundColor Cyan
Push-Location (Join-Path $root "backend")
try {
    .\.venv\Scripts\python -m pytest -q
    .\.venv\Scripts\ruff check app tests
    .\.venv\Scripts\ruff format --check app tests
}
finally {
    Pop-Location
}

Write-Host "==> Web: lint + build" -ForegroundColor Cyan
Push-Location (Join-Path $root "web")
try {
    npm run lint
    npm run build
}
finally {
    Pop-Location
}

$mobile = Join-Path $root "mobile\pubspec.yaml"
if (Test-Path $mobile) {
    Write-Host "==> Mobile: analyze + test" -ForegroundColor Cyan
    Push-Location (Join-Path $root "mobile")
    try {
        flutter analyze
        flutter test
    }
    finally {
        Pop-Location
    }
}

Write-Host "Semua pemeriksaan lolos." -ForegroundColor Green
