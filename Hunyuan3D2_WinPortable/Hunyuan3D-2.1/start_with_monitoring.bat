@echo off
echo ========================================
echo   OneClick3D-2.1 avec Monitoring
echo ========================================
echo.

echo [1/3] Configuration de LibreHardwareMonitor...
..\..\python_standalone\python.exe setup_librehardwaremonitor.py

echo.
echo [2/3] Attente de 5 secondes pour que LibreHardwareMonitor se lance...
timeout /t 5 /nobreak >nul

echo.
echo [3/3] Lancement de OneClick3D-2.1...
echo.
echo Le monitoring des temperatures sera visible dans l'interface web !
echo.

..\..\python_standalone\python.exe -s gradio_app.py --low_vram_mode --profile 5

pause
