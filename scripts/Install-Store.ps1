param([switch]$Demo)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $root
try {
    if (-not (Test-Path -LiteralPath '.env')) {
        python scripts/init_env.py
        if ($LASTEXITCODE -ne 0) { throw 'Environment generation failed' }
    }
    docker compose config --quiet
    if ($LASTEXITCODE -ne 0) { throw 'Invalid Docker configuration' }
    docker compose up -d --build --wait --wait-timeout 300
    if ($LASTEXITCODE -ne 0) { throw 'Services did not become healthy' }
    if ($Demo) {
        docker compose exec backend python manage.py seed_demo
    } else {
        docker compose exec backend python manage.py createsuperuser
        if ($LASTEXITCODE -ne 0) { throw 'Administrator creation failed' }
        $owner = Read-Host 'Administrator username to own the store'
        $business = Read-Host 'Business name'
        docker compose exec backend python manage.py configure_store --owner $owner --name $business
    }
    if ($LASTEXITCODE -ne 0) { throw 'Store setup failed' }
    docker compose exec backend python manage.py check
    if ($LASTEXITCODE -ne 0) { throw 'Django checks failed' }
} finally { Pop-Location }
