@echo off
chcp 65001 >nul
cd /d "%~dp0src"
if not exist "..\.venv\Scripts\python.exe" (
    echo Preparando el entorno la primera vez, espera un momento...
    py -m venv ..\.venv
    "..\.venv\Scripts\python.exe" -m pip install -q -r ..\requirements.txt
)
"..\.venv\Scripts\python.exe" main.py
echo.
pause
