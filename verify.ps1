# ============================================================================
#  verify.ps1 — the "DONE" gate (superpowers: no completion claim without evidence).
#  Runs: (1) pytest test-net  (2) qa self-test  (3) tsc typecheck  (4) frame-0 smoke render.
#  Usage:  powershell -ExecutionPolicy Bypass -File .\verify.ps1  [-NoRender]
#  Exit 0 = GREEN (safe to claim done); exit 1 = something failed.
# ============================================================================
param([switch]$NoRender)
$ErrorActionPreference = 'Continue'
$root = $PSScriptRoot
$py   = "$root\pixelle\.venv\Scripts\python.exe"
$fail = 0

if (-not (Test-Path $py)) { Write-Host "venv missing — run setup.ps1 first" -ForegroundColor Red; exit 1 }

Write-Host "[1/4] pytest (test-net)" -ForegroundColor Cyan
& $py -m pytest "$root\pixelle\tests" -q
if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  pytest FAILED" -ForegroundColor Red }

Write-Host "[2/4] qa self-test" -ForegroundColor Cyan
& $py -m pixelle_video.services.qa | Out-Null
if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  qa self-test FAILED" -ForegroundColor Red }

Write-Host "[3/4] remotion typecheck (tsc --noEmit)" -ForegroundColor Cyan
Push-Location "$root\openmontage\remotion-composer"
try {
    npx tsc --noEmit
    if ($LASTEXITCODE -ne 0) { $fail = 1; Write-Host "  typecheck FAILED" -ForegroundColor Red }
} finally { Pop-Location }

if (-not $NoRender) {
    Write-Host "[4/4] smoke render (frame 0)" -ForegroundColor Cyan
    Push-Location "$root\openmontage\remotion-composer"
    try {
        npx remotion still src/index.tsx NativeReel out/_verify_smoke.png --props="$root\pixelle\aloe_brain_authored.json" --frame=0 --log=error
        if ($LASTEXITCODE -ne 0 -or -not (Test-Path "out\_verify_smoke.png")) { $fail = 1; Write-Host "  smoke render FAILED" -ForegroundColor Red }
    } finally { Pop-Location }
} else {
    Write-Host "[4/4] smoke render SKIPPED (-NoRender)" -ForegroundColor Yellow
}

if ($fail) { Write-Host "`nVERIFY: FAIL" -ForegroundColor Red; exit 1 }
Write-Host "`nVERIFY: GREEN" -ForegroundColor Green
