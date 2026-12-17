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
if ($LASTEXITCODE -ne 0) { throw "Could not upgrade pip. Check your internet connection and retry." }
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed. Review the pip error above." }

# Create .env on first launch. Also replace the example placeholder if a previous
# launch created .env but stopped before generating the signing secret.
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

$envContent = Get-Content ".env" -Raw
$secretLineExists = $envContent -match '(?m)^SECRET_KEY=.*$'
$secretIsPlaceholder = $envContent -match '(?m)^SECRET_KEY=(\s*|generate-a-unique-random-secret-at-least-32-characters|replace-with-a-long-random-secret)\s*$'

if (-not $secretLineExists -or $secretIsPlaceholder) {
    # Compatible with Windows PowerShell 5.1 / .NET Framework.
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try {
        $bytes = New-Object 'System.Byte[]' 32
        $rng.GetBytes($bytes)
        $secret = [System.BitConverter]::ToString($bytes).Replace("-", "").ToLowerInvariant()
    }
    finally {
        $rng.Dispose()
    }

    if ($secretLineExists) {
        $envContent = $envContent -replace '(?m)^SECRET_KEY=.*$', "SECRET_KEY=$secret"
    }
    else {
        $envContent = $envContent.TrimEnd() + "`r`nSECRET_KEY=$secret`r`n"
    }

    $utf8NoBom = New-Object -TypeName System.Text.UTF8Encoding -ArgumentList $false
    [System.IO.File]::WriteAllText((Join-Path $PSScriptRoot ".env"), $envContent, $utf8NoBom)
    Write-Host "Created a fresh local signing key in .env." -ForegroundColor Green
}

Write-Host "`nStarting ORBIT at http://127.0.0.1:8000`nPress Ctrl+C to stop.`n" -ForegroundColor Green
& $venvPython -m uvicorn app.main:app --host 127.0.0.1 --port 8000
