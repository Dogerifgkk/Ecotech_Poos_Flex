@echo off
cd /d "%~dp0src"
if exist ecotech.db del ecotech.db
if exist ecotech.log del ecotech.log
echo Base de datos reiniciada. Al ejecutar EJECUTAR_ECOTECH.bat se crea de nuevo con los datos de prueba.
pause
