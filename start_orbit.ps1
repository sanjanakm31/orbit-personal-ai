$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "`n  ORBIT | Personal AI Life Management System`n" -ForegroundColor Green

$python = Get-Command py -ErrorAction SilentlyContinue
if (-not $python) { throw "Python launcher not found. Install Python 3.12 from https://www.python.org/downloads/ and retry." }

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Cyan
    py -3.12 -m venv .venv
}

$venvPython = ".venv\Scripts\python.exe"
Write-Host "Installing/verifying dependencies..." -ForegroundColor Cyan
& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    $secret = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
    $envContent = Get-Content ".env" -Raw
    $envContent = $envContent -replace 'SECRET_KEY=.*', "SECRET_KEY=$secret"
    Set-Content -Path ".env" -Value $envContent -Encoding utf8
    Write-Host "Created .env with a fresh local signing key." -ForegroundColor Green
}

Write-Host "`nStarting ORBIT at http://127.0.0.1:8000`nPress Ctrl+C to stop.`n" -ForegroundColor Green
& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000
