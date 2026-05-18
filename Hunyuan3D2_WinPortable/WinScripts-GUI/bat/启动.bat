@echo on
setlocal
chcp 65001
cd /d "%~dp0..\.."

set PATH=%PATH%;%CD%\MinGit\cmd;%CD%\python_standalone\Scripts

set PYTHONPYCACHEPREFIX=%CD%\pycache

set HF_HUB_CACHE=%CD%\HuggingFaceHub
set HY3DGEN_MODELS=%CD%\HuggingFaceHub

.\python_standalone\python.exe -s .\WinScripts-GUI\py\launcher.zh.py

endlocal
