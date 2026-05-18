# Hunyuan3D2 - Installer build

Produces a slim `Hunyuan3D2_Setup.exe` (~6-8 GB) that installs the portable
runtime to a chosen folder, creates Start Menu + Desktop shortcuts, and lets
the app fetch all AI models on demand at first launch.

## What ships in the installer

Bundled (~10 GB uncompressed):
- Python 3.12 standalone with torch/cuda 12.9, xformers, all deps (~10 GB)
- MinGit, application code, scripts, assets (~700 MB)

Downloaded on first launch (~31 GB):
- Hunyuan3D-2.1 shape + PBR model (~13 GB)
- DiNOv2-giant visual encoder (~4 GB)
- HunyuanDiT v1.1 text-to-image (~14 GB)

Downloaded on demand (only when selected in the UI):
- Hunyuan3D-2 original full (~26 GB)
- Hunyuan3D-2mini low-VRAM variant (~22 GB)
- Hunyuan3D-2mv multi-view variant (~9 GB)

## Prerequisites

1. **Inno Setup 6.x** — https://jrsoftware.org/isdl.php
   Add `iscc.exe` to PATH (typically `C:\Program Files (x86)\Inno Setup 6`).
2. **PowerShell 5.1+** (built into Windows 10/11).
3. ~25 GB free disk space on the build drive (staging + Output).

## Build steps

From this folder:

```cmd
:: 1) Stage a clean copy (~1 min)
powershell -ExecutionPolicy Bypass -File build_staging.ps1

:: 2) Compile installer (~15-25 min, mostly LZMA2 compression)
iscc installer.iss
```

Output: `Output\Hunyuan3D2_Setup.exe` (+ optional `.bin` slices if >4.2 GB).

## What the installer does

- **Pre-flight**: probes `nvidia-smi` and warns if no NVIDIA GPU detected (user
  can override).
- **Disk space check**: ~70 GB reserve (11 GB extracted + 60 GB for model downloads).
- **Install location**: defaults to `C:\Program Files\Hunyuan3D2`. User can change.
- **Shortcuts**: Start Menu (always) + Desktop (optional checkbox).
- **Post-install**: shows `first_run.bat` info dialog explaining on-demand
  model downloads.
- **Uninstall**: clean removal via Add/Remove Programs.

## Customization

Edit `installer.iss`:
- `DefaultDirName` — change default install path
- `[Languages]` — add more locales
- `Compression` — drop to `lzma2/normal` for ~2x faster build, ~10% larger output
- `PrivilegesRequired=lowest` — install per-user (no admin) instead of Program Files

## Troubleshooting

- **Inno "out of memory" during compress**: lower `LZMANumBlockThreads` to 2.
- **`iscc` not found**: full path `"C:\Program Files (x86)\Inno Setup 6\iscc.exe" installer.iss`.
- **Staging copy is slow**: robocopy is using `/MT:8`; bump to `/MT:16` on fast SSD.
- **First launch fails to download models**: user has no internet, or HF is
  blocked — the app errors with a clear message pointing to the model download.
