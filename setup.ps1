# ============================================================================
#  KOC-Video-Studio — one-time setup: rebuild the 3 Python venvs + node deps.
#  Everything here is RELATIVE to this script ($PSScriptRoot) — the folder is
#  fully portable: move/rename it and re-run setup.
#
#  Prereqs on PATH:  uv (astral.sh/uv),  node + npm (v24),  ffmpeg (v8).
#  Run:   powershell -ExecutionPolicy Bypass -File .\setup.ps1
# ============================================================================
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
Write-Host "== KOC-Video-Studio setup @ $root ==" -ForegroundColor Cyan

function Build-Venv($dir, $req) {
    Push-Location $dir
    try {
        Write-Host "  venv -> $dir" -ForegroundColor Yellow
        uv venv --python 3.13 .venv
        uv pip install --python .venv\Scripts\python.exe -r $req
    } finally { Pop-Location }
}

# 1) Pixelle app (brain / agents / services / render bridge) — freeze khớp venv đã pass test suite
Write-Host "`n[1/4] pixelle venv" -ForegroundColor Green
Build-Venv "$root\pixelle" "$root\requirements-pixelle.txt"
# editable install là BƯỚC RIÊNG với path tuyệt đối (audit A-M3: `-e .` trong requirements resolve theo CWD)
uv pip install --python "$root\pixelle\.venv\Scripts\python.exe" -e "$root\pixelle"
# config mặc định (loader fail-soft nếu thiếu, nhưng copy sẵn cho tường minh)
if (-not (Test-Path "$root\pixelle\config.yaml")) {
    Copy-Item "$root\pixelle\config.example.yaml" "$root\pixelle\config.yaml"
}

# 2) VieNeu-TTS (Vietnamese voice / cloning) — vieneu, soundfile, onnxruntime (KHÔNG cần torch)
Write-Host "`n[2/4] vieneu venv" -ForegroundColor Green
Build-Venv "$root\openmontage\vieneu" "$root\requirements-vieneu.txt"

# 3) OpenMontage tools (rembg cutouts: bottle_cut.py, cut_*.py) — rembg, onnxruntime, opencv
Write-Host "`n[3/4] openmontage tools venv" -ForegroundColor Green
Build-Venv "$root\openmontage" "$root\requirements-openmontage.txt"

# 4) Remotion engine node deps + headless browser cho render (lần đầu cần mạng)
Write-Host "`n[4/4] remotion npm install + browser" -ForegroundColor Green
Push-Location "$root\openmontage\remotion-composer"
try {
    npm ci
    npx remotion browser ensure
} finally { Pop-Location }

Write-Host "`n== DONE ==" -ForegroundColor Cyan
Write-Host 'Set your Claude key (once):  setx ANTHROPIC_API_KEY "sk-ant-..."   then reopen the shell.'
Write-Host 'Verify:      powershell -File verify.ps1'
Write-Host 'Render Aloe: cd pixelle ;  .\.venv\Scripts\python run_editor.py --no-vision   (them --data <file.json> cho san pham khac)'
