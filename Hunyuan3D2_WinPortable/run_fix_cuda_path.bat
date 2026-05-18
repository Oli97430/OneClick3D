@echo off
REM Script pour executer fix_cuda_path_system.ps1 avec elevation automatique
REM Double-cliquez sur ce fichier pour modifier le PATH systeme

echo ========================================
echo Modification du PATH systeme pour CUDA 12.9
echo ========================================
echo.
echo Ce script va modifier le PATH systeme pour utiliser CUDA 12.9 uniquement.
echo Des privileges administrateur sont necessaires.
echo.

REM Verifier les privileges administrateur
net session >nul 2>&1
if %errorLevel% == 0 (
    echo Privileges administrateur detectes.
    echo Execution du script...
    echo.
    cd /d "%~dp0"
    powershell -ExecutionPolicy Bypass -File "fix_cuda_path_system.ps1"
) else (
    echo Elevation des privileges necessaire...
    echo Une fenetre PowerShell va s'ouvrir avec les privileges administrateur.
    echo.
    cd /d "%~dp0"
    powershell -Command "Start-Process powershell -ArgumentList '-NoExit -ExecutionPolicy Bypass -File \"%~dp0fix_cuda_path_system.ps1\"' -Verb RunAs"
)

echo.
echo Script termine.
pause

