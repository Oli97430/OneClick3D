@echo off
REM Script pour modifier le PATH système pour utiliser CUDA 12.9 uniquement
REM Doit être exécuté en tant qu'administrateur pour modifier le PATH système

set CUDA_129_PATH=C:\Program Files\NVIDIA GPU Computing Toolkit\CUDA\v12.9
set CUDA_129_BIN=%CUDA_129_PATH%\bin
set CUDA_129_INCLUDE=%CUDA_129_PATH%\include
set CUDA_129_LIB=%CUDA_129_PATH%\lib\x64

echo Modification du PATH système pour utiliser CUDA 12.9 uniquement...
echo.

REM Vérifier si CUDA 12.9 existe
if not exist "%CUDA_129_BIN%\nvcc.exe" (
    echo ERREUR: CUDA 12.9 non trouvé à %CUDA_129_PATH%
    echo Vérifiez que CUDA 12.9 est installé.
    pause
    exit /b 1
)

REM Obtenir le PATH système actuel
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v PATH') do set SYSTEM_PATH=%%B

REM Supprimer tous les chemins CUDA du PATH
set NEW_PATH=%CUDA_129_BIN%
for %%P in (%SYSTEM_PATH:;= %) do (
    set "CURRENT_PATH=%%P"
    setlocal enabledelayedexpansion
    echo !CURRENT_PATH! | findstr /i "CUDA" >nul
    if errorlevel 1 (
        set "NEW_PATH=!NEW_PATH!;!CURRENT_PATH!"
    )
    endlocal
)

REM Modifier le PATH système
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v PATH /t REG_EXPAND_SZ /d "%NEW_PATH%" /f

REM Modifier aussi INCLUDE et LIB
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v INCLUDE 2^>nul') do set SYSTEM_INCLUDE=%%B
if defined SYSTEM_INCLUDE (
    set NEW_INCLUDE=%CUDA_129_INCLUDE%
    for %%P in (%SYSTEM_INCLUDE:;= %) do (
        set "CURRENT_PATH=%%P"
        setlocal enabledelayedexpansion
        echo !CURRENT_PATH! | findstr /i "CUDA" >nul
        if errorlevel 1 (
            set "NEW_INCLUDE=!NEW_INCLUDE!;!CURRENT_PATH!"
        )
        endlocal
    )
    reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v INCLUDE /t REG_EXPAND_SZ /d "%NEW_INCLUDE%" /f
) else (
    reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v INCLUDE /t REG_EXPAND_SZ /d "%CUDA_129_INCLUDE%" /f
)

for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v LIB 2^>nul') do set SYSTEM_LIB=%%B
if defined SYSTEM_LIB (
    set NEW_LIB=%CUDA_129_LIB%
    for %%P in (%SYSTEM_LIB:;= %) do (
        set "CURRENT_PATH=%%P"
        setlocal enabledelayedexpansion
        echo !CURRENT_PATH! | findstr /i "CUDA" >nul
        if errorlevel 1 (
            set "NEW_LIB=!NEW_LIB!;!CURRENT_PATH!"
        )
        endlocal
    )
    reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v LIB /t REG_EXPAND_SZ /d "%NEW_LIB%" /f
) else (
    reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v LIB /t REG_EXPAND_SZ /d "%CUDA_129_LIB%" /f
)

echo.
echo PATH système modifié avec succès!
echo CUDA 12.9 est maintenant en priorité dans le PATH.
echo.
echo ATTENTION: Vous devez redémarrer votre session ou votre ordinateur
echo pour que les modifications prennent effet dans tous les processus.
echo.
pause

