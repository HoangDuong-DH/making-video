# ============================================================================
#  KOC-Video-Studio — one-time setup: rebuild the 3 Python venvs + node deps.
#  Everything here is RELATIVE to this script ($PSScriptRoot) — the folder is
#  fully portable: move/rename it and re-run setup, nothing is hardcoded.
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

# 1) Pixelle app (brain / agents / services / render bridge)  — anthropic, loguru, ...
Write-Host "`n[1/4] pixelle venv" -ForegroundColor Green
Build-Venv "$root\pixelle" "$root\requirements-pixelle.txt"

# 2) VieNeu-TTS (Vietnamese voice / cloning)                  — vieneu, soundfile, torch, ...
Write-Host "`n[2/4] vieneu venv" -ForegroundColor Green
Build-Venv "$root\openmontage\vieneu" "$root\requirements-vieneu.txt"

# 3) OpenMontage tools (rembg cutouts: bottle_cut.py, cut_*.py) — rembg, onnxruntime, opencv
Write-Host "`n[3/4] openmontage tools venv" -ForegroundColor Green
Build-Venv "$root\openmontage" "$root\requirements-openmontage.txt"

# 4) Remotion engine node deps
Write-Host "`n[4/4] remotion npm install" -ForegroundColor Green
Push-Location "$root\openmontage\remotion-composer"
try { npm install } finally { Pop-Location }

Write-Host "`n== DONE ==" -ForegroundColor Cyan
Write-Host 'Set your Claude key (once):  setx ANTHROPIC_API_KEY "sk-ant-..."   then reopen the shell.'
Write-Host 'Render Aloe:  cd pixelle ;  .\.venv\Scripts\python run_editor.py --from-json'
