# ============================================================================
#  Hunyuan3D2 OneClick3D - staging builder for Inno Setup installer
#
#  Copies the portable to a clean staging folder, stripping:
#    - ALL HuggingFace models (auto-downloaded on first launch)
#    - dev test data (save_dir, generated_gallery, prompt_history.json)
#    - python bytecode caches
#
#  Output staging folder size: ~10 GB
#  After Inno Setup LZMA2 compression: ~6-8 GB
#
#  Usage:
#    pwsh -File build_staging.ps1
#  Or from cmd:
#    powershell -ExecutionPolicy Bypass -File build_staging.ps1
# ============================================================================

$ErrorActionPreference = "Stop"

$Source  = "F:\AI\Hunyuan3D2_WinPortable_cu129.7z\Hunyuan3D2_WinPortable"
$Staging = "F:\AI\Hunyuan3D2_WinPortable_cu129.7z\installer\_staging"

# ------ folders/files to EXCLUDE (relative to $Source) ------
$ExcludeRel = @(
    # ALL HuggingFace models (~88 GB) — auto-downloaded on first launch
    # smart_load_model() + from_pretrained() fetch anything missing from HF Hub
    "HuggingFaceHub\models--tencent--Hunyuan3D-2",
    "HuggingFaceHub\models--tencent--Hunyuan3D-2mini",
    "HuggingFaceHub\models--tencent--Hunyuan3D-2mv",
    "HuggingFaceHub\models--tencent--Hunyuan3D-2.1",
    "HuggingFaceHub\models--Tencent-Hunyuan--HunyuanDiT-v1.1-Diffusers-Distilled",
    "HuggingFaceHub\models--facebook--dinov2-giant",
    "HuggingFaceHub\tencent",
    "HuggingFaceHub\.locks",

    # dev test data
    "Hunyuan3D-2.1\save_dir",
    "Hunyuan3D-2.1\prompt_history.json",
    "generated_gallery",

    # bytecode caches (regenerated on first run)
    "pycache",
    "Hunyuan3D-2.1\__pycache__",

    # personal/dev artifacts
    "Hunyuan3D-2.1\presets\custom"   # leave preset defaults, drop user customs if any
)

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host " Hunyuan3D2 - staging builder" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

if (-not (Test-Path $Source)) {
    Write-Error "Source folder not found: $Source"
    exit 1
}

if (Test-Path $Staging) {
    Write-Host "Staging folder exists, removing..." -ForegroundColor Yellow
    Remove-Item $Staging -Recurse -Force
}
New-Item -ItemType Directory -Path $Staging | Out-Null

# Build /XD (exclude dirs) and /XF (exclude files) lists for robocopy
$xd = @()
$xf = @()
foreach ($rel in $ExcludeRel) {
    $abs = Join-Path $Source $rel
    if (Test-Path $abs -PathType Container) { $xd += $abs }
    elseif (Test-Path $abs -PathType Leaf)  { $xf += $abs }
    # else: silently skip (already not present)
}

$args = @($Source, $Staging, "/E", "/COPY:DAT", "/R:1", "/W:1", "/MT:8", "/NFL", "/NDL", "/NP")
if ($xd.Count -gt 0) { $args += "/XD"; $args += $xd }
if ($xf.Count -gt 0) { $args += "/XF"; $args += $xf }

# pycache dirs anywhere under tree
$args += "/XD"
$args += "__pycache__"
$args += "/XF"
$args += "*.pyc"

Write-Host "Copying via robocopy (this may take 10-30 min)..." -ForegroundColor Green
Write-Host ""
& robocopy @args | Out-Host
$rc = $LASTEXITCODE
# robocopy exit codes 0-7 are success
if ($rc -ge 8) {
    Write-Error "robocopy failed with exit code $rc"
    exit $rc
}

# Final size
$size = (Get-ChildItem $Staging -Recurse -File -ErrorAction SilentlyContinue |
         Measure-Object Length -Sum).Sum
Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host (" Staging ready: {0:N2} GB" -f ($size/1GB)) -ForegroundColor Green
Write-Host (" Path: {0}" -f $Staging) -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next step: compile installer with Inno Setup:" -ForegroundColor Yellow
Write-Host "  iscc installer.iss" -ForegroundColor Yellow
