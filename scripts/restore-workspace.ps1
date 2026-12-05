#Requires -Version 5.1
<#
.SYNOPSIS
    Восстанавливает рабочее окружение репозитория pipelac/max-bot-sdk после git clone (К9).
#>
param(
    [switch]$SkipInstall
)

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
[Console]::InputEncoding  = [System.Text.Encoding]::UTF8
$OutputEncoding           = [System.Text.Encoding]::UTF8
$ErrorActionPreference    = 'Stop'

$repoRoot = Split-Path -Parent $PSScriptRoot
Push-Location $repoRoot

try {
    Write-Output "[INFO] Restoring workspace in: $repoRoot"

    # 1. Настройка Git hooks
    & git config core.hooksPath .githooks
    if ($LASTEXITCODE -ne 0) {
        throw "Failed to set git core.hooksPath"
    }
    $hooksPath = (& git config --get core.hooksPath).Trim()
    Write-Output "[OK] git core.hooksPath = $hooksPath"

    # 2. Проверка версий toolchain
    $phpCmd = Get-Command php -ErrorAction SilentlyContinue
    if (-not $phpCmd) {
        throw "PHP >= 8.1 is required but 'php' was not found in PATH."
    }

    $prevPref = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & php -r "exit(version_compare(PHP_VERSION, '8.1.0', '>=') ? 0 : 1);" 2>$null
    $phpOk = ($LASTEXITCODE -eq 0)
    $phpVer = (& php -r "echo PHP_VERSION;" 2>$null)
    & php -r "foreach (['json','mbstring','curl'] as `$e) { if (!extension_loaded(`$e)) { fwrite(STDERR, `$e); exit(1); } }" 2>$null
    $extOk = ($LASTEXITCODE -eq 0)
    $ErrorActionPreference = $prevPref

    if (-not $phpOk) {
        throw "PHP >= 8.1 is required (found: $phpVer)."
    }
    if (-not $extOk) {
        throw "Missing required PHP extensions: json, mbstring, curl."
    }
    Write-Output "[OK] PHP $phpVer (extensions: json, mbstring, curl)"

    if (Test-Path (Join-Path $repoRoot ".php-version")) {
        $targetPhp = (Get-Content (Join-Path $repoRoot ".php-version") -Raw).Trim()
        Write-Output "[INFO] Baseline PHP target (.php-version): $targetPhp"
    }

    $composerCmd = Get-Command composer -ErrorAction SilentlyContinue
    if (-not $composerCmd) {
        throw "Composer is required but was not found in PATH."
    }
    Write-Output "[OK] Composer found: $($composerCmd.Source)"

    $pythonExe = $null
    foreach ($candidate in @('python3', 'python')) {
        $cmd = Get-Command $candidate -ErrorAction SilentlyContinue
        if ($cmd) {
            $prevPref = $ErrorActionPreference
            $ErrorActionPreference = 'Continue'
            $pyVer = (& $candidate -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null)
            $pyCode = $LASTEXITCODE
            $ErrorActionPreference = $prevPref
            if (($pyCode -eq 0) -and (-not [string]::IsNullOrWhiteSpace($pyVer))) {
                $pythonExe = $candidate
                Write-Output "[OK] Python $pyVer ($candidate)"
                break
            }
        }
    }
    if (-not $pythonExe) {
        throw "Python 3.8+ is required for validate-docs and pre-commit checks."
    }

    # 3. Создание .env из .env.example без секретов (до composer install)
    $envFile = Join-Path $repoRoot ".env"
    $envExample = Join-Path $repoRoot ".env.example"
    if ((-not (Test-Path $envFile)) -and (Test-Path $envExample)) {
        Copy-Item -Path $envExample -Destination $envFile -Force
        Write-Output "[OK] Created .env from .env.example (fill MAX_BOT_TOKEN locally; never commit)"
    } else {
        Write-Output "[OK] .env already exists (preserved)"
    }

    & git check-ignore -q .env
    if ($LASTEXITCODE -ne 0) {
        throw ".env is NOT ignored by .gitignore (P0 violation)"
    }
    Write-Output "[OK] .env is ignored by Git"

    # 4. Установка зависимостей Composer
    if (-not $SkipInstall) {
        Write-Output "[INFO] Installing Composer dependencies..."
        $prevPref = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        & composer install --no-interaction --prefer-dist --no-progress
        $installCode = $LASTEXITCODE
        $ErrorActionPreference = $prevPref
        if ($installCode -ne 0) {
            throw "composer install failed with exit code $installCode (check network or Composer auth.json / GITHUB_TOKEN, or re-run with -SkipInstall)"
        }
        Write-Output "[OK] Composer dependencies installed"
    } else {
        Write-Output "[WARN] Skipping composer install (-SkipInstall)"
    }

    # 5. Smoke-валидация
    $prevPref = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    & composer validate --strict --no-interaction
    $valCode = $LASTEXITCODE
    $ErrorActionPreference = $prevPref
    if ($valCode -ne 0) {
        throw "composer validate --strict failed with exit code $valCode"
    }
    Write-Output "[OK] composer validate --strict"

    $validateDocs = Join-Path $repoRoot "scripts\validate-docs.py"
    if (Test-Path $validateDocs) {
        & $pythonExe $validateDocs
        if ($LASTEXITCODE -ne 0) {
            throw "validate-docs.py failed with exit code $LASTEXITCODE"
        }
        Write-Output "[OK] validate-docs.py"
    } else {
        Write-Output "[INFO] scripts/validate-docs.py not yet present (skipped)"
    }

    $phpunitBin = Join-Path $repoRoot "vendor\bin\phpunit"
    if (Test-Path $phpunitBin) {
        $prevPref = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        & php $phpunitBin --configuration phpunit.xml.dist --do-not-cache-result
        $unitCode = $LASTEXITCODE
        $ErrorActionPreference = $prevPref
        if ($unitCode -ne 0) {
            throw "PHPUnit smoke run failed with exit code $unitCode"
        }
        Write-Output "[OK] PHPUnit smoke suite passed"
    }

    Write-Output "[OK] Workspace restore completed successfully."
}
finally {
    Pop-Location
}
