param (
    [string]$Version
)

if ($Version -eq "") {
    Write-Host "BLAD: Nie podano wersji!" -ForegroundColor Red
    Write-Host "Uzycie: .\tools\deploy.ps1 1.0.1" -ForegroundColor Yellow
    exit 1
}

$PackageFile = "package.py"
$InitFile = "server\__init__.py"

# Zabezpieczenie przed UTF-8 with BOM
$UTF8NoBOM = New-Object System.Text.UTF8Encoding($False)

# ==========================================
# --- 1. Aktualizacja package.py ---
# ==========================================
Write-Host "Aktualizacja wersji w package.py..." -ForegroundColor Cyan
$PatternVersion = "(?m)^version\s*=\s*.*"
$NewVersionText = "version = `"$Version`""

$PackageContent = [System.IO.File]::ReadAllText($PackageFile)
$PackageContent = $PackageContent -replace $PatternVersion, $NewVersionText
[System.IO.File]::WriteAllText($PackageFile, $PackageContent, $UTF8NoBOM)


# ==========================================
# --- 2. Aktualizacja server/__init__.py ---
# ==========================================
Write-Host "Aktualizacja wersji w server/__init__.py..." -ForegroundColor Cyan
$PatternInitVersion = "(?m)^\s*version\s*=\s*.*"
$NewInitVersionText = "    version = `"$Version`""

$InitContent = [System.IO.File]::ReadAllText($InitFile)
$InitContent = $InitContent -replace $PatternInitVersion, $NewInitVersionText
[System.IO.File]::WriteAllText($InitFile, $InitContent, $UTF8NoBOM)


# ==========================================
# --- 3. Pakowanie Addonu ---
# ==========================================
Write-Host "Uruchamianie create_package.py..." -ForegroundColor Cyan
python ./create_package.py

if ($LASTEXITCODE -eq 0) {
    Write-Host "SUKCES: Paczka v$Version gotowa w folderze /package!" -ForegroundColor Green
} else {
    Write-Host "BLAD: Wystapil problem podczas pakowania." -ForegroundColor Red
}