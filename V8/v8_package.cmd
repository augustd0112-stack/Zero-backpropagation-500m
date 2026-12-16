@echo off
setlocal
cd /d "%~dp0"
if not exist "models\v8-500m.npz" exit /b 1
set "PY=py -3.12"
if exist "..\.pack\Scripts\python.exe" set "PY=..\.pack\Scripts\python.exe"
%PY% -B v8_pack_gpu.py
exit /b %errorlevel%
