@echo off
chcp 65001 >nul
cd /d "%~dp0src"
if not exist "..\.venv\Scripts\python.exe" (
    py -m venv ..\.venv
    "..\.venv\Scripts\python.exe" -m pip install -q -r ..\requirements.txt
)
"..\.venv\Scripts\python.exe" -m unittest test_ecotech test_unidad4 test_paso1 test_paso2_3
"..\.venv\Scripts\python.exe" prueba_u4_motores.py
echo.
pause
