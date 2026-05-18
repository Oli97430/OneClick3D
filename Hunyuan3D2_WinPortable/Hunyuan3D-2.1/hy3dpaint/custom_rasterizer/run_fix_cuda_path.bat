@echo off
REM Script pour exécuter fix_cuda_path_system.ps1 avec élévation automatique

echo Exécution du script de modification du PATH système pour CUDA 12.9...
echo.

REM Vérifier les privilèges administrateur
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Privilèges administrateur détectés.
    echo.
    powershell -ExecutionPolicy Bypass -File "%~dp0fix_cuda_path_system.ps1"
) else (
    echo Élévation des privilèges nécessaires...
    echo.
    powershell -Command "Start-Process powershell -ArgumentList '-ExecutionPolicy Bypass -File \"%~dp0fix_cuda_path_system.ps1\"' -Verb RunAs"
)

pause

