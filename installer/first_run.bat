@echo off
chcp 65001 >nul
title Hunyuan3D2 - First launch info

echo.
echo ============================================================
echo   Hunyuan3D2 OneClick3D - installation complete
echo ============================================================
echo.
echo  This is a SLIM installer.  No AI models are shipped inside.
echo  All required models will be downloaded automatically from
echo  HuggingFace Hub on first launch.
echo.
echo  Downloads on first run (total ~60-90 GB depending on usage):
echo.
echo    [.] Hunyuan3D-2.1   (~13 GB)  - shape + PBR texture  (default)
echo    [.] DiNOv2-giant    (~4 GB)   - visual encoder
echo    [.] HunyuanDiT-1.1  (~14 GB)  - text-to-image
echo.
echo  Optional models (downloaded only when selected in the UI):
echo.
echo    [.] Hunyuan3D-2     (~26 GB)  - original full model
echo    [.] Hunyuan3D-2mini (~22 GB)  - low-VRAM variant
echo    [.] Hunyuan3D-2mv   (~9 GB)   - multi-view variant
echo.
echo  Models are saved to:  %~dp0HuggingFaceHub
echo  A fast internet connection is recommended for first launch.
echo.
echo  Tip: keep the default 2.1 model unless you need a specific
echo       variant - it is the most polished and the lightest.
echo.
echo ============================================================
echo.
pause
